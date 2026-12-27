"""Exercise the installer and GitHub checks without opening a browser or registering a task."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
from unittest import TestCase, mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import enable_sync
import install
import online
import sync


class SignIn(TestCase):
    def setUp(self):
        self.enterContext(mock.patch.dict(os.environ, CODEX_HOME='', GCM_INTERACTIVE='never',
                                          GIT_TERMINAL_PROMPT='0'))
        self.enterContext(mock.patch('install.snapshot'))
        self.enterContext(mock.patch('install.restore'))
        self.online = self.enterContext(mock.patch('online.setup', return_value=0))
        self.enterContext(mock.patch('sync.shutil.which', return_value='git.exe'))
        self.enterContext(mock.patch('subprocess.run', side_effect=self.run_child))
        self.task = self.enterContext(mock.patch('enable_sync.install_task'))
        self.connection = self.enterContext(mock.patch('sync.http.client.HTTPSConnection'))
        self.manifest = {'files': {'codex/AGENTS.md': 'digest'}, 'preferences': {'model': 'demo'}}
        self.latest = self.enterContext(mock.patch.object(sync.GitHub, 'latest', return_value=('head', self.manifest)))
        self.output = self.enterContext(redirect_stdout(io.StringIO()))
        self.events = []
        self.cached = False
        self.browser_result = 0
        self.repo = dict(id=1513393310, private=True, visibility='private', permissions={'push': True},
                         full_name='o0DzeroK0o/codex-setup')
        self.responses(self.user(), self.repo)

    @staticmethod
    def user():
        return {'login': 'o0DzeroK0o'}

    def responses(self, *items):
        def response(item):
            reply = mock.Mock(status=item if isinstance(item, int) else 200)
            reply.read.return_value = json.dumps(item).encode()
            return reply
        self.connection.return_value.getresponse.side_effect = [response(item) for item in items]

    def run_child(self, cmd, **kwargs):
        if cmd[0] == sys.executable:
            self.assertEqual(Path(cmd[5]).name, 'enable_sync.py')
            with mock.patch.object(sys, 'argv', list(map(str, cmd[5:]))):
                return subprocess.CompletedProcess(cmd, enable_sync.main())
        self.assertEqual(cmd[:2], ['git.exe', 'credential-manager'])
        env = kwargs['env']
        if cmd[2] == 'get':
            self.events.append('read')
            self.assertIn('username=o0DzeroK0o\n', kwargs['input'])
            self.assertEqual((env['GCM_INTERACTIVE'], env['GIT_TERMINAL_PROMPT']), ('never', '0'))
            self.assertTrue(kwargs['capture_output'])
            return subprocess.CompletedProcess(cmd, int(not self.cached),
                                              stdout='password=private-example\n' if self.cached else '')
        self.assertEqual(cmd[2:7], ['github', 'login', '--browser', '--username', 'o0DzeroK0o'])
        self.assertEqual(env['GCM_INTERACTIVE'], 'true')
        self.assertEqual(env['GIT_TERMINAL_PROMPT'], '1')
        self.assertEqual(env['GCM_TRACE_SECRETS'], '0')
        self.assertEqual(kwargs['timeout'], 600)
        self.assertEqual(kwargs['stdout'], subprocess.DEVNULL)
        self.assertEqual(kwargs['stderr'], subprocess.DEVNULL)
        self.events.append('refresh' if '--force' in cmd else 'browser')
        if self.browser_result == 'timeout':
            raise subprocess.TimeoutExpired(cmd, kwargs['timeout'])
        self.cached = self.browser_result == 0
        return subprocess.CompletedProcess(cmd, self.browser_result, stderr='private-example')

    def setup_cmd(self, *options):
        with mock.patch.object(sys, 'argv', ['install.py', *options]):
            code = install.main()
        self.assertEqual(os.environ['GCM_INTERACTIVE'], 'never')
        self.assertEqual(os.environ['GIT_TERMINAL_PROMPT'], '0')
        self.assertNotIn('private-example', self.output.getvalue())
        return code

    def test_browser_then_owner_check_and_registration(self):
        self.assertEqual(self.setup_cmd(), 0, self.output.getvalue())
        self.assertEqual(self.events, ['read', 'browser', 'read'])
        self.task.assert_called_once_with(self.manifest)
        calls = self.connection.return_value.request.call_args_list
        self.assertEqual([c.args[1] for c in calls], ['/user', '/repos/o0DzeroK0o/codex-setup'])
        self.assertIn('SETUP OK', self.output.getvalue())

    def test_valid_session_skips_browser(self):
        self.cached = True
        self.assertEqual(self.setup_cmd(), 0)
        self.assertEqual(self.events, ['read'])
        self.task.assert_called_once_with(self.manifest)

    def test_expired_login_refreshes_once(self):
        self.cached = True
        self.responses(401, self.user(), self.repo)
        self.assertEqual(self.setup_cmd(), 0)
        self.assertEqual(self.events, ['read', 'refresh', 'read'])
        self.task.assert_called_once_with(self.manifest)

    def test_cancel_or_timeout_stops_before_registration(self):
        for result in (1, 'timeout'):
            with self.subTest(result=result):
                self.events.clear()
                self.browser_result = result
                self.assertEqual(self.setup_cmd(), 2)
                self.assertEqual(self.events, ['read', 'browser'])
                self.assertNotIn('SETUP OK', self.output.getvalue())
                self.assertNotIn('enable_sync.py', self.output.getvalue())
                self.assertIn('Setup.cmd', self.output.getvalue())
                self.task.assert_not_called()

    def test_wrong_user_or_bad_session_after_browser_stops(self):
        for result in ({'login': 'different'}, 401):
            with self.subTest(result=result):
                self.events.clear()
                self.cached = False
                self.responses(result)
                self.assertEqual(self.setup_cmd(), 2)
                self.assertEqual(self.events, ['read', 'browser', 'read'])
                self.latest.assert_not_called()
                self.task.assert_not_called()

    def test_repository_failure_does_not_trigger_login(self):
        self.cached = True
        for problem in (403, 404, 503, {'id': 2}, {'private': False}, {'permissions': {'push': False}}):
            with self.subTest(problem=problem):
                self.events.clear()
                self.responses(self.user(), self.repo | problem if isinstance(problem, dict) else problem)
                self.assertEqual(self.setup_cmd(), 2)
                self.assertEqual(self.events, ['read'])
                self.latest.assert_not_called()
                self.task.assert_not_called()

    def test_no_task_if_repo_rejected_after_sign_in(self):
        self.responses(self.user(), self.repo | {'visibility': 'public'})
        self.assertEqual(self.setup_cmd(), 2)
        self.assertEqual(self.events, ['read', 'browser', 'read'])
        self.latest.assert_not_called()
        self.task.assert_not_called()

    def test_connection_failure_keeps_cached_login(self):
        self.cached = True
        self.connection.side_effect = OSError('offline')
        self.assertEqual(self.setup_cmd(), 2)
        self.assertEqual(self.events, ['read'])
        self.task.assert_not_called()

    def test_registration_failure_never_reports_success(self):
        self.task.side_effect = sync.Blocked('Different scheduled task already exists')
        self.assertEqual(self.setup_cmd(), 2)
        self.task.assert_called_once_with(self.manifest)
        self.assertNotIn('SETUP OK', self.output.getvalue())

    def test_guide_review_still_sets_up_sync(self):
        self.online.return_value = online.GUIDE_REVIEW
        self.assertEqual(self.setup_cmd(), 2)
        self.task.assert_called_once_with(self.manifest)
        self.assertNotIn('SETUP OK', self.output.getvalue())

    def test_offline_and_incomplete_installs_never_authenticate(self):
        for options in (['--files-only'], ['--dry-run'], ['--check'], ['--target', 'example']):
            self.assertEqual(self.setup_cmd(*options), 0)
        self.online.assert_not_called()
        self.online.return_value = 2
        self.assertEqual(self.setup_cmd(), 2)
        self.assertEqual(self.events, [])
        self.task.assert_not_called()

    def test_background_and_plain_enable_never_prompt(self):
        with self.assertRaises(sync.Blocked):
            sync.GitHub()
        with mock.patch.object(sys, 'argv', ['enable_sync.py', '--enable']):
            self.assertEqual(enable_sync.main(), 1)
        self.assertEqual(self.events, ['read', 'read'])
        self.task.assert_not_called()

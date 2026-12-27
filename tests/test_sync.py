"""The remote is an in-memory fake. No profile writes, account or network access."""
from copy import deepcopy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sync


class Remote:
    def __init__(self, info):
        self.info = deepcopy(info)
        self.head = '1' * 40
        self.payloads = []
        self.prepared = {}
        self.lost = False

    def latest(self):
        return self.head, deepcopy(self.info)

    def prepare(self, parent, payload, info):
        self.prepared = (parent, payload, deepcopy(info))
        return '2' * 40 if not self.payloads else '3' * 40

    def publish(self, commit):
        parent, payload, info = self.prepared
        if self.head != parent:
            raise ValueError('race')
        self.payloads.append(payload)
        self.head, self.info = commit, info
        if self.lost:
            raise TimeoutError()


class SyncTests(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.home = Path(t.name)
        self.state = self.home / 'state'
        self.state.mkdir()
        self.codex = self.home / '.codex'
        self.src = self.codex / 'skills/vi'
        self.src.mkdir(parents=True)
        self.skill = self.src / 'SKILL.md'
        self.skill.write_bytes(b'---\nname: vi\ndescription: demo\n---\n')
        (self.codex / 'config.toml').write_bytes(b'model="demo"\n')
        base = dict(preferences=dict(model='demo'), files={})
        (self.state / 'baseline.json').write_text(json.dumps(base))
        self.server = Remote(base)

    def tick(self, **options):
        return sync.cycle(self.home, self.state, lambda: self.server, wait=0, **options)

    def test_changed_repeated_and_deleted(self):
        self.assertEqual(self.tick(dry=True)['status'], 'planned')
        self.assertEqual(self.server.payloads, [])
        self.assertEqual(self.tick()['status'], 'published')
        self.assertEqual(self.tick()['status'], 'unchanged')
        self.skill.write_bytes(self.skill.read_bytes() + 'Xin chào'.encode())
        self.assertEqual(self.tick()['status'], 'published')
        self.skill.unlink()
        self.assertEqual(self.tick()['status'], 'unchanged')
        self.assertEqual(len(self.server.payloads), 2)
        self.assertIn('codex/skills/vi/SKILL.md', self.server.info['files'])

    def test_new_roots_and_config(self):
        for name in ['.codex/scripts/test.ps1', '.codex/agents/a.toml', '.codex/AGENTS.md',
                     '.agents/skills/extra/SKILL.md', '.codex/rules/a.rules']:
            p = self.home / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b'name="demo"')
        (self.codex/'config.toml').write_bytes(b'model="next"\nopenai_base_url="private"\n[projects.X]\ntrust_level="trusted"\n[mcp_servers.X.env]\nTOKEN="private"\n')
        self.tick()
        self.assertEqual(self.server.info['preferences'], {'model': 'next'})
        self.assertEqual(len(self.server.info['files']), 6)
        self.assertNotIn('private', str(self.server.info))

    def test_ignored_and_secret(self):
        for path in [self.codex/'auth.json', self.src/'.env', self.src/'cookie.json',
                     self.src/'secret.pem', self.src/'node_modules/index.js', self.src/'notes.md.bak']:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(b'private')
        self.tick()
        self.assertEqual(len(self.server.info['files']), 1)
        (self.src/'run.py').write_text('API_KEY = "' + 'sk-' + 'a'*36 + '"')
        with self.assertRaisesRegex(sync.Blocked, 'sensitive'):
            self.tick()
        self.assertEqual(len(self.server.payloads), 1)

    def test_missing_or_malformed_input(self):
        cfg = self.codex/'config.toml'
        cfg.write_bytes(b'[')
        with self.assertRaises(ValueError):
            self.tick()
        cfg.unlink()
        with self.assertRaises(OSError):
            self.tick()
        self.assertFalse(self.server.payloads)

    def test_unchanged_parser_code_is_not_a_new_secret(self):
        key = 'codex/skills/vi/parse.ts'
        script = self.src / 'parse.ts'
        old = b'const token = parser.currentToken();\n'
        script.write_bytes(old)
        self.assertTrue(sync.SECRET.search(old))
        digest = sync.sha256(old).hexdigest()
        self.server.info['files'][key] = digest
        sync.save(self.state / 'baseline.json', self.server.info)
        original = self.state / 'profile' / key
        original.parent.mkdir(parents=True)
        original.write_bytes(old)
        with mock.patch.object(sync, 'ROOT', self.state):
            script.write_bytes(old + b'// edit\n')
            self.assertEqual(self.tick(dry=True)['status'], 'planned')
            originals = sync.known_lines(self.state / 'profile', {key: digest})
            self.assertEqual(list(originals), [key])
            self.assertNotIn('currentToken', json.dumps(originals))
            self.assertEqual(sync.known_lines(self.state / 'profile', {key: 'wrong'}), {})
            sync.save(self.state / 'known-lines.json', originals)
            original.unlink()
            self.assertEqual(self.tick()['status'], 'published')
            self.assertEqual(self.tick()['status'], 'unchanged')
            for modified in (old + b'token = "private-value"\n', old * 2,
                             b'const token = "different";\n', old + b'api_key =\n"another-value"'):
                script.write_bytes(modified)
                with self.assertRaisesRegex(sync.Blocked, 'sensitive'):
                    self.tick()
            script.write_bytes(old)
            (self.src / 'unrelated.ts').write_bytes(old)
            with self.assertRaisesRegex(sync.Blocked, 'sensitive'):
                self.tick()
            self.assertEqual(len(self.server.payloads), 1)

    def test_lost_ack_then_new_edit(self):
        self.server.lost = True
        with self.assertRaises(TimeoutError):
            self.tick()
        self.server.lost = False
        self.skill.write_bytes(b'next')
        self.tick()
        self.tick()
        self.assertEqual(len(self.server.payloads), 2)
        self.assertEqual(self.server.payloads[-1]['codex/skills/vi/SKILL.md'], b'next')

    def test_before_upload_and_offline(self):
        with mock.patch.object(sync, 'save', side_effect=OSError('full')):
            with self.assertRaises(OSError):
                self.tick()
        self.assertFalse(self.server.payloads)
        with mock.patch.object(self.server, 'latest', side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                self.tick()
        self.assertEqual(self.tick()['status'], 'published')
        self.assertEqual(len(self.server.payloads), 1)

    def test_upload_checks_actual_previous_lines_even_if_local_cache_allows(self):
        client = object.__new__(sync.GitHub)
        client.tree = 'a' * 40
        key = 'codex/scripts/parse.ts'
        old = b'const token = parser.currentToken();\n'
        client.snapshot = {'files': {key: sync.sha256(old).hexdigest()}}
        entry = dict(path='profile/' + key, mode='100644', sha='blob')
        def read(path):
            if '/trees/' in path:
                return {'tree': [entry]}
            return {'content': sync.base64.b64encode(old)}
        with mock.patch.object(client, 'request', side_effect=read):
            client.verify_files({key: old + b'// edit\n'})
            with self.assertRaisesRegex(sync.Blocked, 'sensitive'):
                client.verify_files({key: old + b'password = "new-value"'})
            with self.assertRaisesRegex(sync.Blocked, 'sensitive'):
                client.verify_files({'codex/scripts/new.ts': old})

    def test_remote_conflict(self):
        self.server.info['files']['codex/skills/vi/SKILL.md'] = 'foreign'
        with self.assertRaisesRegex(sync.Blocked, 'conflict'):
            self.tick()
        self.assertEqual(self.server.payloads, [])

    def test_link_refused(self):
        with mock.patch.object(sync, 'linked', return_value=True):
            with self.assertRaises(sync.Blocked):
                self.tick()
        self.assertEqual(self.server.payloads, [])


    def test_private_writable_repo_only(self):
        client = object.__new__(sync.GitHub)
        ok = dict(id=sync.REPO_ID, private=True, visibility='private', permissions={'push': True},
                  full_name=sync.OWNER + '/' + sync.REPO)
        with mock.patch.object(client, 'request', return_value=ok):
            client.check_owner()
        for override in [dict(id=1), dict(private=False), dict(visibility='public'), dict(permissions={})]:
            with mock.patch.object(client, 'request', return_value=ok | override):
                with self.assertRaises(sync.Blocked):
                    client.check_owner()

    def test_changing_during_save(self):
        with mock.patch('sync.time.sleep', side_effect=lambda _: self.skill.write_bytes(b'changed')):
            with self.assertRaisesRegex(sync.Blocked, 'still changing'):
                sync.cycle(self.home, self.state, lambda: self.server)
        self.assertFalse(self.server.payloads)

    def test_manual_remote_edit_refused(self):
        client = object.__new__(sync.GitHub)
        client.tree = 'a' * 40
        client.snapshot = {'files': {'codex/scripts/doc.py': 'old'}}
        entry = dict(path='profile/codex/scripts/doc.py', mode='100644', sha='blob')
        with mock.patch.object(client, 'request', side_effect=[{'tree': [entry]}, {'content': 'bmV3'}]):
            with self.assertRaisesRegex(sync.Blocked, 'differs'):
                client.verify_files({'codex/scripts/doc.py': b'new'})

    def test_no_force_and_no_upload_outside_profile(self):
        client = object.__new__(sync.GitHub)
        entries = client.entries({'codex/scripts/t.py': b'print(1)'}, {'files': {}})
        self.assertEqual([e['path'] for e in entries], ['profile/codex/scripts/t.py', 'snapshot.json'])
        with mock.patch.object(client, 'check_owner'), mock.patch.object(client, 'request') as api:
            client.publish('abc')
            api.assert_called_once_with(client.prefix + '/git/refs/heads/main', 'PATCH', {'sha':'abc','force':False})

    def test_ack_replayed_without_edits(self):
        self.server.lost = True
        with self.assertRaises(TimeoutError):
            self.tick()
        self.assertEqual(self.tick()['status'], 'recovered')
        self.assertEqual(self.tick()['status'], 'unchanged')
        self.assertEqual(len(self.server.payloads), 1)

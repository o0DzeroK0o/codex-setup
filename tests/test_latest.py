"""No network or system installs. Exercise package selection and the Windows launcher."""
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest import TestCase, mock
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import online
import install


class Latest(TestCase):
    def test_release_selection_ignores_preview_and_peels_annotated_tag(self):
        tags = '\n'.join([sha*40 + '\trefs/tags/' + tag for sha, tag in (
            ('1', 'v2.9.0'), ('2', 'v2.10.0'), ('3', 'v2.10.0^{}'), ('4', 'v2.11.0-rc1'))])
        with mock.patch('online.run', return_value=tags):
            self.assertEqual(online.plugin_release('ecc', 'https://github.com/affaan-m/ECC.git'),
                             ('2.10.0', '3' * 40))

    def test_managed_browser_path_refresh_keeps_custom_options(self):
        root = Path.cwd()
        base = root / 'tools/puppeteer/node_modules/chrome-devtools-mcp'
        original = dict(command='node.exe', args=[str(base/'build/src/bin/chrome-devtools-mcp.js'),
                        '--executablePath', 'old-chrome.exe', '--headless', '--isolated',
                        '--no-usage-statistics', '--no-performance-crux'])
        updated = dict(original, args=[str(base/'out/bin.js'), '--executablePath', 'new.exe', *original['args'][3:]])
        def config(params):
            return install.merge_config(b'# keep\n', {'mcp_servers': {'chrome-devtools': params}})
        self.assertEqual(online.refresh_browser_config(config(original), root, updated), config(updated))
        custom = config(dict(original, args=[*original['args'], '--custom']))
        self.assertEqual(online.refresh_browser_config(custom, root, updated), custom)

    def test_regenerated_template_allows_only_old_interpreter(self):
        home = Path.cwd()
        hook = dict(command='"{{PYTHON}}" -I -B -S "{{GUIDE_HOOK}}"', timeout=12)
        data = json.dumps({'hooks': {'PostToolUse': [{'hooks': [hook]}]}}).encode()
        with mock.patch.object(sys, 'executable', str(home / 'Python312/python.exe')):
            before = install.render(home, install.EXAMPLE, data)
        after = install.render(home, install.EXAMPLE, data)
        self.assertTrue(install.same_template(before, after))
        self.assertFalse(install.same_template(before.replace(b'12\n', b'15\n'), after))

    def test_existing_programs_are_updated(self):
        with (mock.patch('online.shutil.which', return_value='found'),
              mock.patch('online.winget') as packages, mock.patch('online.refresh_path'),
              mock.patch('online.run', return_value='installed') as run):
            online.ensure('node.exe', 'OpenJS.NodeJS.LTS')
            online.desktop()
            online.cli()
        packages.assert_has_calls([mock.call('OpenJS.NodeJS.LTS'), mock.call('9PLM9XGG6VKS', 'msstore')])
        self.assertTrue(any('@openai/codex@latest' in c.args for c in run.call_args_list))

    def test_no_upgrade_allowed_but_real_error_is_not_success(self):
        with mock.patch('online.run') as run, mock.patch('online.refresh_path'):
            run.side_effect = subprocess.CalledProcessError(-1978335189, 'winget')
            online.winget('Git.Git')
            run.side_effect = subprocess.CalledProcessError(1, 'winget')
            with self.assertRaises(subprocess.CalledProcessError):
                online.winget('Git.Git')

    def test_missing_tool_is_rechecked(self):
        with (mock.patch('online.shutil.which', return_value=None),
              mock.patch('online.winget') as package, mock.patch('online.run')):
            with self.assertRaisesRegex(ValueError, 'Missing'):
                online.ensure('uv.exe', 'astral-sh.uv')
            package.assert_called_once_with('astral-sh.uv')

    def test_prerequisites_do_not_install_unrelated_packages(self):
        with mock.patch('online.run') as run, mock.patch('online.refresh_path'):
            online.winget('Gyan.FFmpeg')
            args = run.call_args.args
            self.assertIn('Gyan.FFmpeg', args)
            self.assertIn('--exact', args)
            self.assertNotIn('--all', args)

    def test_deskdive_latest_digest_before_replace(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, 'w') as z:
            z.writestr('deskdive.exe', b'new')
        binary = buf.getvalue()
        name = 'deskdive-x86_64-pc-windows-msvc.zip'
        url = 'https://github.com/lymvista/DeskDive/releases/download/v1.2.3/' + name
        asset = dict(name=name, browser_download_url=url)
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, LOCALAPPDATA=tmp):
            exe = Path(tmp)/'DeskDive/bin/deskdive.exe'
            exe.parent.mkdir(parents=True)
            exe.write_bytes(b'old')
            for digest in ('0'*64, sha256(binary).hexdigest()):
                asset['digest'] = 'sha256:' + digest
                release = json.dumps(dict(tag_name='v1.2.3', assets=[asset])).encode()
                with (mock.patch('online.urllib.request.urlopen', side_effect=[io.BytesIO(release), io.BytesIO(binary)]),
                      mock.patch('online.run', return_value='0.5.1')):
                    if digest.startswith('00000000'):
                        with self.assertRaisesRegex(ValueError, 'SHA256'):
                            online.deskdive({})
                        self.assertEqual(exe.read_bytes(), b'old')
                    else:
                        online.deskdive({})
                        self.assertEqual(exe.read_bytes(), b'new')

    def test_launcher_uses_verified_head_before_install(self):
        script = (ROOT/'Setup.cmd').read_text(encoding='ascii')
        self.assertIn('Get-VerifiedHead', script)
        self.assertIn('Repair-WinGetPackageManager', script)
        self.assertIn('Git.GCM', script)
        self.assertIn('1513393310', script)
        self.assertIn('refs/heads/main', script)
        self.assertNotIn('git pull', script.lower())

    def test_windows_online_flow_isolated(self):
        if os.name != 'nt':
            self.skipTest('Windows PowerShell required')
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp)
            shutil.copyfile(ROOT/'Setup.cmd', fixture/'Setup.cmd')
            shutil.copyfile(ROOT/'tests/launcher.ps1', fixture/'launcher.ps1')
            result = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command',
                                     "& ([scriptblock]::Create([IO.File]::ReadAllText((Join-Path $pwd 'launcher.ps1'))))"],
                                    env=dict(os.environ, SETUP_TEST_PYTHON=sys.executable), cwd=fixture,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=75)
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertIn(b'LAUNCHER OK', result.stdout)

    def test_cmd_exit_codes_and_stale_zip(self):
        if os.name != 'nt':
            self.skipTest('Windows command processor required')
        launcher = (ROOT / 'Setup.cmd').read_text('ascii')
        marker = '# Run in an empty directory.'
        self.assertEqual(launcher.count(marker), 1)
        stubs = (ROOT / 'tests/launcher.ps1').read_text('ascii')
        stubs = stubs[stubs.index('$py = '):stubs.index('foreach ($case in')]
        self.assertIn('function Initialize-WinGet', stubs)
        self.assertIn('function git.exe', stubs)
        setup = "$case=$env:FAKE_CASE\n$script:signins=0\n$script:installed=@()\n"
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / 'install.py').write_text('raise SystemExit("Stale installer ran")')
            script = launcher.replace(marker, stubs + setup + marker)
            (folder / 'Setup.cmd').write_bytes(script.replace('\n','\r\n').encode('ascii'))
            for case, code in [('first', 0), ('offline', 1)]:
                env = dict(os.environ, SETUP_TEST_PYTHON=sys.executable, FAKE_CASE=case, TEMP=tmp, TMP=tmp)
                result = subprocess.run([os.environ['ComSpec'], '/d', '/c', 'Setup.cmd'],
                                        cwd=tmp, input=b'\r\n', capture_output=True, timeout=45, env=env)
                self.assertEqual(result.returncode, code, (result.stdout, result.stderr))
                self.assertNotIn(b'Stale installer ran', result.stdout + result.stderr)
                self.assertFalse(list(folder.glob('cx-*')))

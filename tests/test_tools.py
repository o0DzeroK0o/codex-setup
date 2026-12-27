"""Offline checks of adapters. No package manager or MCP server is launched."""
import json
import os
from pathlib import Path
import tempfile
import tomllib
from unittest import TestCase, mock
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import install
import online


class Tools(TestCase):
    def test_guide_findings_are_reported_separately_from_install_errors(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ):
            home = Path(tmp)
            (home / '.codex').mkdir()
            files = {'codex/skills/lauren-verify/' + k: 'demo' for k in (
                'SKILL.md', 'scripts/check_install.py', 'scripts/check_guides.py', 'scripts/check_routes.py')}
            def check(*args, **kwargs):
                if str(args[-1]).endswith('check_install.py'):
                    raise online.subprocess.CalledProcessError(1, 'check_install.py')
            with (mock.patch('online.refresh_path'), mock.patch('online.ensure'),
                  mock.patch('online.desktop'), mock.patch('online.cli'), mock.patch('online.run', side_effect=check),
                  mock.patch('online.deskdive', return_value=None), mock.patch('online.browser', return_value=None)):
                code = online.setup(home, {'marketplaces': {}, 'cli': 'test', 'files': files},
                                    install.safe_path, install.merge_config, install.commit)
            self.assertEqual(code, 3)

    def test_deleted_skill_dependencies_are_skipped(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ):
            home = Path(tmp)
            (home / '.codex').mkdir()
            (home / '.codex/config.toml').write_bytes(b'')
            files = dict.fromkeys(['codex/skills/local-decisions/SKILL.md',
                                   'codex/skills/local-decisions/assets/requirements.txt'])
            with (mock.patch('online.refresh_path'), mock.patch('online.ensure'),
                  mock.patch('online.desktop'), mock.patch('online.cli'), mock.patch('online.run') as run,
                  mock.patch('online.deskdive', return_value=None), mock.patch('online.browser', return_value=None),
                  mock.patch('online.runtime') as runtime):
                code = online.setup(home, {'marketplaces': {}, 'cli': 'test', 'files': files},
                                    install.safe_path, install.merge_config, install.commit)
            self.assertEqual(code, 0)
            runtime.assert_not_called()
            self.assertNotIn('check_install.py', str(run.call_args_list))

    def test_network_failure_reported_and_other_steps_continue(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ):
            home = Path(tmp)
            root = home / '.codex'
            root.mkdir()
            config = root / 'config.toml'
            config.write_bytes(b'')
            params = {'command': 'fake.exe', 'args': ['mcp']}
            with (mock.patch('online.refresh_path'), mock.patch('online.ensure'),
                  mock.patch('online.desktop'), mock.patch('online.cli'), mock.patch('online.run'),
                  mock.patch('online.deskdive', return_value=params),
                  mock.patch('online.browser', side_effect=OSError('offline')),
                  mock.patch('online.runtime') as runtime):
                files = {f'codex/skills/{name}/{path}': 'demo'
                         for name in ('web-api-check', 'local-decisions')
                         for path in ('SKILL.md', 'assets/requirements.txt', 'scripts/model_files.py')}
                status = online.setup(home, {'marketplaces': {}, 'cli': 'test', 'files': files},
                                      install.safe_path, install.merge_config, install.commit)
            self.assertEqual(status, 2)
            self.assertEqual(runtime.call_count, 2)
            self.assertEqual(tomllib.loads(config.read_text())['mcp_servers'], {'deskdive': params})

    def test_existing_plugin_and_mcp_preserved(self):
        old = b'[plugins."ecc@ecc"]\nenabled=false\n[mcp_servers.custom]\ncommand="mine"\n'
        defaults = {'plugins': {'ecc@ecc': {'enabled': True}, 'new@new': {'enabled': True}},
                    'mcp_servers': {'custom': {'command': 'other'}, 'extra': {'command': 'extra'}}}
        merged = install.merge_config(old, defaults)
        data = tomllib.loads(merged.decode())
        self.assertFalse(data['plugins']['ecc@ecc']['enabled'])
        self.assertTrue(data['plugins']['new@new']['enabled'])
        self.assertEqual(data['mcp_servers']['custom']['command'], 'mine')
        self.assertEqual(data['mcp_servers']['extra']['command'], 'extra')
        self.assertEqual(install.merge_config(merged, defaults), merged)

    def test_puppeteer_async_and_toml(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / 'tools/puppeteer/node_modules'
            file = folder / 'chrome-devtools-mcp/build/src/bin/chrome-devtools-mcp.js'
            file.parent.mkdir(parents=True)
            file.touch()
            package = folder / 'puppeteer'
            package.mkdir()
            (package / 'package.json').write_text('{"main":"index.js"}')
            exe = root / 'fake chrome.exe'
            exe.touch()
            (package / 'index.js').write_text('exports.executablePath=async()=>'+json.dumps(str(exe)))
            node = online.shutil.which('node.exe') or online.shutil.which('node')
            self.assertTrue(node)
            with mock.patch('online.shutil.which', return_value=node):
                data = online.browser(root)
            self.assertEqual(data['args'][2], str(exe))
            model = {'mcp_servers': {'chrome-devtools': data}}
            config = install.merge_config(b'', model)
            self.assertEqual(tomllib.loads(config.decode()), model)
            self.assertEqual(install.merge_config(config, model), config)

    def test_restore_after_interruption(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            a, b = home / 'a', home / 'b'
            a.write_bytes(b'old')
            real = install.atomic

            def inject(path, data):
                if path == b:
                    raise OSError('test interruption')
                real(path, data)

            with mock.patch('install.atomic', side_effect=inject):
                with self.assertRaisesRegex(OSError, 'test interruption'):
                    install.commit(home, [(a, b'old', b'new'), (b, None, b'value')])
            self.assertEqual(a.read_bytes(), b'old')
            self.assertFalse(b.exists())

    def test_no_marketplace_takeover(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'config.toml').write_bytes(b'[marketplaces.ecc]\nsource="different"\n')
            with mock.patch('online.run') as run:
                with self.assertRaisesRegex(ValueError, 'Different marketplace'):
                    online.plugin(root, 'ecc', {'source': 'https://github.com/affaan-m/ECC.git'})
                run.assert_not_called()

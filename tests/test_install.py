"""End-to-end checks. No network, no changes to the real profile."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class Restore(unittest.TestCase):
    def setUp(self):
        base = str(Path(tempfile.gettempdir()).resolve())
        if os.name == 'nt' and not base.startswith('\\\\?\\'):
            base = '\\\\?\\UNC\\' + base[2:] if base.startswith('\\\\') else '\\\\?\\' + base
        scratch = tempfile.TemporaryDirectory(dir=base)
        self.addCleanup(scratch.cleanup)
        unprefixed = scratch.name
        if os.name == 'nt' and not unprefixed.startswith('\\\\?\\UNC\\'):
            unprefixed = unprefixed.removeprefix('\\\\?\\')
        self.dest = Path(unprefixed) / 'Đăng thử'
        self.extended_dest = Path(scratch.name) / 'Đăng thử'
        self.codex = self.dest / '.codex'

    def invoke(self, *flags, code=0, repo=REPO):
        result = subprocess.run(
            [sys.executable, '-I', '-B', '-X', 'utf8', repo / 'install.py',
             '--target', self.dest, *flags], timeout=90, text=True, encoding='utf8',
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(code, result.returncode, result.stdout)
        return result.stdout

    def test_fresh_repeat_and_readback(self):
        self.assertIn('FILES OK', self.invoke())
        files = json.loads((REPO / 'snapshot.json').read_bytes())['files']
        skills = {p for p in files if p.startswith('codex/skills/') and p.endswith('/SKILL.md') and p.count('/') == 3}
        profile = REPO / 'profile'
        self.assertEqual(set(files), {p.relative_to(profile).as_posix()
                                     for p in profile.rglob('*') if p.is_file()})
        self.assertEqual(set(files) | {'codex/config.toml'},
                         {p.relative_to(self.extended_dest).as_posix()[1:]
                          for p in self.extended_dest.rglob('*') if p.is_file()})
        self.assertEqual(skills, {p.relative_to(self.dest).as_posix()[1:] for p in self.codex.glob('skills/*/SKILL.md')})
        self.assertEqual('agents/skills/lauren-harness/SKILL.md' in files,
                         (self.dest / '.agents/skills/lauren-harness/SKILL.md').is_file())
        agents = {p for p in files if p.startswith('codex/agents/') and p.endswith('.toml') and p.count('/') == 2}
        self.assertEqual(agents, {p.relative_to(self.dest).as_posix()[1:] for p in self.codex.glob('agents/*.toml')})
        marker = self.codex / 'AGENTS.md'
        old = marker.stat().st_mtime_ns
        self.assertIn('changed=0', self.invoke())
        self.assertEqual(old, marker.stat().st_mtime_ns)
        self.assertIn('FILES OK', self.invoke('--check'))
        marker.write_bytes(b'edited')
        self.assertIn('AGENTS.md', self.invoke('--check', code=1))
        self.assertEqual(b'edited', marker.read_bytes())

    def test_preserve_and_backup(self):
        self.codex.mkdir(parents=True)
        for name in ('auth.json', 'AGENTS.md', 'extra.md'):
            (self.codex / name).write_bytes(b'keep')
        cfg = self.codex / 'config.toml'
        cfg.write_bytes(b'# private\nmodel="mine"\n[projects.test]\ntrust_level="untrusted"\n')
        self.assertIn('AGENTS.md', self.invoke(code=1))
        self.assertFalse((self.codex / 'skills').exists())
        self.assertIn('FILES OK', self.invoke('--replace'))
        self.assertEqual(b'keep', next(self.dest.glob('codex-backups/*/.codex/AGENTS.md')).read_bytes())
        for name in ('auth.json', 'extra.md'):
            self.assertEqual(b'keep', (self.codex / name).read_bytes())
        self.assertIn(b'model="mine"', cfg.read_bytes())
        self.assertIn(b'# private', cfg.read_bytes())
        self.assertIn(b'trust_level="untrusted"', cfg.read_bytes())
        self.assertIn(b'max_context_tokens', cfg.read_bytes())
        self.assertIn('changed=0', self.invoke())

    def test_invalid_config_does_not_write(self):
        self.codex.mkdir(parents=True)
        (self.codex / 'config.toml').write_bytes(b'[oops')
        self.assertIn('config.toml', self.invoke(code=1))
        self.assertFalse((self.codex / 'AGENTS.md').exists())

    def test_dry_run(self):
        self.assertIn('PLAN', self.invoke('--dry-run'))
        self.assertFalse(self.dest.exists())

    def test_deep_windows_path(self):
        while len(str(self.dest)) < 160:
            self.dest /= 'long path'
        self.assertIn('FILES OK', self.invoke())
        self.assertIn('changed=0', self.invoke('--check'))

    def test_bad_manifest(self):
        import shutil
        copy = self.dest.parent / 'bad'
        copy.mkdir()
        shutil.copyfile(REPO / 'install.py', copy / 'install.py')
        snapshot = json.loads((REPO / 'snapshot.json').read_bytes())
        snapshot['files'] = {'codex/../outside': '0' * 64}
        (copy / 'snapshot.json').write_text(json.dumps(snapshot))
        self.assertIn('unsafe', self.invoke(repo=copy, code=1))
        self.assertFalse(self.dest.exists())

    def test_restore_after_confirmed_deletions(self):
        import shutil
        from hashlib import sha256
        sys.path.insert(0, str(REPO))
        import sync
        repo = self.dest.parent / 'filtered'
        repo.mkdir()
        shutil.copyfile(REPO / 'install.py', repo / 'install.py')
        deleted = ['codex/skills/lauren-verify/scripts/project-hooks.example.json',
                   'codex/skills/lauren-verify/SKILL.md', 'codex/agents/harness_critic.toml',
                   'codex/scripts/retired.py', 'agents/skills/lauren-harness/SKILL.md']
        kept = {'codex/AGENTS.md': b'# Kept\n', 'codex/agents/current.toml': b'name="current"'}
        files = {key: sha256(value).hexdigest() for key, value in kept.items()}
        info = {'files': files | dict.fromkeys(deleted, sha256(b'gone').hexdigest()),
                'preferences': {'model': 'demo'}}
        _, final = sync.merge(info, info, dict.fromkeys(deleted), {})
        self.assertEqual(final['files'], files)
        for key, value in kept.items():
            path = repo / 'profile' / key
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(value)
        (repo / 'snapshot.json').write_bytes(sync.encoded(final))
        self.assertIn('FILES OK', self.invoke(repo=repo))
        self.assertIn('changed=0', self.invoke('--check', repo=repo))
        for key in deleted:
            self.assertFalse((self.dest / ('.' + key)).exists())
        for key, value in kept.items():
            self.assertEqual((self.dest / ('.' + key)).read_bytes(), value)

    def test_bad_checksum(self):
        import shutil
        copy = self.dest.parent / 'bad'
        source = copy / 'profile/codex'
        source.mkdir(parents=True)
        shutil.copyfile(REPO / 'install.py', copy / 'install.py')
        snapshot = json.loads((REPO / 'snapshot.json').read_bytes())
        snapshot['files'] = {name: value for name, value in snapshot['files'].items()
                             if name == 'codex/AGENTS.md' or name.endswith('project-hooks.example.json')}
        (copy / 'snapshot.json').write_text(json.dumps(snapshot))
        (source / 'AGENTS.md').write_bytes(b'corrupt')
        self.assertIn('SHA256 mismatch', self.invoke(repo=copy, code=1))
        self.assertFalse(self.dest.exists())

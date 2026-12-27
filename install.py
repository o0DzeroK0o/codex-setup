"""Restore the personal Codex profile. A custom target always runs offline."""
import argparse
from datetime import datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import tomllib


def long_root(path):
    """Use extended Win32 paths if deeply nested files could exceed MAX_PATH."""
    raw = str(path)
    if os.name != 'nt' or len(raw) < 105 or raw.startswith('\\\\?\\'):
        return path
    return Path('\\\\?\\UNC\\' + raw[2:] if raw.startswith('\\\\') else '\\\\?\\' + raw)


ROOT = long_root(Path(__file__).resolve().parent)
PROFILE = ROOT / 'profile'
CONFIG = '.codex/config.toml'
EXAMPLE = 'codex/skills/lauren-verify/scripts/project-hooks.example.json'


def safe_path(base, key, checked=None):
    path = base
    for part in key.split('/'):
        if (not part or part.startswith('..') or part in {'.', '.git'}
                or part.endswith(('.', ' ')) or re.search(r'[:\\*?<>|"\x00-\x1f]', part)
                or (os.path.isreserved(part) if hasattr(os.path, 'isreserved') else Path(part).is_reserved())):
            raise ValueError('unsafe path ' + key)
        path = path / part
        if checked is not None and path in checked:
            continue
        if checked is not None:
            checked.add(path)
        try:
            meta = path.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(meta.st_mode) or getattr(meta, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError('unsafe link ' + str(path))
    return path


def snapshot():
    info = json.loads((ROOT / 'snapshot.json').read_bytes())
    files = info['files']
    seen, checked = set(), set()
    for key in files:
        root_script = re.fullmatch(r'codex/[^./][^/]*\.(?:py|ps1|psm1|cmd|bat|sh|bash|js|cjs|mjs|ts|rb|lua|pl)', key, re.I)
        if (key.casefold() in seen or not (root_script or key.startswith(('agents/skills/', 'codex/skills/',
                'codex/project-workflow/', 'codex/agents/', 'codex/scripts/', 'agents/scripts/',
                'codex/prompts/', 'codex/rules/', 'codex/hooks/')) or key in {
                    'codex/AGENTS.md', 'codex/tools/puppeteer/package.json',
                    'codex/tools/puppeteer/package-lock.json'})):
            raise ValueError('unsafe file ' + key)
        safe_path(PROFILE, key, checked)
        seen.add(key.casefold())
    if 'codex/AGENTS.md' not in files:
        raise ValueError('Incomplete snapshot')
    return info


def render(home, key, data):
    if key == EXAMPLE:
        example = json.loads(data)
        cmd = example['hooks']['PostToolUse'][0]['hooks'][0]
        hook = home / '.codex/skills/lauren-verify/scripts/guide_hook.py'
        cmd['command'] = cmd['command'].replace('{{PYTHON}}', sys.executable).replace('{{GUIDE_HOOK}}', str(hook))
        return (json.dumps(example, indent=2) + '\n').encode()
    return data


def same_template(before, after):
    """Only a change to the Python path in our generated example is safe to refresh."""
    try:
        cmd = json.loads(before)['hooks']['PostToolUse'][0]['hooks'][0]['command']
        match = re.match(r'^"([^"]+[\\/]python\.exe)" -I -B -S "', cmd, re.I)
        if match and Path(match[1]).is_absolute():
            old = json.dumps(match[1])[1:-1].encode()
            new = json.dumps(sys.executable)[1:-1].encode()
            return before.replace(old, new, 1) == after
    except (ValueError, KeyError, IndexError, TypeError):
        return False
    return False


def table(header, params):
    yield f'[{header}]'
    for key, value in params.items():
        if isinstance(value, dict):
            yield from (f'{key}.{item} = {json.dumps(val)}' for item, val in value.items())
        else:
            yield f'{key} = {json.dumps(value)}'


def new_tables(key, value, current):
    if key in current and not isinstance(current[key], dict):
        raise ValueError('invalid section ' + key)
    if key in ('plugins', 'mcp_servers'):
        for name, params in value.items():
            if name not in current.get(key, {}):
                yield from table(key + '.' + json.dumps(name), params)
    elif key not in current:
        yield from table(key, value)


def merge_config(original, defaults):
    """Add absent keys while keeping the user's settings and comments intact."""
    try:
        old = original.decode('utf-8-sig')
        current = tomllib.loads(old)
        prefix, suffix = [], []
        for key, value in defaults.items():
            if isinstance(value, dict):
                suffix.extend(new_tables(key, value, current))
            elif key not in current:
                prefix.append(f'{key} = {json.dumps(value)}')
        if not prefix and not suffix:
            return original
        result = ''.join(line + '\n' for line in prefix) + old
        if suffix:
            result = result.rstrip('\n') + '\n\n' + '\n'.join(suffix) + '\n'
        tomllib.loads(result)
        return result.encode('utf8')
    except ValueError as err:
        raise ValueError(f'config.toml: {err}') from None


def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
        tmp = Path(file.name)
        try:
            file.write(data)
        except BaseException:
            file.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def commit(home, changes):
    backup = safe_path(home, 'codex-backups/' + datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
    if any(before is not None for _, before, _ in changes):
        backup.mkdir(parents=True, exist_ok=False)
        print('Backup:', backup)
        for path, before, _ in changes:
            if before is not None:
                atomic(backup / path.relative_to(home), before)
    done = []
    try:
        for path, before, after in changes:
            if (path.read_bytes() if path.exists() else None) != before:
                raise ValueError('File changed during setup: ' + str(path))
            atomic(path, after)
            done.append((path, before, after))
        for path, _, after in done:
            if path.read_bytes() != after:
                raise ValueError('Readback failed: ' + str(path))
    except BaseException:
        for path, before, after in reversed(done):
            if path.is_file() and path.read_bytes() == after:
                if before is None:
                    path.unlink()
                else:
                    atomic(path, before)
        raise


def restore(home, args, info):
    changes, conflicts = [], []
    checked = set()
    for key, digest in info['files'].items():
        data = (PROFILE / key).read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError('SHA256 mismatch: ' + key)
        dest = safe_path(home, '.' + key, checked)
        data = render(home, key, data)
        before = dest.read_bytes() if dest.exists() else None
        if data != before:
            changes.append((dest, before, data))
            if before is not None and not args.replace and not (key == EXAMPLE and same_template(before, data)):
                conflicts.append(key)
    config = safe_path(home, CONFIG)
    old = config.read_bytes() if config.exists() else None
    updated = merge_config(old or b'', info['preferences'])
    if updated != old:
        changes.append((config, old, updated))
    print('PLAN', home, 'files=' + str(len(info['files'])), 'changed=' + str(len(changes)))
    if args.check and changes:
        raise ValueError('Missing or modified: ' + ', '.join(str(p.relative_to(home)) for p, _, _ in changes[:6]))
    if conflicts:
        raise ValueError('Conflict, no changes. Review before --replace: ' + ', '.join(conflicts[:6]))
    if args.dry_run:
        return
    if changes:
        commit(home, changes)
    print('FILES OK')


def main():
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument('--target', type=Path, help='Destination user directory. Implies --files-only.')
    cli.add_argument('--files-only', action='store_true', help='Skip all downloads and tool installation')
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--dry-run', action='store_true', help='Plan file changes only')
    mode.add_argument('--check', action='store_true', help='Compare installed files with the snapshot')
    mode.add_argument('--replace', action='store_true', help='Back up and replace conflicting managed files')
    args = cli.parse_args()
    home = (args.target or Path.home()).resolve()
    try:
        if not args.target and os.environ.get('CODEX_HOME') and Path(os.environ['CODEX_HOME']).resolve() != home / '.codex':
            raise ValueError('Custom CODEX_HOME. Use --target with a clean user folder instead.')
        info = snapshot()
        restore(long_root(home), args, info)
        if not (args.dry_run or args.check or args.files_only or args.target):
            sys.path.insert(0, str(ROOT))
            import online
            code = online.setup(home, info, safe_path, merge_config, commit)
            if code in (0, online.GUIDE_REVIEW):
                print('Checking GitHub owner before enabling automatic backup...', flush=True)
                result = subprocess.run([sys.executable, '-I', '-B', '-X', 'utf8',
                                         ROOT / 'enable_sync.py', '--enable', '--browser-login'])
                if result.returncode:
                    print('Auto-sync setup incomplete. Resolve the issue above and reopen Setup.cmd to retry.')
                    return 2
                if code == online.GUIDE_REVIEW:
                    return 2
                print('\nSETUP OK. Restart Codex and sign in. Review plugin permissions in Codex.')
            return code
        return 0
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        print('ERROR:', exc, file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())

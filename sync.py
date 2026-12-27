"""One-way backup. Read selected files as data, never import or execute them."""
import argparse
import base64
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha1, sha256
import http.client
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import tomllib

OWNER = 'o0DzeroK0o'
REPO = 'codex-setup'
REPO_ID = 1513393310
BRANCH = 'main'
ROOT = Path(__file__).resolve().parent
FOLDERS = ('codex/skills', 'agents/skills', 'codex/agents', 'codex/project-workflow',
           'codex/scripts', 'agents/scripts', 'codex/rules', 'codex/prompts', 'codex/hooks')
FIXED = ('codex/AGENTS.md', 'codex/tools/puppeteer/package.json',
         'codex/tools/puppeteer/package-lock.json')
SCRIPTS = set('.py .ps1 .psm1 .cmd .bat .sh .bash .js .cjs .mjs .ts .rb .lua .pl'.split())
TEXT = SCRIPTS | set(('.toml .md .mdx .json .jsonc .yaml .yml .txt .rst .svg .java .go .rs '
                      '.html .css .tsx .jsx .xml .license .rules .sql .ini .lock .psd1 .jinja2').split())
EXCLUDE = {'__pycache__', 'node_modules', 'venv', 'cache', 'logs', 'sessions', 'credentials',
           'secrets', 'backup', 'backups', 'tmp', 'temp', 'auth', 'history', 'tokens'}
PRIVATE = re.compile(r'(?i)(^|[-_.])(auth|credentials?|cookies?|passwords?|secrets?|tokens?|private|'
                     r'api[-_]?key|session|history|backup|bak|local|env)(?:[-_.]|$)')
SECRET = re.compile(
    rb'(?i)(?:\b(?:sk-|gh[pousr]_|github_pat_|xox[baprs]-|glpat-)[a-z0-9_-]{16,}'
    rb'|-----BEGIN [A-Z ]*PRIVATE KEY-----|(?-i:\b(?:AKIA|ASIA)[0-9A-Z]{16}\b|AIza[\w-]{35})'
    rb'|\beyJ[\w-]{12,}\.[\w-]{10,}\.[\w-]{8,}|https?://[^\s/@:]+:[^\s/@]+@'
    rb'|\bbearer\s+[a-z0-9._~+/-]{12,}|[?&](?:access_token|token|sig|key)=[^&#\s]{8,}'
    rb'|(?:passw(?:or)?d|client[_-]?secret|api[_-]?key|token|authorization|secret)[\'"]?\s*[:=]\s*'
    rb'[\'"]?[^\s\'"\{\[\$%<]{6,}|[a-z]:[\\/]+users[\\/]+[^/\\\s]+[\\/])')
LIMIT = 12 * 1024 ** 2


class Blocked(Exception):
    """Only fixed, non-sensitive messages from this exception are logged."""


class AuthenticationRequired(Blocked):
    """Only interactive setup may retry a missing or rejected credential."""

    def __init__(self, *, rejected=False):
        super().__init__('GitHub HTTP 401' if rejected else 'GitHub authentication required')
        self.rejected = rejected


def full_path(path):
    # Win32 can return ERROR_PATH_NOT_FOUND for an existing long path.
    raw = str(path.absolute())
    if os.name != 'nt' or raw.startswith('\\\\?\\'):
        return path
    return Path('\\\\?\\UNC\\' + raw[2:] if raw.startswith('\\\\') else '\\\\?\\' + raw)


def linked(path):
    try:
        meta = path.lstat()
    except FileNotFoundError:
        return False
    return bool(stat.S_ISLNK(meta.st_mode)
                or getattr(meta, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
                or stat.S_ISREG(meta.st_mode) and meta.st_nlink > 1)


def checked(base, key):
    path = base
    for part in key.split('/'):
        path /= part
        if linked(path):
            raise Blocked('linked source refused')
    return path


def walk(folder, known):
    for path in sorted(folder.iterdir()):
        name = path.name.lower()
        if name.startswith('.') or name in EXCLUDE or linked(path):
            continue
        if path.is_dir():
            yield from walk(path, known)
        elif (path in known or not PRIVATE.search(name)) and (
                path.suffix.lower() in TEXT or name in {'license', 'license-mit', 'notice', 'dockerfile'}):
            yield path


def sources(home, base):
    known = {home / ('.' + name) for name in base['files']}
    for key in FIXED:
        path = checked(home, '.' + key)
        if path.is_file() and not linked(path):
            yield path
    for key in FOLDERS:
        folder = checked(home, '.' + key)
        if folder.is_dir():
            yield from walk(folder, known)
    for path in (home / '.codex').iterdir():
        if (path.suffix.lower() in SCRIPTS and not path.name.startswith('.')
                and not PRIVATE.search(path.name) and not linked(path) and path.is_file()):
            yield path


def portable(key, data, home):
    if key == 'codex/skills/film-2d/references/lemo-bridge.md':
        data = data.replace(b'D:/pland-video/.runtime/lemo-opuscar', b'~/lemo-opuscar')
        return data.replace(home.as_posix().encode() + b'/', b'~/')
    if key == 'codex/skills/lauren-verify/scripts/project-hooks.example.json':
        doc = json.loads(data)
        hook = doc['hooks']['PostToolUse'][0]['hooks'][0]
        hook['command'] = '"{{PYTHON}}" -I -B -S "{{GUIDE_HOOK}}"'
        return encoded(doc)
    return data


def encoded(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + '\n').encode()


def preferences(path):
    raw = tomllib.loads(path.read_text('utf-8-sig'))
    result = {}
    for key in ('model', 'model_provider', 'model_reasoning_effort', 'model_reasoning_summary',
                'model_verbosity', 'service_tier', 'personality', 'web_search', 'review_model'):
        if key in raw:
            value = raw[key]
            if not isinstance(value, str) or not re.fullmatch(r'[\w.-]{1,80}', value) or SECRET.search(value.encode()):
                raise Blocked('unsupported or sensitive model preference')
            result[key] = value
    for key in ('model_context_window', 'model_auto_compact_token_limit'):
        if type(raw.get(key)) is int:
            result[key] = raw[key]
    for group, keys in {'skills': ('max_context_tokens',), 'windows': ('sandbox',),
                        'desktop': ('conversationDetailMode', 'ambient-suggestions-enabled')}.items():
        for key in keys:
            value = raw.get(group, {}).get(key)
            if type(value) in (bool, int) or (isinstance(value, str)
                    and re.fullmatch(r'[\w.-]{1,60}', value) and not SECRET.search(value.encode())):
                result.setdefault(group, {})[key] = value
    for key, enabled in raw.get('features', {}).items():
        if type(enabled) is bool and re.fullmatch('[a-z0-9_]{1,64}', key):
            result.setdefault('features', {})[key] = enabled
    for name, settings in raw.get('plugins', {}).items():
        if re.fullmatch(r'[\w.-]+@(openai-bundled|openai-primary-runtime|ecc|rea)', name):
            if type(settings.get('enabled')) is bool:
                result.setdefault('plugins', {})[name] = {'enabled': settings['enabled']}
    return result


def flagged_lines(data):
    """Fingerprint whole lines, including all lines of a multiline match."""
    last_end = -1
    for match in SECRET.finditer(data):
        if match.end() <= last_end:
            continue
        start = data.rfind(b'\n', 0, match.start()) + 1
        end = data.find(b'\n', match.end())
        last_end = len(data) if end == -1 else end
        yield sha256(data[start:last_end]).hexdigest()


def blob_id(data):
    """Compute the Git object ID for comparison with GitHub's tree, not for authentication."""
    header = b'blob %d\0' % len(data)
    return sha1(header + data, usedforsecurity=False).hexdigest()


def known_lines(profile, files, blob_ids=None):
    profile = full_path(profile)
    result = {}
    for key, digest in files.items():
        path = checked(profile, key)
        if not path.is_file() or path.stat().st_size > LIMIT:
            continue
        data = path.read_bytes()
        if sha256(data).hexdigest() == digest:
            if blob_ids is not None:
                blob_ids[digest] = blob_id(data)
            hits = list(flagged_lines(data))
            if hits:
                result[key] = hits
    return result


def check_content(key, payload, files):
    if SECRET.search(key.encode()) or b'\0' in payload or b'PRIVATE KEY-----' in payload.upper():
        raise Blocked('sensitive or binary content')
    hits = Counter(flagged_lines(payload))
    if not hits:
        return
    if key not in files:
        raise Blocked('sensitive or binary content')
    cached = ROOT / 'known-lines.json'
    if cached.exists():
        known = json.loads(cached.read_bytes())
    else:
        known = known_lines(ROOT / 'profile', {key: files[key]})
    if hits - Counter(known.get(key, [])):
        raise Blocked('sensitive or binary content')


def deletion_root(key):
    parts = key.split('/')
    if any(p in ('', '.', '..', '.git') or p.endswith(('.', ' ')) or
           re.search(r'[:\\*?<>|"\x00-\x1f]', p) or
           (os.path.isreserved(p) if hasattr(os.path, 'isreserved') else Path(p).is_reserved()) for p in parts):
        raise Blocked('unsafe deletion path')
    script = Path(key).suffix.lower() in SCRIPTS
    if len(parts) == 2 and parts[0] == 'codex' and script:
        return 'codex'
    root = '/'.join(parts[:2])
    if len(parts) >= 3 and root in FOLDERS and (
            parts[1] in ('skills', 'agents', 'scripts') or script):
        return root
    return None


def absent(home, candidates):
    """Require actual absence. A file missing from the filtered scan may still exist."""
    home = full_path(home)
    ready = set()
    for key in sorted(candidates):
        root = deletion_root(key)
        if not root:
            continue
        if root not in ready:
            folder = checked(home, '.' + root)
            if not folder.is_dir():
                raise Blocked('source root unavailable: ' + root)
            # Opening the directory distinguishes an unreadable root from an empty one.
            with os.scandir(folder) as listing:
                next(listing, None)
            ready.add(root)
        path = checked(home, '.' + key)
        try:
            meta = path.lstat()
        except FileNotFoundError:
            yield key
        else:
            if not stat.S_ISREG(meta.st_mode):
                raise Blocked('unexpected source type')


def delta(home, base):
    original = home
    home = full_path(home)
    prefs = preferences(checked(home, '.codex/config.toml'))
    data = {}
    unscanned = set(base['files'])
    seen = {k.casefold(): k for k in base['files']}
    for path in sources(home, base):
        key = path.relative_to(home).as_posix()[1:]
        unscanned.discard(key)
        if seen.setdefault(key.casefold(), key) != key or any(x.endswith((' ', '.')) for x in key.split('/')):
            raise Blocked('ambiguous path')
        if path.stat().st_size > LIMIT:
            raise Blocked('file over 12 MiB')
        payload = portable(key, path.read_bytes(), original)
        if sha256(payload).hexdigest() == base['files'].get(key):
            continue
        check_content(key, payload, base['files'])
        payload.decode('utf8')
        if key.endswith('.toml'):
            tomllib.loads(payload.decode('utf-8-sig'))
        if key.endswith('/SKILL.md') and not payload.strip():
            raise Blocked('empty skill')
        data[key] = payload
    if sum(map(len, data.values())) > 24 * 1024 ** 2 or len(data) > 500:
        raise Blocked('batch over 24 MiB or 500 files')
    data.update(dict.fromkeys(absent(home, unscanned)))
    changes = {}
    for key, value in prefs.items():
        old = base['preferences'].get(key)
        if isinstance(value, dict):
            value = {k: v for k, v in value.items() if (old or {}).get(k) != v}
            if not value:
                continue
        if value != old:
            changes[key] = value
    return data, changes


def merge(base, remote, payload, prefs):
    """Apply only changed local entries. A concurrent edit of the same key stops the batch."""
    result = deepcopy(remote)
    local = deepcopy(base)

    def apply(left, right, key, new):
        if right.get(key) not in (left.get(key), new):
            raise Blocked('remote conflict')
        left[key] = right[key] = new

    for key, data in payload.items():
        if data is None:
            if not deletion_root(key) or key not in local['files']:
                raise Blocked('untracked deletion')
            if result['files'].get(key) not in (None, local['files'][key]):
                raise Blocked('remote conflict')
            local['files'].pop(key)
            result['files'].pop(key, None)
            continue
        apply(local['files'], result['files'], key, sha256(data).hexdigest())
    for name, value in prefs.items():
        left, right = local['preferences'], result['preferences']
        if isinstance(value, dict):
            for key, sub in value.items():
                apply(left.setdefault(name, {}), right.setdefault(name, {}), key, sub)
        else:
            apply(left, right, name, value)
    result['files'] = dict(sorted(result['files'].items()))
    return local, result


def save(path, obj):
    data = encoded(obj)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as output:
        temp = Path(output.name)
        output.write(data)
        output.flush()
        os.fsync(output.fileno())
    temp.replace(path)


def remember_blobs(state, updates):
    """Cache verified SHA-256 to Git ID mappings for large skill removals."""
    path = state / 'blob-ids.json'
    if updates:
        ids = json.loads(path.read_bytes()) if path.exists() else {}
        save(path, ids | updates)


def cycle(home, state, connect, wait=4, dry=False):
    baseline = state / 'baseline.json'
    pending = state / 'pending.json'
    missing = state / 'missing.json'
    base = json.loads(baseline.read_bytes())
    remote = None
    recovered = None
    if pending.exists():
        queued = json.loads(pending.read_bytes())
        remote = connect()
        head, current = remote.latest()
        if head == queued['commit'] or current == queued['result']:
            recovered = queued['commit']
            base = queued['local']
            if not dry:
                save(baseline, base)
        elif head != queued['parent']:
            raise Blocked('remote conflict after interruption')
        if not dry:
            pending.unlink()
    try:
        payload, prefs = delta(home, base)
    except Exception:
        if not dry:
            missing.unlink(missing_ok=True)
        raise
    removed = {k: base['files'][k] for k, value in payload.items() if value is None}
    if not removed and not dry:
        missing.unlink(missing_ok=True)
    if not payload and not prefs:
        return {'status': 'recovered' if recovered else 'unchanged', 'commit': recovered}
    summary = {'files': len(payload) - len(removed), 'deleted': len(removed),
               'setting_groups': sorted(prefs)}
    if dry:
        return dict(summary, status='planned')
    if removed and (not missing.exists() or json.loads(missing.read_bytes()) != removed):
        save(missing, removed)
        return dict(summary, status='confirming')
    if wait:
        time.sleep(wait)
        if delta(home, base) != (payload, prefs):
            missing.unlink(missing_ok=True)
            raise Blocked('source still changing')
    remote = remote or connect()
    parent, current = remote.latest()
    local, result = merge(base, current, payload, prefs)
    if result == current:
        save(baseline, local)
        missing.unlink(missing_ok=True)
        return dict(summary, status='recovered', commit=parent)
    outgoing = {k: v for k, v in payload.items() if current['files'].get(k) != result['files'].get(k)}
    remember_blobs(state, {local['files'][k]: blob_id(v) for k, v in outgoing.items() if v is not None})
    commit = remote.prepare(parent, outgoing, result)
    if removed and delta(home, base) != (payload, prefs):
        missing.unlink(missing_ok=True)
        raise Blocked('source still changing')
    save(pending, dict(parent=parent, commit=commit, local=local, result=result))
    remote.publish(commit)
    head, observed = remote.latest()
    if (head, observed) != (commit, result):
        raise Blocked('pending verification')
    save(baseline, local)
    pending.unlink()
    missing.unlink(missing_ok=True)
    return dict(summary, status='published', commit=commit)


def login():
    git = shutil.which('git.exe')
    if not git:
        raise Blocked('Git missing')
    query = f'protocol=https\nhost=github.com\nusername={OWNER}\n\n'
    result = subprocess.run([git, 'credential-manager', 'get'], input=query,
                            capture_output=True, text=True, timeout=40,
                            creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0),
                            env=dict(os.environ, GIT_TERMINAL_PROMPT='0', GCM_INTERACTIVE='never',
                                     GCM_TRACE_SECRETS='0'))
    fields = dict(line.split('=', 1) for line in result.stdout.splitlines() if '=' in line)
    if result.returncode or not fields.get('password'):
        raise AuthenticationRequired()
    return fields['password']


class GitHub:
    prefix = f'/repos/{OWNER}/{REPO}'

    def __init__(self):
        self.token = login()
        if self.request('/user')['login'] != OWNER:
            raise Blocked('wrong account')
        self.check_owner()

    def request(self, path, method='GET', payload=None):
        client = http.client.HTTPSConnection('api.github.com', timeout=40)
        try:
            client.request(method, path, json.dumps(payload, ensure_ascii=False).encode() if payload else None, {
                'User-Agent': 'CodexProfileSync/1', 'Authorization': 'Bearer ' + self.token,
                'Accept': 'application/vnd.github+json', 'Content-Type': 'application/json'})
            response = client.getresponse()
            if response.status == 401:
                raise AuthenticationRequired(rejected=True)
            if response.status not in (200, 201):
                raise Blocked('GitHub HTTP ' + str(response.status))
            return json.loads(response.read())
        finally:
            client.close()

    def check_owner(self):
        repo = self.request(self.prefix)
        if (repo.get('id') != REPO_ID or repo.get('private') is not True
                or repo.get('visibility') != 'private' or repo.get('full_name') != OWNER + '/' + REPO
                or not repo.get('permissions', {}).get('push') or repo.get('archived')):
            raise Blocked('private writable owner repository required')

    def latest(self):
        head = self.request(self.prefix + '/git/ref/heads/' + BRANCH)['object']['sha']
        self.tree = self.request(self.prefix + '/git/commits/' + head)['tree']['sha']
        item = self.request(self.prefix + '/contents/snapshot.json?ref=' + head)
        if item['encoding'] != 'base64':
            raise Blocked('unsupported manifest')
        self.snapshot = json.loads(base64.b64decode(item['content']))
        return head, self.snapshot

    def tree_files(self, sha):
        tree = self.request(self.prefix + '/git/trees/' + sha + '?recursive=1')
        if tree.get('truncated'):
            raise Blocked('incomplete remote tree')
        files = {}
        for item in tree['tree']:
            if item.get('type') == 'tree':
                continue
            key = item['path'].casefold()
            if key in files:
                raise Blocked('ambiguous remote path')
            files[key] = item
        return files

    def verify_files(self, payload):
        if not payload:
            return {}
        files = self.tree_files(self.tree)
        cache = ROOT / 'blob-ids.json'
        ids = json.loads(cache.read_bytes()) if cache.exists() else {}
        for key in payload:
            path = 'profile/' + key
            entry = files.get(path.casefold())
            old = self.snapshot['files'].get(key)
            if not entry and not old and payload[key] is not None:
                check_content(key, payload[key], {})
                continue
            if not old or not entry or entry['path'] != path or entry['mode'] != '100644':
                raise Blocked('remote file conflict')
            if payload[key] is None and old in ids:
                if entry['sha'] != ids[old]:
                    raise Blocked('remote file differs from manifest')
                continue
            blob = self.request(self.prefix + '/git/blobs/' + entry['sha'])
            previous = base64.b64decode(blob['content'])
            if sha256(previous).hexdigest() != old:
                raise Blocked('remote file differs from manifest')
            if payload[key] is not None and Counter(flagged_lines(payload[key])) - Counter(flagged_lines(previous)):
                raise Blocked('sensitive or binary content')
        return files

    def entries(self, payload, info):
        entries = []
        updates = {'profile/' + key: data for key, data in payload.items()}
        updates['snapshot.json'] = encoded(info)
        if len(updates['snapshot.json']) >= 1024 * 1024:
            raise Blocked('manifest over 1 MiB')
        for name, data in updates.items():
            entry = dict(path=name, mode='100644', type='blob')
            if data is None:
                key = name.removeprefix('profile/')
                if not deletion_root(key) or key not in self.snapshot['files'] or key in info['files']:
                    raise Blocked('untracked deletion')
                entry['sha'] = None
            elif len(data) < 256 * 1024:
                entry['content'] = data.decode('utf8')
            else:
                blob = dict(encoding='base64', content=base64.b64encode(data).decode('ascii'))
                entry['sha'] = self.request(self.prefix + '/git/blobs', 'POST', blob)['sha']
            entries.append(entry)
        return entries

    def verify_deletion_tree(self, before, sha, payload, info):
        expected = {v['path']: (v['mode'], v['sha']) for v in before.values()}
        for key, data in payload.items():
            path = 'profile/' + key
            if data is None:
                expected.pop(path)
            else:
                expected[path] = ('100644', blob_id(data))
        expected['snapshot.json'] = ('100644', blob_id(encoded(info)))
        actual = {v['path']: (v['mode'], v['sha']) for v in self.tree_files(sha).values()}
        if actual != expected:
            raise Blocked('unexpected deletion tree')

    def prepare(self, parent, payload, info):
        before = self.verify_files(payload)
        self.check_owner()
        body = dict(base_tree=self.tree, tree=self.entries(payload, info))
        tree = self.request(self.prefix + '/git/trees', 'POST', body)
        if tree.get('truncated'):
            raise Blocked('incomplete tree')
        if None in payload.values():
            self.verify_deletion_tree(before, tree['sha'], payload, info)
        body = dict(message='Sync Codex profile and portable settings', tree=tree['sha'], parents=[parent])
        return self.request(self.prefix + '/git/commits', 'POST', body)['sha']

    def publish(self, commit):
        self.check_owner()
        ref = self.prefix + '/git/refs/heads/' + BRANCH
        self.request(ref, 'PATCH', dict(sha=commit, force=False))


def record(state, report):
    previous = state / 'status.json'
    history = state / 'events.jsonl'
    result = {'utc': datetime.now(timezone.utc).isoformat(timespec='seconds'), **report}
    save(previous, result)
    if report['status'] != 'unchanged':
        if history.exists() and history.stat().st_size > 256 * 1024:
            history.replace(state / 'events.old.jsonl')
        with history.open('a', encoding='utf8') as out:
            out.write(json.dumps(result) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--run', action='store_true')
    mode.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    home = Path.home()
    if args.dry_run:
        base = ROOT / 'baseline.json'
        if not base.is_file():
            base = ROOT / 'snapshot.json'
        files, prefs = delta(home, json.loads(base.read_bytes()))
        deleted = sum(v is None for v in files.values())
        print(json.dumps(dict(files=len(files) - deleted, deleted=deleted,
                              setting_groups=sorted(prefs), upload=False)))
        return 0
    if ROOT != Path(os.environ['LOCALAPPDATA']) / 'CodexProfileSync':
        raise SystemExit('Use the installed copy')
    import msvcrt
    with (ROOT / 'sync.lock').open('a+b') as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            return 3
        try:
            report = cycle(home, ROOT, GitHub)
        except Exception as exc:
            reason = str(exc) if isinstance(exc, Blocked) else type(exc).__name__
            report = dict(status='error', reason=reason)
        record(ROOT, report)
        if sys.stdout is not None:
            print(json.dumps(report))
        return int(report['status'] == 'error')


if __name__ == '__main__':
    raise SystemExit(main())

"""Versioned, channel-scoped production memory; no model or external services."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

DOMAINS = {'character', 'environment', 'prop', 'camera', 'motion', 'story',
           'edit', 'sound', 'typography', 'pipeline'}
BENCHMARKS = ['identity', 'contact', 'space', 'camera', 'continuity', 'sound-text', 'story']
OUTPUTS = {'video', 'outro', 'thumbnail'}
BASE_FILES = ('channel.json', 'STYLE.md', 'benchmarks.json')


def stamp():
    return datetime.now(timezone.utc).isoformat()


def slug(value):
    if not isinstance(value, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', value) or len(value) > 64:
        raise ValueError('Invalid slug; use lowercase ASCII letters, digits and hyphens.')
    return value


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def encode(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + '\n'


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def inside(root, relative):
    # Treat Windows drive/UNC syntax as invalid even on non-Windows hosts.
    if not isinstance(relative, str) or not relative or '\\' in relative or ':' in relative:
        raise ValueError('Expected a portable relative path.')
    rel = Path(relative)
    if rel.is_absolute() or '..' in rel.parts:
        raise ValueError('Path escapes channel directory.')
    target = (root / rel).resolve()
    if not target.is_relative_to(root.resolve()) or target == root.resolve():
        raise ValueError('Path escapes channel directory.')
    return target


def channel_dir(root, channel):
    root = Path(root).resolve()
    folder = inside(root, slug(channel))
    if not folder.is_dir():
        raise ValueError('Channel does not exist.')
    return folder


def atomic_json(path, value):
    fd, temp = tempfile.mkstemp(prefix='.memory-', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as stream:
            stream.write(encode(value))
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
    finally:
        if Path(temp).exists():
            Path(temp).unlink()


@contextmanager
def locked(folder):
    lock = folder / '.film-memory.lock'
    # Do not remove an existing lock: another writer may still own it.
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    try:
        os.close(fd)
        yield
    finally:
        lock.unlink()


def validate(root, channel):
    folder = channel_dir(root, channel)
    for name in (*BASE_FILES, 'lessons.json'):
        if not inside(folder, name).is_file():
            raise ValueError('Missing channel file: ' + name)
    profile = read(folder / 'channel.json')
    if profile.get('schema_version') != 1 or profile.get('channel_id') != channel:
        raise ValueError('Channel identity/schema mismatch.')
    if type(profile.get('version')) is not int or profile['version'] < 1:
        raise ValueError('Channel version must be a positive integer.')
    if profile.get('status') not in {'draft', 'candidate', 'approved'}:
        raise ValueError('Invalid channel status.')
    if not isinstance(profile.get('name'), str) or not profile['name'].strip():
        raise ValueError('Channel name is required.')
    if not (folder / 'STYLE.md').read_text(encoding='utf-8').strip():
        raise ValueError('STYLE.md is empty.')
    benchmarks = read(folder / 'benchmarks.json')
    if not isinstance(benchmarks, list) or not benchmarks:
        raise ValueError('At least one benchmark is required.')
    ids = [slug(item['id']) for item in benchmarks]
    if len(set(ids)) != len(ids):
        raise ValueError('Duplicate benchmark ID.')
    for item in benchmarks:
        if not isinstance(item.get('criterion'), str) or not item['criterion'].strip():
            raise ValueError('Benchmark needs an observable criterion.')
        if 'outputs' in item:
            output_scope(item['outputs'])
    memory = read(folder / 'lessons.json')
    if memory.get('channel_id') != channel or memory.get('schema_version') != 1:
        raise ValueError('Lessons belong to a different channel/schema.')
    if not isinstance(memory.get('lessons'), list):
        raise ValueError('Lessons must be a list.')
    seen = set()
    for lesson in memory['lessons']:
        if lesson.get('channel_id') != channel or lesson.get('status') not in {'candidate', 'accepted', 'rejected', 'superseded'}:
            raise ValueError('Invalid lesson channel/status.')
        lesson_id = slug(lesson['id'])
        if lesson_id in seen:
            raise ValueError('Duplicate lesson ID.')
        seen.add(lesson_id)
        if 'outputs' in lesson:
            output_scope(lesson['outputs'])
    return folder, profile, benchmarks, memory


def baseline(folder):
    return {name: digest(inside(folder, name)) for name in BASE_FILES}


def output_scope(value):
    if not isinstance(value, list) or not value or any(v not in OUTPUTS for v in value) or len(set(value)) != len(value):
        raise ValueError('Outputs must be a nonempty unique list of video/outro/thumbnail.')
    return value


def init(root, channel, name):
    slug(channel)
    if not name.strip():
        raise ValueError('Name is required.')
    root = Path(root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    folder = inside(root, channel)
    folder.mkdir()  # Existing channels are never overwritten.
    profile = {'schema_version': 1, 'channel_id': channel, 'name': name,
               'version': 1, 'status': 'draft', 'created': stamp(),
               'identity_locks': [], 'source_notes': [], 'technique_base': None}
    (folder / 'channel.json').write_text(encode(profile), encoding='utf-8')
    (folder / 'STYLE.md').write_text('# ' + name + '\n\nDraft: establish the look from the brief and references before production.\n', encoding='utf-8')
    criteria = {
        'identity': 'Identity remains consistent across required views and expressions.',
        'contact': 'Hands, props, ownership and occlusion remain correct during contact.',
        'space': 'Scale, floor contact, depth and lighting are consistent.',
        'camera': 'Camera keeps targets readable without exposing empty set edges.',
        'continuity': 'Shot states connect; rendering time samples in any order is deterministic.',
        'sound-text': 'Final audio, captions and action cues are intelligible and synchronized.',
        'story': 'The setup, change and payoff are understandable at full speed.'}
    (folder / 'benchmarks.json').write_text(encode([{'id': key, 'criterion': criteria[key]} for key in BENCHMARKS]), encoding='utf-8')
    (folder / 'lessons.json').write_text(encode({'schema_version': 1, 'channel_id': channel, 'lessons': []}), encoding='utf-8')
    return {'channel': str(folder), 'status': 'draft'}


def snapshot(root, channel, output):
    folder = channel_dir(root, channel)
    output = Path(output)
    if output.resolve().is_relative_to(Path(root).resolve()):
        raise ValueError('Write snapshots in the film folder, outside channel storage.')
    with locked(folder):
        folder, profile, benchmarks, memory = validate(root, channel)
        current_baseline = baseline(folder)
        accepted = [v for v in memory['lessons'] if v['status'] == 'accepted' and v.get('baseline') == current_baseline]
        for item in accepted:
            evidence(folder, item['evidence'])
        result = {'schema_version': 1, 'created': stamp(), 'channel': profile,
                  'baseline': current_baseline,
                  'style': (folder / 'STYLE.md').read_text(encoding='utf-8'),
                  'benchmarks': benchmarks,
                  'lessons': accepted}
        # Exclusive creation protects previous renders and arbitrary existing files.
        with output.open('x', encoding='utf-8') as stream:
            stream.write(encode(result))
    return {'snapshot': str(output), 'status': profile['status']}


def evidence(folder, rows):
    if not isinstance(rows, list) or len(rows) != 3:
        raise ValueError('Supply exactly one before, after and review file.')
    checked = []
    roles = set()
    for row in rows:
        role = row.get('role')
        if role not in {'before', 'after', 'review'} or role in roles:
            raise ValueError('Invalid/duplicate evidence role.')
        roles.add(role)
        file = inside(folder, row.get('path'))
        if not file.is_file() or file.stat().st_size == 0:
            raise ValueError('Missing or empty evidence file.')
        if file in [folder / name for name in (*BASE_FILES, 'lessons.json')]:
            raise ValueError('Channel configuration is not before/after evidence.')
        sha = digest(file)
        if row.get('sha256') is not None and row['sha256'] != sha:
            raise ValueError('Evidence changed after recording.')
        checked.append({'role': role, 'path': row['path'], 'sha256': sha})
    by_role = {row['role']: row for row in checked}
    if by_role['before']['sha256'] == by_role['after']['sha256']:
        raise ValueError('Before and after evidence must differ.')
    return checked


def record(root, channel, source):
    folder = channel_dir(root, channel)
    item = read(source)
    if not isinstance(item, dict) or item.get('channel_id') != channel:
        raise ValueError('Lesson belongs to a different channel.')
    slug(item.get('id'))
    if item.get('domain') not in DOMAINS:
        raise ValueError('Invalid domain.')
    for key in ('finding', 'change', 'rule', 'applies_when', 'not_for'):
        if not isinstance(item.get(key), str) or not item[key].strip():
            raise ValueError('Missing lesson field: ' + key)
    outputs = output_scope(item.get('outputs', ['video', 'outro']))
    with locked(folder):
        folder, _, _, memory = validate(root, channel)
        if item.get('baseline', baseline(folder)) != baseline(folder):
            raise ValueError('Candidate baseline changed; review against the current channel first.')
        if any(v['id'] == item['id'] for v in memory['lessons']):
            raise ValueError('Lesson ID already exists; use a new revision ID.')
        item = {k: item[k] for k in ('channel_id', 'id', 'domain', 'finding', 'change', 'rule', 'applies_when', 'not_for')} | {
            'evidence': evidence(folder, item.get('evidence')),
            'baseline': baseline(folder), 'outputs': outputs, 'status': 'candidate', 'recorded': stamp()}
        memory['lessons'].append(item)
        atomic_json(folder / 'lessons.json', memory)
    return {'lesson': item['id'], 'status': 'candidate'}


def promote(root, channel, lesson_id):
    folder = channel_dir(root, channel)
    with locked(folder):
        folder, _, benchmarks, memory = validate(root, channel)
        item = next((v for v in memory['lessons'] if v['id'] == lesson_id), None)
        if item is None or item['status'] != 'candidate':
            raise ValueError('Expected an existing candidate.')
        if item['baseline'] != baseline(folder):
            raise ValueError('Channel/style/benchmarks changed; rerun review and record a new candidate.')
        rows = evidence(folder, item['evidence'])
        review = read(inside(folder, next(v['path'] for v in rows if v['role'] == 'review')))
        if review.get('decision') != 'accept' or not isinstance(review.get('reviewer'), str) or not review['reviewer'].strip():
            raise ValueError('Review must explicitly accept and identify the reviewer.')
        if type(review.get('identity_changed')) is not bool:
            raise ValueError('Review must state whether identity changed.')
        if review['identity_changed'] and (not isinstance(review.get('identity_approval'), str) or not review['identity_approval'].strip()):
            raise ValueError('Identity change requires a real approval reference.')
        results = review.get('results')
        outputs = output_scope(item.get('outputs', ['video', 'outro']))
        required = [v for v in benchmarks if set(v.get('outputs', OUTPUTS)) & set(outputs)]
        if not required or not isinstance(results, dict) or any(results.get(v['id']) != 'pass' for v in required):
            raise ValueError('Every applicable current benchmark must have an explicit pass.')
        item.update(status='accepted', accepted=stamp(), reviewer=review['reviewer'])
        atomic_json(folder / 'lessons.json', memory)
    return {'lesson': lesson_id, 'status': 'accepted', 'note': 'Structural/evidence checks only; visual quality depends on the recorded review.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    descriptions = {
        'init': 'Create a new channel profile.',
        'validate': 'Check the channel profile, benchmarks and lesson records.',
        'snapshot': 'Freeze the current style and eligible accepted lessons for a film.',
        'record': 'Record a candidate lesson and hash its review evidence.',
        'promote': 'Accept a reviewed candidate after checking applicable benchmarks.',
    }
    arguments = {'snapshot': 'OUTPUT_JSON', 'record': 'LESSON_JSON', 'promote': 'LESSON_ID'}
    for name, description in descriptions.items():
        sub = commands.add_parser(name, help=description, description=description)
        sub.add_argument('root', metavar='ROOT', help='Directory containing channel profiles.')
        sub.add_argument('channel', metavar='CHANNEL', help='Channel slug.')
        if name == 'init':
            sub.add_argument('--name', required=True, help='Channel display name.')
        if name in arguments:
            sub.add_argument('value', metavar=arguments[name])
    args = parser.parse_args(argv)
    try:
        if args.command == 'init':
            result = init(args.root, args.channel, args.name)
        elif args.command == 'validate':
            _, profile, benchmarks, memory = validate(args.root, args.channel)
            result = {'status': profile['status'], 'benchmarks': len(benchmarks), 'lessons': len(memory['lessons'])}
        else:
            result = globals()[args.command](args.root, args.channel, args.value)
        print(encode(result), end='')
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

"""Exact Root-authorized Source-to-Live mirror; default is read-only dry-run.

Per-file atomic publication, not an all-or-nothing batch. Partial publication
is reported without backups/rollback. No Source/Queue/Memory/Current writer.
"""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import secrets
import stat
import sys

PROJECT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
SOURCE = PROJECT / 'portable-runtime/.codex'
LIVE = Path('/Users/hinchamtsang/.codex')
EVIDENCE = PROJECT / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i'
PLAN = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-m/script-behavior-20261005/remaining-lineage-resolution-20261005/native-p/supported-remainder-20261006/next-remaining-evidence-20261006/payload-and-channel-verification-20261006/live3/LIVE3-EXACT-MIRROR-PLAN.json')
PLAN_SHA256 = '57f0852349fd91d9cdd922cfa8b7e3ba964ba155f7b23e8459ba2ea9190b9bf7'
O_DIRECTORY = os.O_DIRECTORY
AUTH_FIELDS = {
    'schema', 'operation', 'approved', 'action_class', 'plan_sha256',
    'caller_sha256', 'target_paths', 'directory_scaffolding', 'queue_binding',
    'root_approval_evidence_sha256', 'issued_at', 'expires_on_drift',
    'source_write_authorized', 'queue_mutation_authorized',
    'current_rebuild_authorized', 'memory_write_authorized', 'provider_authorized',
}


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def strict_json(data):
    def pairs(items):
        value = {}
        for key, item in items:
            need(key not in value, 'duplicate JSON key')
            value[key] = item
        return value
    return json.loads(data, object_pairs_hook=pairs,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite JSON')))


def lexical(path, root):
    need(path.is_absolute() and path.is_relative_to(root)
         and str(path) == os.path.normpath(str(path)), 'path outside exact boundary')


def guard(path, allowed_missing=()):
    """Reject symlinks and non-directory parents before any path operation."""
    missing = False
    for parent in reversed(path.parents):
        if missing:
            continue
        try:
            value = parent.lstat()
        except FileNotFoundError:
            need(parent in allowed_missing, 'unapproved missing parent')
            missing = True
            continue
        need(stat.S_ISDIR(value.st_mode) and not stat.S_ISLNK(value.st_mode), 'unsafe parent')
    if not missing:
        try:
            need(not stat.S_ISLNK(path.lstat().st_mode), 'symlink leaf')
        except FileNotFoundError:
            pass


def parent_fd(path):
    """Open every actual parent component with O_NOFOLLOW; return pinned FD."""
    fd = os.open('/', os.O_RDONLY | O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in path.parent.parts[1:]:
            child = os.open(part, os.O_RDONLY | O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
        return fd
    except BaseException:
        os.close(fd)
        raise


def read_regular(path):
    guard(path)
    parent = parent_fd(path)
    fd = None
    try:
        fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent)
        before = os.fstat(fd)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, 'nonregular or aliased file')
        chunks = []
        while True:
            block = os.read(fd, 1024 * 1024)
            if not block:
                break
            chunks.append(block)
        after = os.fstat(fd)
        current = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
        need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
             == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns)
             and (after.st_dev, after.st_ino) == (current.st_dev, current.st_ino), 'read race')
        data = b''.join(chunks)
        value = {'sha256': sha(data), 'mode': stat.S_IMODE(after.st_mode),
                 'size': after.st_size, 'dev': after.st_dev,
                 'ino': after.st_ino, 'mtime_ns': after.st_mtime_ns}
        return data, value
    finally:
        if fd is not None:
            os.close(fd)
        os.close(parent)


def current_state(path, allowed_missing=()):
    guard(path, allowed_missing)
    if not path.exists():
        return {'sha256': 'absent', 'mode': None, 'size': None,
                'dev': None, 'ino': None, 'mtime_ns': None}
    return read_regular(path)[1]


def queue_projection(path):
    data, _ = read_regular(path)
    queue = strict_json(data)
    need(isinstance(queue, dict) and queue.get('target_mode') == 'AUDIT'
         and queue.get('current_stage') == 'STATUS' and queue.get('revision') == 0
         and queue.get('cancel_requested') is False and queue.get('state') == 'RUNNING'
         and all(r.get('approval') is None and r.get('lease') is None and r.get('result') is None
                 and r.get('attempts') == 0 for r in queue['tasks'].values()),
         'Queue is not the fresh same-ID AUDIT predecessor-bound observation')
    return data, {'queue_path': str(path), 'queue_id': queue.get('queue_id'),
                  'run_id': queue.get('run_id'), 'revision': queue['revision'],
                  'queue_sha256': sha(data), 'target_mode': queue['target_mode'],
                  'current_stage': queue['current_stage'], 'catalog_sha256': queue['catalog_sha256']}


def preflight(plan):
    rows = plan['rows']
    need(plan['schema'] == 'paishu/live-payload3-exact-byte-mirror-plan-v1'
         and plan['operation'] == 'live-payload3-exact-byte-mirror'
         and plan['action_class'] == 'A2'
         and plan['project_root'] == str(PROJECT)
         and plan['source_root'] == str(SOURCE)
         and plan['live_root'] == str(LIVE), 'plan scope drift')
    need(len(rows) == 3 and len({r['target_path'] for r in rows}) == 3, 'exact3 target shape')
    directories = {Path(item['path']) for item in plan['directory_scaffolding']}
    need(len(directories) == 0, 'exact0 directories required')
    for item in plan['directory_scaffolding']:
        path = Path(item['path'])
        lexical(path, LIVE)
        guard(path)
        need(not path.exists(), 'directory prestate drift')
        parent = path.parent.lstat()
        need(str(path.parent) == item['parent_path']
             and stat.S_IMODE(parent.st_mode) == item['parent_mode']
             and (parent.st_dev, parent.st_ino) == (item['parent_dev'], item['parent_ino']), 'directory parent drift')
    for item in plan['Live_parent_prestate']:
        parent = Path(item['path'])
        lexical(parent, LIVE)
        guard(parent)
        value = parent.lstat()
        need(stat.S_ISDIR(value.st_mode) and (value.st_dev, value.st_ino, stat.S_IMODE(value.st_mode)) == (item['dev'], item['ino'], item['mode']), 'frozen Live parent drift')
    payloads = {}
    for row in rows:
        source, target = Path(row['source_path']), Path(row['target_path'])
        lexical(source, SOURCE)
        lexical(target, LIVE)
        need(target.relative_to(LIVE) == source.relative_to(SOURCE), 'mirror relative path drift')
        data, observed = read_regular(source)
        need(observed['sha256'] == row['source_sha256'] == row['post_sha256']
             and observed['mode'] == row['source_mode'] == row['post_mode'], 'Source payload drift')
        need(current_state(target, directories) == row['live_prestate'], 'Live prestate drift')
        payloads[str(target)] = data
    validate_dependencies(plan)
    for item in plan['accepted_source_receipts']:
        path = Path(item['path'])
        lexical(path, EVIDENCE)
        need(read_regular(path)[1]['sha256'] == item['sha256'], 'accepted Source evidence drift')
    return payloads


def validate_dependencies(plan):
    for item in plan['read_only_engine_dependency_guards']:
        source, live = Path(item['source_path']), Path(item['live_path'])
        lexical(source, SOURCE)
        lexical(live, LIVE)
        for path in (source, live):
            _, value = read_regular(path)
            need(value['sha256'] == item['sha256'] and value['mode'] == item['mode'], 'engine dependency drift')


def check_authorization(args, plan):
    need(args.authorization is not None and args.authorization_sha256 is not None, 'apply requires exact Root authorization')
    lexical(args.authorization, EVIDENCE / 'root-observations')
    raw, state = read_regular(args.authorization)
    need(state['mode'] == 0o600 and sha(raw) == args.authorization_sha256, 'authorization hash/mode drift')
    auth = strict_json(raw)
    need(isinstance(auth, dict) and set(auth) == AUTH_FIELDS, 'authorization fields mismatch')
    need(auth['schema'] == 'paishu/root-live-payload3-exact-mirror-authorization-v1'
         and auth['operation'] == 'live-payload3-exact-byte-mirror'
         and auth['approved'] is True and auth['action_class'] == 'A2'
         and auth['expires_on_drift'] is True, 'Root A2 decision absent')
    need(auth['plan_sha256'] == PLAN_SHA256
         and auth['caller_sha256'] == read_regular(Path(__file__))[1]['sha256'], 'approval plan/caller binding drift')
    need(auth['target_paths'] == sorted(row['target_path'] for row in plan['rows'])
         and auth['directory_scaffolding'] == plan['directory_scaffolding'], 'approval target/directory binding drift')
    need(isinstance(auth['root_approval_evidence_sha256'], str)
         and len(auth['root_approval_evidence_sha256']) == 64
         and all(c in '0123456789abcdef' for c in auth['root_approval_evidence_sha256'])
         and isinstance(auth['issued_at'], str) and auth['issued_at'], 'Root evidence binding invalid')
    for field in ['source_write_authorized', 'queue_mutation_authorized',
                  'current_rebuild_authorized', 'memory_write_authorized', 'provider_authorized']:
        need(auth[field] is False, 'authorization exceeds Live7 scope')
    return auth


def publish(row, data, published):
    target = Path(row['target_path'])
    guard(target)
    fd = parent_fd(target)
    name = '.' + target.name + '.live-payload3-' + str(os.getpid()) + '-' + secrets.token_hex(12)
    temporary = False
    try:
        need(current_state(target) == row['live_prestate'], 'immediate Live prestate drift')
        out = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=fd)
        temporary = True
        with os.fdopen(out, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fchmod(stream.fileno(), row['post_mode'])
            os.fsync(stream.fileno())
        need(current_state(target) == row['live_prestate'], 'Live prestate changed before atomic publish')
        guard(target)
        pinned = os.fstat(fd)
        actual_parent = target.parent.lstat()
        need((pinned.st_dev, pinned.st_ino) == (actual_parent.st_dev, actual_parent.st_ino), 'publication parent moved')
        # Missing files cannot overwrite a new target created by another actor.
        if row['live_prestate']['sha256'] == 'absent':
            os.link(name, target.name, src_dir_fd=fd, dst_dir_fd=fd, follow_symlinks=False)
            published.append(str(target))
            os.unlink(name, dir_fd=fd)
        else:
            os.replace(name, target.name, src_dir_fd=fd, dst_dir_fd=fd)
            published.append(str(target))
        temporary = False
        os.fsync(fd)
    finally:
        if temporary:
            # Only this caller's unpublished random temporary file is removed.
            os.unlink(name, dir_fd=fd)
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--dry-run', action='store_true')
    mode.add_argument('--apply', action='store_true')
    parser.add_argument('--authorization', type=Path)
    parser.add_argument('--authorization-sha256')
    args = parser.parse_args()
    written, created = [], []
    plan_fd = None
    try:
        need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, 'require Python -I -B -S')
        raw_plan, _ = read_regular(PLAN)
        need(sha(raw_plan) == PLAN_SHA256, 'immutable plan hash drift')
        plan = strict_json(raw_plan)
        if args.apply:
            # Reuse the existing immutable plan as a read-only lock object.
            parent = parent_fd(PLAN)
            try:
                plan_fd = os.open(PLAN.name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent)
            finally:
                os.close(parent)
            fcntl.flock(plan_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            need(sha(read_regular(PLAN)[0]) == PLAN_SHA256, 'plan changed before exclusive preflight')
        auth = check_authorization(args, plan) if args.apply else None
        queue_path = Path(plan['queue_stable_anchors']['queue_path'])
        lexical(queue_path, PROJECT / '00_RUNTIME_GOVERNANCE/queues')
        queue_before, projection = queue_projection(queue_path)
        need(all(projection[key] == value for key, value in plan['queue_stable_anchors'].items()), 'stable Queue anchor drift')
        if args.apply:
            need(set(auth['queue_binding']) == set(plan['queue_future_authorization_projection_fields'])
                 and auth['queue_binding'] == projection, 'Root final stable Queue projection drift')
        payloads = preflight(plan)
        if not args.apply:
            print(json.dumps({'schema': 'paishu/live-payload3-dry-run-v1', 'ok': True,
                              'planned_targets': [row['target_path'] for row in plan['rows']],
                              'planned_directories': plan['directory_scaffolding'],
                              'mutation_performed': False, 'approval_required': 'Root exact A2 and separate platform permission'}, sort_keys=True))
            return 0
        for item in plan['directory_scaffolding']:
            path = Path(item['path'])
            guard(path)
            parent = parent_fd(path)
            try:
                os.mkdir(path.name, item['post_mode'], dir_fd=parent)
                created.append(str(path))
                directory = os.open(path.name, os.O_RDONLY | O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
                try:
                    os.fchmod(directory, item['post_mode'])
                    os.fsync(directory)
                finally:
                    os.close(directory)
            finally:
                os.close(parent)
        # Ownership notes and preference rules precede the final inventory snapshot.
        for row in plan['rows']:
            data = payloads[row['target_path']]
            need(read_regular(Path(row['source_path']))[1]['sha256'] == row['source_sha256'], 'Source changed during apply')
            publish(row, data, written)
        for row in plan['rows']:
            for path in [Path(row['source_path']), Path(row['target_path'])]:
                _, value = read_regular(path)
                need(value['sha256'] == row['post_sha256'] and value['mode'] == row['post_mode'], 'final Source/Live byte or mode mismatch')
        for item in plan['directory_scaffolding']:
            path = Path(item['path'])
            guard(path)
            need(stat.S_IMODE(path.lstat().st_mode) == item['post_mode'], 'final directory mode mismatch')
        validate_dependencies(plan)
        queue_after, after_projection = queue_projection(queue_path)
        need(queue_before == queue_after and after_projection == projection, 'Queue changed during caller; independent review required')
        print(json.dumps({'schema': 'paishu/live-payload3-exact-mirror-receipt-v1', 'ok': True,
                          'plan_sha256': PLAN_SHA256, 'authorization_sha256': args.authorization_sha256,
                          'written_targets': written, 'created_directories': created,
                          'post_hashes': {row['target_path']: row['post_sha256'] for row in plan['rows']},
                          'tracked_Source_Live_post_verified': True,
                          'observed_Queue_bytes_unchanged_during_caller': True,
                          'native_adoption_and_fresh_Host_acceptance': 'not_performed'}, sort_keys=True))
        return 0
    except Exception as exc:
        print(json.dumps({'schema': 'paishu/live-payload3-partial-failure-v1', 'ok': False,
                          'error_class': type(exc).__name__, 'error': str(exc),
                          'published_targets': written, 'created_directories': created,
                          'atomic_batch': False, 'rollback_performed': False,
                          'independent_review_required': bool(written or created)}, sort_keys=True), file=sys.stderr)
        return 2
    finally:
        if plan_fd is not None:
            os.close(plan_fd)


if __name__ == '__main__':
    raise SystemExit(main())

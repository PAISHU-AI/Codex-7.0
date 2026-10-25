#!/usr/bin/env python3
"""Unexecuted task-owned Host candidate. Never a Cleaner CLI or permission grant.

Root must review this exact SHA and plan, provide exact A2 and independent
platform approval, and confirm Host higher-priority rules allow this transaction.
Final basename replacement races remain; this is best-effort name-based removal.
No recursive deletion, rename, staging, fallback, or automatic resume exists.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess

ROOT = '/private/tmp/paishu-current-source-attribution-review-20261002'
AUDIT = Path(__file__).resolve().parent
FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
MARKERS = ('.paishu-keep', '.cleaner-keep', '.keep')


def require(value, message):
    if not value:
        raise RuntimeError(message)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False).encode()).hexdigest()


def frozen(info):
    return dict(device=info.st_dev, inode=info.st_ino, full_mode=info.st_mode,
                uid=info.st_uid, gid=info.st_gid, nlink=info.st_nlink,
                bytes=info.st_size, mtime_ns=info.st_mtime_ns,
                ctime_ns=info.st_ctime_ns)


def identity(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_gid)


def closed(path):
    r = subprocess.run(['/usr/sbin/lsof', '-n', '-P', '-Fpfnt', '--', path],
                       capture_output=True, text=True, timeout=8)
    require(r.returncode == 1 and not r.stdout.strip() and not r.stderr.strip(),
            'open or indeterminate lsof state: ' + path)


def read_json(path):
    p = Path(path)
    require(p.is_absolute() and p.resolve() == p and not p.is_symlink(),
            'input path must be absolute, literal and non-symlinked')
    fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        s = os.fstat(fd)
        require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and s.st_size < 1048576,
                'approval/plan must be a small single-link regular file')
        with os.fdopen(fd, 'r', closefd=False) as f:
            result = json.load(f)
        require(frozen(os.fstat(fd)) == frozen(s) == frozen(os.lstat(p)),
                'input drift')
        return result
    finally:
        os.close(fd)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plan', required=True)
    parser.add_argument('--root-a2', required=True)
    parser.add_argument('--platform-permission', required=True)
    parser.add_argument('--receipt', required=True)
    parser.add_argument('--execute-reviewed-candidate', action='store_true')
    args = parser.parse_args()
    require(args.execute_reviewed_candidate, 'explicit Host execution required')
    plan = read_json(args.plan)
    bound = {k: v for k, v in plan.items() if k != 'plan_sha256'}
    require(digest(bound) == plan['plan_sha256'], 'plan digest mismatch')
    require(plan['root']['path'] == ROOT and plan['execution_owner'] == 'Root-reviewed Host/Primary',
            'wrong exact transaction')
    own_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    require(own_sha == plan['executor_sha256'], 'executor drift')
    require(str(Path(__file__).resolve()) == plan['executor_path'], 'executor path drift')
    require([x['name'] for x in plan['ancestor_chain']]
            == ['private', 'tmp', os.path.basename(ROOT)], 'ancestor chain scope drift')
    require(os.path.realpath(ROOT) == ROOT and not os.path.ismount(ROOT), 'root path/mount drift')
    files = plan['files']
    require(len(files) == 6 and len({x['path'] for x in files}) == 6,
            'exact-six required')
    require(all(os.path.dirname(x['path']) == ROOT for x in files), 'scope expansion')
    names = [os.path.basename(x['path']) for x in files]
    require(names == sorted(names) and names == plan['exact_member_names'], 'order drift')
    require(plan['target_order'] == [x['path'] for x in files] + [ROOT], 'target order drift')
    for role, path in [('root-a2', args.root_a2), ('platform-permission', args.platform_permission)]:
        proof = read_json(path)
        require(proof.get('role') == role and proof.get('approved') is True
                and proof.get('plan_sha256') == plan['plan_sha256']
                and proof.get('executor_sha256') == own_sha
                and proof.get('target_order') == plan['target_order']
                and proof.get('authority_evidence_reference'), 'approval binding missing')
        if role == 'root-a2':
            require(proof.get('host_higher_priority_contract_allows') is True
                    and proof.get('scan_receipt_sha256') == plan['scan_receipt']['sha256']
                    and proof.get('best_effort_name_race_accepted') is True
                    and proof.get('replacement_reference_unique_content_cleared') is True,
                    'Root must independently settle contract/use/race evidence')
        else:
            require(proof.get('independent_platform_permission') is True,
                    'platform approval must be independent')
    # Real registered read-only scan is prerequisite; it grants no deletion authority.
    for key in ('scan_report', 'scan_receipt'):
        binding = plan[key]
        require(hashlib.sha256(Path(binding['path']).read_bytes()).hexdigest()
                == binding['sha256'], 'scan evidence drift')
    scan = read_json(plan['scan_report']['path'])
    scan_receipt = read_json(plan['scan_receipt']['path'])
    require(scan.get('schema') == 'paishu-cleaner/scan-report-v2'
            and scan.get('mode') == 'SCAN' and scan.get('scan_tier') == 'S1_FAST'
            and scan.get('mutation_authority') is False
            and scan.get('cleanup_writes_performed') is False
            and len(scan.get('roots', [])) == 1
            and scan['roots'][0]['path'] == ROOT
            and scan.get('scan_errors') == []
            and scan['summary']['budget']['status'] == 'complete'
            and scan['summary']['budget']['entries_seen'] == 6
            and scan['summary']['budget']['pending_roots'] == []
            and scan_receipt.get('exit_code') == 0
            and scan_receipt['NATIVE-STAGE6-SCAN.json']['sha256']
                == plan['scan_report']['sha256'], 'actual exact-root scan required')
    # Relevant source/contract drift invalidates the reviewed execution tuple.
    for source in plan['source_bindings']:
        path = Path(source['path'])
        require(path.is_absolute() and path.resolve() == path and not path.is_symlink(),
                'source binding path drift')
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        try:
            before = os.fstat(fd)
            require(stat.S_ISREG(before.st_mode), 'source binding not regular')
            sha = hashlib.sha256()
            while True:
                chunk = os.read(fd, 1048576)
                if not chunk:
                    break
                sha.update(chunk)
            require(sha.hexdigest() == source['sha256']
                    and frozen(before) == frozen(os.fstat(fd)) == frozen(os.lstat(path)),
                    'reviewed source/contract drift')
        finally:
            os.close(fd)
    receipt_path = Path(args.receipt)
    require(receipt_path.is_absolute() and receipt_path.parent.resolve() == AUDIT
            and receipt_path.parent == AUDIT and not receipt_path.exists()
            and not receipt_path.is_symlink(), 'new receipt must be in exact audit directory')
    # lsof runs before retaining any target/ancestor descriptors; no own-PID bypass.
    for path in plan['target_order']:
        closed(path)
    fds = []
    chain = []
    done = []
    attempted = None
    receipt_fd = os.open(receipt_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    def event(kind, **details):
        data = dict(event=kind, plan_sha256=plan['plan_sha256'], executor_sha256=own_sha,
                    completed=list(done), attempted=attempted, **details)
        payload = (json.dumps(data, ensure_ascii=False, sort_keys=True) + '\n').encode()
        offset = 0
        while offset < len(payload):
            offset += os.write(receipt_fd, payload[offset:])
        os.fsync(receipt_fd)
    try:
        fds.append(os.open('/', FLAGS))
        for expected in plan['ancestor_chain']:
            fd = os.open(expected['name'], FLAGS, dir_fd=fds[-1])
            fds.append(fd)
            actual = os.fstat(fd)
            target = (expected['device'], expected['inode'], expected['full_mode'],
                      expected['uid'], expected['gid'])
            require(identity(actual) == target, 'ancestor identity drift')
            chain.append((fds[-2], expected['name'], fd, target))
        rootfd = fds[-1]
        def rebind():
            for parent, name, fd, target in chain:
                require(identity(os.stat(name, dir_fd=parent, follow_symlinks=False))
                        == identity(os.fstat(fd)) == target, 'ancestor name binding drift')
            for fd in fds:
                for marker in MARKERS:
                    try:
                        os.stat(marker, dir_fd=fd, follow_symlinks=False)
                    except FileNotFoundError:
                        continue
                    raise RuntimeError('hold marker present')
        def verify_file(row):
            name = os.path.basename(row['path'])
            s = os.stat(name, dir_fd=rootfd, follow_symlinks=False)
            require(stat.S_ISREG(s.st_mode) and s.st_nlink == 1
                    and s.st_dev == os.fstat(rootfd).st_dev, 'type/link/device unsafe')
            wanted = {k: row[k] for k in frozen(s)}
            require(frozen(s) == wanted, 'file identity drift')
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC,
                         dir_fd=rootfd)
            try:
                require(frozen(os.fstat(fd)) == wanted, 'opened file drift')
                sha = hashlib.sha256()
                while True:
                    chunk = os.read(fd, 1048576)
                    if not chunk:
                        break
                    sha.update(chunk)
                require(sha.hexdigest() == row['sha256'], 'content drift')
                require(frozen(os.fstat(fd)) == wanted
                        == frozen(os.stat(name, dir_fd=rootfd, follow_symlinks=False)),
                        'post-hash name drift')
            finally:
                os.close(fd)
        rebind()
        require(set(os.listdir(rootfd)) == set(names), 'extra/missing member')
        require(frozen(os.fstat(rootfd)) == {k: plan['root'][k] for k in frozen(os.fstat(rootfd))},
                'initial root metadata drift')
        for row in files:
            verify_file(row)
        event('whole_batch_preflight_passed', target_mutation=False)
        for i, row in enumerate(files):
            rebind()
            require(set(os.listdir(rootfd)) == set(names[i:]), 'remaining membership drift')
            closed(row['path'])
            verify_file(row)
            attempted = row['path']
            event('before_unlink', irreversible=True, race='name-based TOCTOU remains')
            # This syscall is name-based, NOT an atomic expected-inode conditional delete.
            os.unlink(names[i], dir_fd=rootfd)
            done.append(row['path'])
            attempted = None
            event('after_unlink', frozen_device=row['device'], frozen_inode=row['inode'])
        rebind()
        require(not os.listdir(rootfd), 'root not empty')
        attempted = ROOT
        event('before_rmdir', irreversible=True, race='name-based TOCTOU remains')
        os.rmdir(os.path.basename(ROOT), dir_fd=fds[-2])
        done.append(ROOT)
        attempted = None
        event('complete', remaining=[], actual_released_allocated_bytes=sum(x['allocated_bytes'] for x in files),
              allocation_method='sum frozen file allocations, not filesystem free-space delta')
    except BaseException as exc:
        event('blocked_or_partial', error=repr(exc), remaining=[x for x in plan['target_order'] if x not in done],
              uncertain_attempt_requires_manual_reconciliation=attempted is not None,
              resume='No automated resume. Never infer success from missing names without committed receipt.')
        raise
    finally:
        for fd in reversed(fds):
            os.close(fd)
        os.close(receipt_fd)


if __name__ == '__main__':
    main()

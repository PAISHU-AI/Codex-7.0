import argparse
import hashlib
import json
import os
import stat
from pathlib import Path

D = Path(__file__).resolve().parent
P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
PLAN = D / 'PLAN.json'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def check(st, row, whole=True):
    keys = ['dev', 'ino', 'uid', 'gid', 'mode']
    actual = {'dev': st.st_dev, 'ino': st.st_ino, 'uid': st.st_uid,
              'gid': st.st_gid, 'mode': st.st_mode & 0o777,
              'size': st.st_size, 'mtime_ns': st.st_mtime_ns, 'nlink': st.st_nlink}
    if whole:
        keys += ['size', 'mtime_ns', 'nlink']
    assert all(actual[k] == row[k] for k in keys), row['path']
    assert stat.S_ISREG(st.st_mode) if row['kind'] == 'file' else stat.S_ISDIR(st.st_mode)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--authorization', required=True)
    ap.add_argument('--authorization-sha256', required=True)
    ap.add_argument('--apply', action='store_true')
    args = ap.parse_args()
    au = Path(args.authorization)
    assert au.resolve().parent == P / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
    assert not au.is_symlink() and stat.S_ISREG(au.lstat().st_mode)
    assert au.stat().st_mode & 0o777 == 0o600 and sha(au) == args.authorization_sha256
    authority = json.loads(au.read_text())
    plan = json.loads(PLAN.read_text())
    rows = plan['targets_in_commit_order']
    assert authority['operation'] == 'dispose-exact-created-diagnostic-temp-v1'
    assert authority['action_class'] == 'A2' and authority['root_decision'] == 'approved'
    assert authority['plan_sha256'] == sha(PLAN)
    assert authority['caller_sha256'] == sha(Path(__file__))
    assert authority['target_paths'] == [r['path'] for r in rows]
    root = Path(plan['root'])
    assert str(root) == '/private/tmp/paishu-current-schema-6b582e-20261004-7fd2a19c'
    assert len(rows) == 5 and [r['kind'] for r in rows] == ['file', 'file', 'dir', 'dir', 'dir']
    name = 'ACTUAL-DISPOSITION-RECEIPT.json' if args.apply else 'DRY-RUN-RECEIPT.json'
    receipt = D / name
    assert not receipt.exists()
    descriptors = {}
    bindings = {}
    completed = []
    failure = None
    try:
        fd = os.open('/', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        descriptors['/'] = fd
        bindings['/'] = os.fstat(fd)
        current = Path('/')
        for part in root.parts[1:]:
            child = current / part
            fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                         dir_fd=descriptors[str(current)])
            descriptors[str(child)] = fd
            bindings[str(child)] = os.fstat(fd)
            current = child
        for row in rows:
            if row['kind'] == 'dir' and row['path'] not in descriptors:
                path = Path(row['path'])
                fd = os.open(path.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                             dir_fd=descriptors[str(path.parent)])
                descriptors[str(path)] = fd
                bindings[str(path)] = os.fstat(fd)
        def anchors():
            for path, st in bindings.items():
                now = os.lstat(path)
                assert stat.S_ISDIR(now.st_mode) and (now.st_dev, now.st_ino) == (st.st_dev, st.st_ino)
        def target(row, whole=True):
            path = Path(row['path'])
            parentfd = descriptors[str(path.parent)]
            check(os.stat(path.name, dir_fd=parentfd, follow_symlinks=False), row, whole)
            if row['kind'] == 'file':
                fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parentfd)
                try:
                    check(os.fstat(fd), row)
                    assert row['size'] == 0 and row['nlink'] == 1 and os.read(fd, 1) == b''
                    assert row['sha256'] == hashlib.sha256(b'').hexdigest()
                finally:
                    os.close(fd)
        anchors()
        for row in rows:
            target(row)
            if row['kind'] == 'dir':
                assert sorted(os.listdir(descriptors[row['path']])) == row['children']
        for row in plan['retained_audit_logs']:
            assert sha(P / row['path']) == row['sha256']
        if args.apply:
            for row in rows:
                anchors()
                path = Path(row['path'])
                target(row, whole=row['kind'] == 'file')
                parentfd = descriptors[str(path.parent)]
                if row['kind'] == 'file':
                    os.unlink(path.name, dir_fd=parentfd)
                else:
                    assert os.listdir(descriptors[str(path)]) == []
                    os.rmdir(path.name, dir_fd=parentfd)
                completed.append({'path': row['path'], 'kind': row['kind'], 'dev': row['dev'], 'ino': row['ino']})
                # Removed directories no longer participate in name-to-inode guards.
                if row['kind'] == 'dir':
                    bindings.pop(str(path))
        for row in plan['retained_audit_logs']:
            assert sha(P / row['path']) == row['sha256']
    except Exception as exc:
        failure = {'type': type(exc).__name__, 'detail': str(exc)[:512]}
    finally:
        for fd in descriptors.values():
            os.close(fd)
        result = {'plan_sha256': sha(PLAN), 'authorization_sha256': sha(au),
                  'apply': args.apply, 'preflight_pass': failure is None,
                  'deleted_exact_prefix': completed, 'failure': failure,
                  'root_absent_after': not root.exists(),
                  'rollback_or_recursive_delete': False,
                  'scope': 'Only created diagnostic temporary5; audit evidence preserved; no other temp/runtime/Memory targets.'}
        receipt.write_text(json.dumps(result, indent=2) + '\n')
        print(json.dumps({'exit_code': 0 if failure is None else 1,
                          'receipt': str(receipt), 'sha256': sha(receipt), 'deleted': len(completed)}))
    if failure:
        raise SystemExit(1)

if __name__ == '__main__':
    main()

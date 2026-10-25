"""Bounded Root-authorized Source10 CAS; no Queue/Live/Current/Memory writes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile

PROJECT = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
BASE = PROJECT / '00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/primary-v3'
PLAN = BASE / 'SOURCE10-EXACT-CAS-PLAN.json'
EXPECTED_PLAN = 'b28d0cc2f3a0aa269075dfe4f5e46c4bfaf31d39dc910b56a7064b82d9e28f1a'
EXPECTED_BINARY = 'b502cb4c5b46b8d4192ec6bcb600ce8922f1afc396fcf646e8765c6eba74a0bf'
SITE = Path('/opt/homebrew/Cellar/python@3.14/3.14.6/Frameworks/Python.framework/Versions/3.14/lib/python3.14/sitecustomize.py')
EXPECTED_SITE = 'cbf9d8d0f07943b63ed5e5983e2b33d91fadc54251e66df7eb7c31f1b816b5d6'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check(condition, message):
    if not condition:
        raise ValueError(message)

def local_path(path):
    check(path.is_absolute() and path.is_relative_to(PROJECT), 'target outside project')
    for parent in [path, *path.parents]:
        if parent == PROJECT.parent:
            break
        check(not parent.is_symlink(), 'symlink boundary')

def startup():
    import sys
    check(digest(Path(sys.executable).resolve()) == EXPECTED_BINARY, 'binary drift')
    check(digest(SITE) == EXPECTED_SITE, 'system startup drift')
    for folder in [Path('/opt/homebrew/lib/python3.14/site-packages'), Path('/Library/Python/3.14/site-packages'), Path('/opt/homebrew/Cellar/python@3.14/3.14.6/Frameworks/Python.framework/Versions/3.14/lib/python3.14/site-packages')]:
        check(not list(folder.glob('*.pth')), 'system pth drift')
    return {'binary_sha256': EXPECTED_BINARY, 'site_sha256': EXPECTED_SITE, 'pth_files': []}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--authorization', required=True, type=Path)
    parser.add_argument('--authorization-sha256', required=True)
    args = parser.parse_args()
    check(digest(PLAN) == EXPECTED_PLAN, 'plan drift')
    local_path(args.authorization)
    check(args.authorization.is_file(), 'authorization absent')
    check(stat.S_IMODE(args.authorization.stat().st_mode) == 0o600, 'authorization mode')
    check(digest(args.authorization) == args.authorization_sha256, 'authorization drift')
    auth = json.loads(args.authorization.read_text())
    plan = json.loads(PLAN.read_text())
    rows = plan['rows']
    check(len(rows) == 10 and len({r['target_path'] for r in rows}) == 10, 'exact10 shape')
    targets = sorted(r['target_path'] for r in rows)
    check(auth.get('schema') == 'paishu/root-source10-exact-cas-authorization-v1', 'authorization schema')
    check(auth.get('operation') == 'source10-exact-cas' and auth.get('approved') is True, 'operation approval')
    check(auth.get('plan_sha256') == EXPECTED_PLAN, 'approval plan binding')
    check(auth.get('caller_sha256') == digest(Path(__file__)), 'approval caller binding')
    check(auth.get('target_paths') == targets, 'approval target binding')
    check(auth.get('queue_binding') == plan['queue_binding'], 'approval lineage binding')
    check(auth.get('directory_scaffolding') == plan['directory_scaffolding'], 'directory approval binding')
    queue_path = Path(plan['queue_binding']['path'])
    check(digest(queue_path) == plan['queue_binding']['pre_sha256'], 'queue prestate drift')
    before_startup = startup()
    parent = plan['preserved_parent']
    check(digest(Path(parent['path'])) == parent['sha256'], 'parent SKILL drift')
    for binding in ['root_post_payload_manifest', 'independent_cco_receipt']:
        check(digest(Path(plan[binding]['path'])) == plan[binding]['sha256'], 'review evidence drift')
    sku = Path(plan['source_structured_root'])
    local_path(sku)
    check(all(not f.is_symlink() for f in sku.rglob('*')), 'structured symlink')
    inventory = {str(f.relative_to(sku)): digest(f) for f in sku.rglob('*') if f.is_file()}
    check(inventory == plan['source_structured_pre_inventory'], 'structured pre inventory drift')
    for row in rows:
        target, payload = Path(row['target_path']), Path(row['payload_path'])
        local_path(target)
        local_path(payload)
        check(payload.is_file() and digest(payload) == row['post_sha256'], 'payload drift')
        if row['pre_sha256'] == 'absent':
            check(not target.exists(), 'absent target appeared')
        else:
            check(target.is_file() and digest(target) == row['pre_sha256'], 'target prehash drift')
    for directory in plan['directory_scaffolding']:
        path = Path(directory['path'])
        local_path(path)
        check(not path.exists() and path.parent.is_dir(), 'directory prestate drift')
    written = []
    try:
        for directory in plan['directory_scaffolding']:
            Path(directory['path']).mkdir(mode=directory['mode'])
        for row in rows:
            target = Path(row['target_path'])
            check((not target.exists()) if row['pre_sha256'] == 'absent' else digest(target) == row['pre_sha256'], 'prehash changed during apply')
            tmp = None
            try:
                with tempfile.NamedTemporaryFile(prefix='.' + target.name + '.cas-', dir=target.parent, delete=False) as handle:
                    tmp = Path(handle.name)
                    handle.write(Path(row['payload_path']).read_bytes())
                    handle.flush()
                    os.fsync(handle.fileno())
                os.chmod(tmp, row['post_mode'])
                check(digest(tmp) == row['post_sha256'], 'temporary posthash mismatch')
                os.replace(tmp, target)
                written.append(str(target))
                check(digest(target) == row['post_sha256'], 'posthash mismatch')
            finally:
                if tmp is not None and tmp.exists():
                    tmp.unlink()
        check(digest(queue_path) == plan['queue_binding']['pre_sha256'], 'queue changed during apply')
        check(digest(Path(parent['path'])) == parent['sha256'], 'parent changed during apply')
        after_startup = startup()
        check(before_startup == after_startup, 'startup changed during apply')
        expected = {str(Path(r['target_path']).relative_to(sku)): r['post_sha256'] for r in rows if Path(r['target_path']).is_relative_to(sku)}
        actual = {str(f.relative_to(sku)): digest(f) for f in sku.rglob('*') if f.is_file()}
        check(actual == expected, 'structured exact7 post inventory mismatch')
        print(json.dumps({'schema': 'paishu/source10-exact-cas-receipt-v1', 'ok': True, 'plan_sha256': EXPECTED_PLAN, 'authorization_sha256': args.authorization_sha256, 'written_targets': written, 'post_hashes': {r['target_path']: digest(Path(r['target_path'])) for r in rows}, 'queue_unchanged': True, 'startup': after_startup, 'Live_Current_Memory_mutation': False, 'post_source_validation_pending': True}, sort_keys=True))
    except Exception as error:
        print(json.dumps({'ok': False, 'error_class': type(error).__name__, 'completed_targets': written, 'partial_transaction_requires_independent_review': True}, sort_keys=True))
        raise

if __name__ == '__main__':
    main()

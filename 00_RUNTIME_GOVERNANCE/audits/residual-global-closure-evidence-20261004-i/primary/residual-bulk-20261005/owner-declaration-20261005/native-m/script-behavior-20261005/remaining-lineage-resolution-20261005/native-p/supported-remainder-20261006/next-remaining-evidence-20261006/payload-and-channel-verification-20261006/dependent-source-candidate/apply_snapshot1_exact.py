"""Apply one Root-approved canonical-writer snapshot payload, after full preflight."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile

BASE = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-m/script-behavior-20261005/remaining-lineage-resolution-20261005/native-p/supported-remainder-20261006/next-remaining-evidence-20261006/payload-and-channel-verification-20261006/dependent-source-candidate')
PLAN = BASE / 'SNAPSHOT1-EXACT-CAS-PLAN.json'
PLAN_SHA = 'd8ae0881613503d7c77e5887cf8415c266811ca5742ebdc0b0b1a23b6ec16d57'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def require(test, reason):
    if not test:
        raise ValueError(reason)

def inventory(root, excluded):
    result = {}
    for f in root.rglob('*'):
        require(not f.is_symlink(), 'source symlink')
        if f.is_file() and not any(x in f.parts for x in ['__pycache__', '.git', 'node_modules', '.system']) and f != excluded:
            result[str(f.relative_to(root))] = sha(f)
    return result

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--authorization', type=Path, required=True)
    parser.add_argument('--authorization-sha256', required=True)
    args = parser.parse_args()
    require(sha(PLAN) == PLAN_SHA, 'plan drift')
    plan = json.loads(PLAN.read_text())
    require(args.authorization.is_absolute() and not args.authorization.is_symlink(), 'authorization identity')
    require(stat.S_IMODE(args.authorization.stat().st_mode) == 0o600, 'authorization mode')
    require(sha(args.authorization) == args.authorization_sha256, 'authorization hash')
    auth = json.loads(args.authorization.read_text())
    require(auth.get('schema') == 'paishu/root-source-snapshot1-cas-authorization-v1' and auth.get('approved') is True, 'authorization schema')
    require(auth.get('plan_sha256') == PLAN_SHA and auth.get('caller_sha256') == sha(Path(__file__)), 'approval code binding')
    require(auth.get('target_paths') == [plan['target_path']], 'approval target binding')
    target, payload = Path(plan['target_path']), Path(plan['payload_path'])
    for path in [target, payload, PLAN, Path(plan['writer_path']), Path(plan['source_inventory_path'])]:
        require(path.is_absolute() and path.is_file() and not path.is_symlink() and path.resolve() == path, 'file identity')
        require(not any(p.is_symlink() for p in path.parents), 'parent identity')
    require(sha(target) == plan['pre_sha256'] and sha(payload) == plan['post_sha256'], 'payload or target drift')
    require(sha(Path(plan['writer_path'])) == plan['writer_sha256'], 'writer drift')
    inventory_file = Path(plan['source_inventory_path'])
    require(sha(inventory_file) == plan['source_inventory_sha256'], 'inventory evidence drift')
    expected = json.loads(inventory_file.read_text())
    root = Path(plan['source_skills_root'])
    require(inventory(root, target) == expected, 'actual Source inventory drift')
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(prefix='.' + target.name + '.cas-', dir=target.parent, delete=False) as handle:
            tmp = Path(handle.name)
            handle.write(payload.read_bytes())
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, plan['post_mode'])
        require(sha(target) == plan['pre_sha256'], 'target changed during apply')
        require(sha(tmp) == plan['post_sha256'], 'temporary payload mismatch')
        os.replace(tmp, target)
        require(sha(target) == plan['post_sha256'], 'posthash mismatch')
        require(inventory(root, target) == expected, 'Source inventory changed during apply')
        print(json.dumps({'schema': 'paishu/source-snapshot1-exact-cas-receipt-v1', 'ok': True, 'plan_sha256': PLAN_SHA, 'authorization_sha256': args.authorization_sha256, 'target_path': str(target), 'post_sha256': sha(target), 'Source_other_bytes_unchanged': True, 'Queue_Live_Current_Memory_mutation': False}, sort_keys=True))
    finally:
        if tmp is not None and tmp.exists():
            tmp.unlink()

if __name__ == '__main__':
    main()

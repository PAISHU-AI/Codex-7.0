"""Exactly two reviewed metadata replacements, preserving all other assets."""
import argparse
import hashlib
import importlib.util
import json
import stat
import sys
from pathlib import Path

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
D = Path(__file__).resolve().parent
L = D.parent
R = P / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
ap = argparse.ArgumentParser()
ap.add_argument('--authorization', type=Path, required=True)
ap.add_argument('--authorization-sha256', required=True)
ap.add_argument('--apply', action='store_true')
a = ap.parse_args()
assert a.authorization.parent == R and not a.authorization.is_symlink()
assert stat.S_IMODE(a.authorization.stat().st_mode) == 0o600 and sha(a.authorization) == a.authorization_sha256
auth = json.loads(a.authorization.read_text())
plan_path = D / 'PLAN.json'
assert sha(plan_path) == 'b6a6f2f215bed19e88b2aa57db0c1b7959fa691df2a0c01b66861689665b0c1c'
plan = json.loads(plan_path.read_text())
assert auth['approved'] is True and auth['plan_sha256'] == sha(plan_path) and auth['targets'] == plan['targets']
helper = P / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/source-aggregate-candidate/apply_source4_exact_guarded_v2.py'
assert sha(helper) == '487bc52623a9ca4e84a6e70a01b9ebb270a9dd81919c110ab20b732841a6b65e'
spec = importlib.util.spec_from_file_location('review2_pinned_fd_cas', helper)
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
sp = json.loads((L / 'UNIFIED-SOURCE9-EXACT-CANDIDATE-PLAN.json').read_text())
np = json.loads((L / 'native-o/N200-TO-O0-EXACT-BOUNDARY-PLAN.json').read_text())
nr = json.loads((L / 'native-o/O-NATIVE-SEQUENTIAL-ACTUAL-RECEIPT.json').read_text())
Q, O = Path(np['old_queue_path']), Path(np['new_queue_path'])
targets = {row['target_path'] for row in plan['targets']}

def watches():
    assert sha(Q) == nr['old_queue_sha256'] and sha(O) == nr['new_queue_sha256']
    for row in sp['targets']:
        p = Path(row['target_path'])
        h.guard(p)
        s = h.state(p)
        assert s['sha256'] == row['post_sha256'] and s['mode'] == 0o644
    for row in sp['Source_component_and_metadata_guards']:
        if row['path'] not in targets:
            s = h.state(Path(row['path']))
            assert s['sha256'] == row['sha256'] and s['mode'] == int(row['mode'], 8)
    for p, digest in np['current6_protected'].items():
        assert sha(Path(p)) == digest

watches()
payloads = []
for row in plan['targets']:
    p, cp = Path(row['target_path']), Path(row['candidate_path'])
    assert p.parent == P / '00_RUNTIME_GOVERNANCE/manifests' and cp.parent == D
    h.guard(p)
    h.guard(cp)
    state = h.state(p)
    assert state['sha256'] == row['pre_sha256'] and state['mode'] == int(row['expected_mode'], 8)
    data = cp.read_bytes()
    assert h.digest(data) == row['post_sha256']
    payloads.append((row, p, data))
if not a.apply:
    print(json.dumps({'preflight': 'PASS', 'targets': 2, 'writes': 0}))
    raise SystemExit(0)
receipt = D / 'ACTUAL-CAS-RECEIPT.json'
assert not receipt.exists()
published, failure = [], None
try:
    for row, p, data in payloads:
        h.publish(row, p, data, published)
    watches()
    posts = [dict(path=str(p), **h.state(p)) for _, p, _ in payloads]
except BaseException as error:
    failure = {'type': type(error).__name__, 'detail': str(error)[:1024]}
    posts = [dict(path=str(p), state=h.state(p)) for _, p, _ in payloads]
out = {'ok': failure is None, 'plan_sha256': sha(plan_path), 'Root_authorization_sha256': a.authorization_sha256,
       'published_exact_prefix': published, 'targets': posts, 'failure': failure, 'rollback': False,
       'Live_Current_Queue_HostMemory_DB_writes': False}
receipt.write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out))
if failure:
    raise SystemExit(1)

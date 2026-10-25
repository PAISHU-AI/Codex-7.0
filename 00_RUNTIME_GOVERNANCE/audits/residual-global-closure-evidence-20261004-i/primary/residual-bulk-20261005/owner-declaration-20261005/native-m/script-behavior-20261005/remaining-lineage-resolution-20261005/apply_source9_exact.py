"""Nine create-only notices with the previously accepted FD/CAS primitive."""
import argparse
import hashlib
import importlib.util
import json
import stat
import sys
from pathlib import Path

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
D = Path(__file__).resolve().parent
R = P / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
ap = argparse.ArgumentParser()
ap.add_argument('--native-acceptance', type=Path, required=True)
ap.add_argument('--native-acceptance-sha256', required=True)
ap.add_argument('--apply', action='store_true')
a = ap.parse_args()
auth_path = R / 'ROOT-LINEAGE-SOURCE9-EXACT-AUTHORIZATION.json'
assert sha(auth_path) == '723d8246ab06b8fe90d4fc657c5805c7d00829cb078492970c9c879ed6379851'
assert stat.S_IMODE(auth_path.stat().st_mode) == 0o600
auth = json.loads(auth_path.read_text())
assert auth['approved'] is True
assert a.native_acceptance.parent == R and not a.native_acceptance.is_symlink()
assert sha(a.native_acceptance) == a.native_acceptance_sha256
assert stat.S_IMODE(a.native_acceptance.stat().st_mode) == 0o600
plan_path = D / 'UNIFIED-SOURCE9-EXACT-CANDIDATE-PLAN.json'
assert sha(plan_path) == auth['plan_sha256']
plan = json.loads(plan_path.read_text())
assert plan['targets'] == auth['source_targets'] and len(plan['targets']) == 9
native_plan = json.loads((D / 'native-o/N200-TO-O0-EXACT-BOUNDARY-PLAN.json').read_text())
native_receipt = json.loads((D / 'native-o/O-NATIVE-SEQUENTIAL-ACTUAL-RECEIPT.json').read_text())
Q, O = Path(native_plan['old_queue_path']), Path(native_plan['new_queue_path'])
assert native_receipt['ok'] is True
assert sha(Q) == native_receipt['old_queue_sha256'] and sha(O) == native_receipt['new_queue_sha256']
q = json.loads(O.read_text())
assert q['revision'] == 0 and q['queue_id'] == native_plan['same_queue_id']
assert not any(r.get('lease') or r.get('approval') or r.get('result') or r.get('attempts', 0) for r in q['tasks'].values())
helper_path = P / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/source-aggregate-candidate/apply_source4_exact_guarded_v2.py'
assert sha(helper_path) == '487bc52623a9ca4e84a6e70a01b9ebb270a9dd81919c110ab20b732841a6b65e'
spec = importlib.util.spec_from_file_location('source9_pinned_fd_cas', helper_path)
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)

def watches():
    assert sha(Q) == native_receipt['old_queue_sha256'] and sha(O) == native_receipt['new_queue_sha256']
    for row in plan['Source_component_and_metadata_guards']:
        p = Path(row['path'])
        h.guard(p)
        before = h.state(p)
        assert before['sha256'] == row['sha256'] and before['mode'] == int(row['mode'], 8)
    for p, digest in native_plan['current6_protected'].items():
        assert sha(Path(p)) == digest
    for row in plan['Live_targets_readonly_prestate']:
        p = Path(row['path'])
        h.guard(p)
        assert h.state(p) is None
        st = p.parent.lstat()
        assert (st.st_dev, st.st_ino, stat.S_IMODE(st.st_mode)) == (row['parent_dev'], row['parent_ino'], int(row['parent_mode'], 8))

watches()
payloads = []
for row in plan['targets']:
    t, cp = Path(row['target_path']), Path(row['candidate_path'])
    assert t.is_relative_to(P / 'portable-runtime/.codex/skills') and cp.is_relative_to(D)
    h.guard(t)
    h.guard(cp)
    assert h.state(t) is None
    st = t.parent.lstat()
    expected = row['parent_prestate']
    assert (st.st_dev, st.st_ino, stat.S_IMODE(st.st_mode)) == (expected['dev'], expected['ino'], int(expected['mode'], 8))
    data = cp.read_bytes()
    assert h.digest(data) == row['post_sha256']
    payloads.append((dict(row, expected_mode='0644'), t, data))
if not a.apply:
    print(json.dumps({'preflight': 'PASS', 'targets': 9, 'writes': 0}))
    raise SystemExit(0)
receipt = D / 'SOURCE9-ACTUAL-CAS-RECEIPT.json'
assert not receipt.exists()
published, failure = [], None
try:
    for row, target, data in payloads:
        h.publish(row, target, data, published)
    watches()
    posts = [dict(path=str(target), **h.state(target)) for _, target, _ in payloads]
    assert all(x['sha256'] == row['post_sha256'] and x['mode'] == 0o644 for (row, _, _), x in zip(payloads, posts))
except BaseException as error:
    failure = {'type': type(error).__name__, 'detail': str(error)[:1024]}
    posts = [dict(path=str(target), state=h.state(target)) for _, target, _ in payloads]
out = {'ok': failure is None, 'plan_sha256': sha(plan_path), 'Root_authorization_sha256': sha(auth_path),
       'Root_native_acceptance_sha256': a.native_acceptance_sha256, 'published_exact_prefix': published,
       'targets': posts, 'failure': failure, 'rollback': False, 'new_parent_dirs': [],
       'SourceReview_Snapshot_Live_Current_Queue_HostMemory_DB_writes': False,
       'old_profile_current_window_stale_after_apply': True}
receipt.write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out))
if failure:
    raise SystemExit(1)

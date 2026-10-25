"""One native N200->N201 termination and same-ID O0; no Source writes."""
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
ap = argparse.ArgumentParser()
ap.add_argument('--authorization', type=Path, required=True)
ap.add_argument('--authorization-sha256', required=True)
ap.add_argument('--historical-control', type=Path, required=True)
ap.add_argument('--historical-control-sha256', required=True)
ap.add_argument('--apply', action='store_true')
args = ap.parse_args()
plan_path = D / 'N200-TO-O0-EXACT-BOUNDARY-PLAN.json'
assert sha(plan_path) == '125ab26189336bfa801d29b2eaee0c79ef90d58bf17689d1b283232e725c922a'
plan = json.loads(plan_path.read_text())
source_plan = Path(plan['source_plan_path'])
assert sha(source_plan) == plan['source_plan_sha256']
sp = json.loads(source_plan.read_text())
source_auth = R / 'ROOT-LINEAGE-SOURCE9-EXACT-AUTHORIZATION.json'
assert sha(source_auth) == '723d8246ab06b8fe90d4fc657c5805c7d00829cb078492970c9c879ed6379851'
sa = json.loads(source_auth.read_text())
assert sa['approved'] is True and sa['plan_sha256'] == plan['source_plan_sha256']
assert sa['source_targets'] == sp['targets']
for path, digest in [(args.authorization, args.authorization_sha256),
                     (args.historical_control, args.historical_control_sha256)]:
    assert path.parent == R and not path.is_symlink()
    assert stat.S_IMODE(path.stat().st_mode) == 0o600 and sha(path) == digest
E = P / 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
assert sha(E) == '46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
sys.path[:0] = [str(E.parent), str(P / 'scripts')]
spec = importlib.util.spec_from_file_location('o_exact_native_sdk', E)
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)
m.V8_ROOT_PROFILE_CONTEXT = plan['v8_root_profile_context']
m.TERMINAL_V8_HISTORICAL_CONTROL_CONTEXT = {
    'receipt_path': str(args.historical_control),
    'receipt_sha256': args.historical_control_sha256,
}
Q, O, A = map(Path, [plan['old_queue_path'], plan['new_queue_path'], plan['new_audit_directory']])
assert sha(Q) == plan['old_queue_pre_sha256']
assert not O.exists() and not A.exists() and m.AUDIT_DIR.fullmatch(A.name)
q = m.read_json(Q)
m.validate_queue_termination_source(q, Q)
assert q['revision'] == 200 and q['state'] == 'PARTIAL' and len(q['tasks']) == 102
assert not any(r.get('lease') for r in q['tasks'].values())
for key, field in [('tasks', 'old_task_records_sha256'), ('events', 'old_events_sha256'), ('stage_history', 'old_stages_sha256')]:
    assert hashlib.sha256(m.canonical_json(q[key])).hexdigest() == plan[field]
m.validate_supersede_authorization(m.read_private_json(args.authorization), q, Q)

def watches():
    for row in sp['Source_component_and_metadata_guards']:
        p = Path(row['path'])
        assert not p.is_symlink() and sha(p) == row['sha256']
        assert stat.S_IMODE(p.stat().st_mode) == int(row['mode'], 8)
    for row in sp['targets']:
        p = Path(row['target_path'])
        assert not p.exists() and not p.is_symlink()
        assert sha(Path(row['candidate_path'])) == row['post_sha256']
    for path, digest in plan['current6_protected'].items():
        assert sha(Path(path)) == digest

watches()
if not args.apply:
    print(json.dumps({'preflight': 'PASS', 'revision': 200, 'no_writes': True, 'old_queue_sha256': sha(Q)}))
    raise SystemExit(0)
receipt = D / 'O-NATIVE-SEQUENTIAL-ACTUAL-RECEIPT.json'
assert not receipt.exists()
out = {'phase': 'before_supersede', 'native_authorization_sha256': args.authorization_sha256,
       'historical_control_sha256': args.historical_control_sha256}
try:
    stopped = m.supersede(Q, args.authorization, 200, plan['old_queue_pre_sha256'])
    out['phase'] = 'old_cancelled'
    assert stopped['revision'] == 201 and stopped['tasks'] == q['tasks']
    assert stopped['events'][:len(q['events'])] == q['events']
    assert stopped['stage_history'][:len(q['stage_history'])] == q['stage_history']
    fresh = m.successor_from_terminated(Q, Path(q['catalog_path']), P, O, plan['new_run_id'], A)
    out['phase'] = 'new_created'
    assert fresh['queue_id'] == q['queue_id'] and fresh['revision'] == 0 and fresh['target_mode'] == 'AUDIT'
    assert not any(r.get('lease') or r.get('approval') or r.get('result') or r.get('attempts', 0) for r in fresh['tasks'].values())
    assert m.load_queue(O)['revision'] == 0
    watches()
    out.update(ok=True, old_revision=201, old_queue_sha256=sha(Q), new_revision=0,
               new_queue_sha256=sha(O), same_queue_id=fresh['queue_id'],
               all102records_preserved=True, event204prefix_preserved=True,
               Source_Live_Current_HostMemory_writes=False)
except BaseException as error:
    out.update(ok=False, error_type=type(error).__name__, error=str(error), old_actual_sha256=sha(Q),
               new_exists=O.exists(), new_sha256=sha(O) if O.exists() else None, rollback=False)
    receipt.write_text(json.dumps(out, indent=2) + '\n')
    raise
receipt.write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out))

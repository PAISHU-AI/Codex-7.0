"""Root acceptance of actual fixed postbuild attempts; no Queue mutation."""
import hashlib
import importlib.util
import json
import os
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O = Path(__file__).parent
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
context_path = O / 'ROOT-RESUME-20261006-RELEASE-PRODUCTION-ROOT-CONTEXT.json'
context_sha = 'aee1c608a41fe8c255fcbb0f3085ef1728093451e394e419e0ca6aecb85fd87c'
assert sha(context_path) == context_sha
c = json.loads(context_path.read_bytes())
sdk = P / 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
sys.path[:0] = [str(P / 'scripts'), str(sdk.parent)]
spec = importlib.util.spec_from_file_location('root_actual_postbuild_acceptance_sdk', sdk)
r = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r
spec.loader.exec_module(r)
from postbuild_resume_cli import configure_from_file
bridge = configure_from_file(r, str(context_path), context_sha)
qp = Path(c['queue_path'])
q = r.read_json(qp)
bridge.validate(q)
f = q['postbuild_resume']
assert len(f['native_frame']['epoch_history']) == 2
assert f['native_frame']['epoch_history'][1]['attempts'][-1]['task_id'] == 'VERIFY-RELEASE'
assert f['native_frame']['epoch_history'][1]['attempts'][-1]['status'] == 'FAILED'
assert f['native_frame']['epoch_history'][0]['attempts'][-1]['status'] == 'FAILED'
assert f['native_frame']['epoch_history'][0]['attempts'][-1]['task_id'] == 'VERIFY-RESTORE'
assert f['native_frame']['active_attempt'] is None
assert len(f['attempts']) == 6 and all(row['status'] == 'SUCCEEDED' for row in f['attempts'])
assert q['tasks']['VERIFY-RUNTIME-PARITY']['status'] == 'FAILED'
assert r.sha256_bytes(r.canonical_json(bridge.base(q))) == c['original_queue_canonical_sha256']
aggregate = bridge.aggregate(q)
assert len(aggregate['effective_required7']) == 7
assert all(value == 'SUCCEEDED' for value in aggregate['effective_required7'].values())
assert aggregate['raw_memory_parity'] is False and aggregate['global_accepted'] is False
evidence_dir = Path(c['evidence_directory'])
commands = []
for attempt in f['attempts']:
    task = attempt['task_id']
    receipts = list(evidence_dir.glob(task + '-*.COMMAND.json'))
    assert len(receipts) == 1, task
    file = receipts[0]
    assert not file.is_symlink() and stat.S_IMODE(file.stat().st_mode) == 0o600
    data = json.loads(file.read_bytes())
    assert data['exit_code'] == 0
    for key in ('stdout', 'stderr'):
        path = Path(data[key + '_path'])
        assert path.parent == evidence_dir and sha(path) == data[key + '_sha256']
        assert stat.S_IMODE(path.stat().st_mode) == 0o600
    ce = attempt['command_evidence']
    if ce is not None:
        assert ce['exit_code'] == 0 and ce['argv'] == data['argv']
        assert ce['stdout_sha256'] == data['stdout_sha256'] and ce['stderr_sha256'] == data['stderr_sha256']
    else:
        assert task == 'VERIFY-FINAL-STATUS' and data['argv'] == []
    commands.append({'task_id': task, 'actual_exit_code': 0,
                     'command_receipt_path': str(file), 'command_receipt_sha256': sha(file),
                     'stdout_sha256': data['stdout_sha256'], 'stderr_sha256': data['stderr_sha256'],
                     'new_attempt': attempt['attempt'], 'post_command_guard': attempt['post_command_guard']})
for path, digest in c['current_post_hashes'].items():
    assert sha(Path(path)) == digest
proof = {'schema': 'root/actual-postbuild-required7-independent-acceptance-v1',
         'accepted_internal_current': True, 'verified_at': datetime.now(timezone.utc).isoformat(),
         'root_context_sha256': context_sha, 'queue_id': q['queue_id'],
         'queue_path': str(qp), 'queue_revision': q['revision'], 'queue_sha256': sha(qp),
         'native_state': q['state'], 'native_stage': q['current_stage'], 'native_counts': q['counts'],
         'effective_required7': aggregate['effective_required7'], 'actual_fixed_attempts': commands,
         'all7_accepted_internal': True, 'historical_parity_failed_preserved': True,
         'whole_original_R180_preserved': True, 'active_attempts': 0,
         'effective_next_stage': aggregate['view_next_stage'], 'effective_ready': aggregate['view_ready'],
         'current_post_hashes': c['current_post_hashes'],
         'raw_difference_count': f['settlement']['after']['raw_difference_count'],
         'raw_memory_parity': False, 'actor_attribution': f['actor_attribution'],
         'global_accepted': False, 'public_distribution_accepted': False,
         'HostMemory_DB_writes': 0, 'Source_Live_Current_Queue_writes_by_Root': 0,
         'acceptance_scope': 'repaired internal Current, actual rebind and fixed VERIFY consumer chain only'}
target = O / 'ROOT-RESUME-20261006-RELEASE-ACTUAL-REQUIRED7-INDEPENDENT-ACCEPTANCE.json'
fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
with os.fdopen(fd, 'w', encoding='utf-8') as out:
    json.dump(proof, out, ensure_ascii=False, indent=2)
    out.write('\n')
print(json.dumps({'path': str(target), 'sha256': sha(target),
                  'queue_revision': q['revision'], 'effective_required7': 7,
                  'raw_difference_count': proof['raw_difference_count'],
                  'global_accepted': False}))

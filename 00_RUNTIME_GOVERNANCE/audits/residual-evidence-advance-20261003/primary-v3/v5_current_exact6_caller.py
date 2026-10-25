"""Bound native approval, then separately platform-authorized exact-six build."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

p = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
d = p / '00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/primary-v3/restore-v5-execution'
qp = p / '00_RUNTIME_GOVERNANCE/queues/queue-20261003-residual-restore-successor-v5.json'
entry = p / 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
ap = d / 'V5-CURRENT6-EXACT-A2-NATIVE-APPROVAL-CANDIDATE-172.json'
task = 'VERIFY-BUILD-CURRENT-PACKAGE'
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def save(name, value):
    path = d / name
    if path.exists():
        raise RuntimeError('evidence output already exists: ' + name)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')
    return path
args = argparse.ArgumentParser()
args.add_argument('--mode', required=True, choices=['approve', 'build'])
args.add_argument('--root-authorization', required=True, type=Path)
args.add_argument('--root-sha256', required=True)
a = args.parse_args()
assert sha(a.root_authorization) == a.root_sha256
assert sha(entry) == 'c04bf043ffcac867e68fb5b4ec88e489fca709211c96ccf804c4f16c8018d09c'
assert sha(ap) == 'a53a9c58a9ffb95ddfaf84337cd75457cd2621f3fceb03a07a01600cec518afa'
sys.path[:0] = [str(entry.parent), str(p / 'scripts')]
spec = importlib.util.spec_from_file_location('v5_exact_current_canonical', entry)
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)
m.V8_ROOT_PROFILE_CONTEXT = {
    'project_root': str(p), 'queue_id': 'queue-b4338a1fc282c8e06cd840f1',
    'envelope_relative_path': '00_RUNTIME_GOVERNANCE/audits/residual-evidence-advance-20261003/root-observations/ROOT-FINAL-V8-CURRENT-SOURCE-PROFILE-ENVELOPE.json',
    'envelope_sha256': '373363309191368fe4a8272d94375fd811b73bb10c394beff57ae23c320c129d',
}
q = m.load_queue(qp)
approval = json.loads(ap.read_text())
if a.mode == 'approve':
    assert q['revision'] == 172 and sha(qp) == '6764d0cff4e871f514efb1eeb7dac49dc5bc390f6a34b4479b644f0945d1a6e5'
    m.validate_approval(approval, q, task, queue_path=qp)
    q = m.approve_task(qp, task, ap, 172)
    receipt = {'queue_revision': q['revision'], 'queue_sha256': sha(qp), 'root_authorization_sha256': a.root_sha256, 'physical_execution': False}
    save('V5-CURRENT6-NATIVE-APPROVAL-ACTUAL-RECEIPT.json', receipt)
    print(json.dumps(receipt), flush=True)
    sys.exit(0)
assert q['revision'] == 173 and q['tasks'][task]['status'] == 'READY'
assert q['tasks'][task]['approval'] == approval
q = m.claim_task(qp, task, 'residual-primary-v3', 3600, 173)
assert q['revision'] == 174
with tempfile.TemporaryDirectory(prefix='paishu-current-approved-map-v5-', dir='/private/tmp') as temporary:
    map_path = Path(temporary) / 'expected-prestate.json'
    invocation = m.current_build_invocation(qp, map_path)
    assert invocation['expected_prestate'] == approval['current_pre_hashes']
    with map_path.open('x') as stream:
        json.dump(invocation['expected_prestate'], stream, indent=2)
    map_path.chmod(0o600)
    save('V5-CURRENT6-CANONICAL-ACTUAL-INVOCATION.json', invocation)
    started = time.monotonic()
    completed = subprocess.run(invocation['argv'], cwd=p, env=dict(os.environ), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=1800, check=False)
    for suffix, data in [('stdout', completed.stdout), ('stderr', completed.stderr)]:
        target = d / ('V5-CURRENT6-ACTUAL-BUILD.' + suffix)
        with target.open('xb') as stream:
            stream.write(data)
    command = {'argv': invocation['argv'], 'exit_code': completed.returncode, 'elapsed_seconds': time.monotonic()-started, 'stdout_sha256': hashlib.sha256(completed.stdout).hexdigest(), 'stderr_sha256': hashlib.sha256(completed.stderr).hexdigest(), 'root_authorization_sha256': a.root_sha256}
    cp = save('V5-CURRENT6-ACTUAL-BUILD-COMMAND-RECEIPT.json', command)
    result = {'schema_version': m.RESULT_SCHEMA, 'task_id': task, 'outcome': 'SUCCEEDED' if completed.returncode == 0 else 'FAILED', 'redacted_summary': 'Actual existing Source builder exact-six execution; successful replacement settles the genuine deferred Current phase. Raw Memory remains unreconciled.', 'evidence_refs': [str(cp), str(a.root_authorization)], 'sensitive_data_included': False, 'raw_session_content_included': False, 'runtime_mutation': completed.returncode == 0}
    if completed.returncode == 0:
        post = {target: sha(Path(target)) for target in approval['target_realpaths']}
        result['current_build_settlement_receipt'] = {'schema_version': m.CURRENT_BUILD_SETTLEMENT_RECEIPT_SCHEMA, 'task_id': task, 'target_realpaths': approval['target_realpaths'], 'current_pre_hashes': approval['current_pre_hashes'], 'current_post_hashes': post, 'mutation_authority': False}
    rp = save('V5-CURRENT6-ACTUAL-BUILD-RESULT.json', result)
    q = m.complete_task(qp, task, rp, 174)
    receipt = {'queue_revision': q['revision'], 'queue_sha256': sha(qp), 'status': q['tasks'][task]['status'], 'result_sha256': sha(rp), 'command': command, 'current_post_hashes': result.get('current_build_settlement_receipt', {}).get('current_post_hashes'), 'Source_Live_HostMemory_writes': 0}
    save('V5-CURRENT6-NATIVE-ACTUAL-COMPLETION-RECEIPT.json', receipt)
    print(json.dumps(receipt), flush=True)
    if completed.returncode != 0:
        sys.exit(1)

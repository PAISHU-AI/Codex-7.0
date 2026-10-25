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
d = p / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/next6-source-apply/native-i/finding-repair-j/native-j'
qp = p / '00_RUNTIME_GOVERNANCE/queues/queue-20261004-global-closure-finding-repair-successor-j.json'
entry = p / 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
ap = d / 'J-CURRENT6-EXACT-A2-NATIVE-APPROVAL-CANDIDATE-173.json'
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
assert sha(entry) == '46e9f6ac920f5ddeddc3b5c933503fa6ea89c168c335d7721d5d5ebafd48a507'
assert sha(ap) == 'b2ad777ec71cdb2b9190115899e2961fe392e2aee66dcc57380b4579496f2bc1'
sys.path[:0] = [str(entry.parent), str(p / 'scripts')]
spec = importlib.util.spec_from_file_location('j_exact_current_canonical', entry)
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)
assert os.environ['PAISHU_CURRENT_PROFILE_ENVELOPE']=='00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations/ROOT-I-SOURCE3-LIVE188-CURRENT-PROFILE-ENVELOPE.json'
assert os.environ['PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256']=='bf3a873cd1d19087b9a699f13d05b1b4f80d0785f50c14e66c9cd04045d0d103'
q = m.load_queue(qp)
approval = json.loads(ap.read_text())
if a.mode == 'approve':
    assert q['revision'] == 173 and sha(qp) == 'a1b9268c9bbf0edcea3a2328c3b6962019a90e46c9e5f1eb87ec813d36dbc96a'
    m.validate_approval(approval, q, task, queue_path=qp)
    q = m.approve_task(qp, task, ap, 173)
    receipt = {'queue_revision': q['revision'], 'queue_sha256': sha(qp), 'root_authorization_sha256': a.root_sha256, 'physical_execution': False}
    save('J-CURRENT6-NATIVE-APPROVAL-ACTUAL-RECEIPT.json', receipt)
    print(json.dumps(receipt), flush=True)
    sys.exit(0)
assert q['revision'] == 174 and q['tasks'][task]['status'] == 'READY'
assert q['tasks'][task]['approval'] == approval
q = m.claim_task(qp, task, 'residual-primary-v3', 3600, 174)
assert q['revision'] == 175
with tempfile.TemporaryDirectory(prefix='paishu-current-approved-map-j-', dir='/private/tmp') as temporary:
    map_path = Path(temporary) / 'expected-prestate.json'
    invocation = m.current_build_invocation(qp, map_path)
    assert invocation['expected_prestate'] == approval['current_pre_hashes']
    with map_path.open('x') as stream:
        json.dump(invocation['expected_prestate'], stream, indent=2)
    map_path.chmod(0o600)
    save('J-CURRENT6-CANONICAL-ACTUAL-INVOCATION.json', invocation)
    started = time.monotonic()
    completed = subprocess.run(invocation['argv'], cwd=p, env=dict(os.environ), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=1800, check=False)
    for suffix, data in [('stdout', completed.stdout), ('stderr', completed.stderr)]:
        target = d / ('J-CURRENT6-ACTUAL-BUILD.' + suffix)
        with target.open('xb') as stream:
            stream.write(data)
    command = {'argv': invocation['argv'], 'exit_code': completed.returncode, 'elapsed_seconds': time.monotonic()-started, 'stdout_sha256': hashlib.sha256(completed.stdout).hexdigest(), 'stderr_sha256': hashlib.sha256(completed.stderr).hexdigest(), 'root_authorization_sha256': a.root_sha256}
    cp = save('J-CURRENT6-ACTUAL-BUILD-COMMAND-RECEIPT.json', command)
    result = {'schema_version': m.RESULT_SCHEMA, 'task_id': task, 'outcome': 'SUCCEEDED' if completed.returncode == 0 else 'FAILED', 'redacted_summary': 'Actual existing Source builder exact-six execution; successful replacement settles the genuine deferred Current phase. Raw Memory remains unreconciled.', 'evidence_refs': [str(cp), str(a.root_authorization)], 'sensitive_data_included': False, 'raw_session_content_included': False, 'runtime_mutation': completed.returncode == 0}
    if completed.returncode == 0:
        post = {target: sha(Path(target)) for target in approval['target_realpaths']}
        result['current_build_settlement_receipt'] = {'schema_version': m.CURRENT_BUILD_SETTLEMENT_RECEIPT_SCHEMA, 'task_id': task, 'target_realpaths': approval['target_realpaths'], 'current_pre_hashes': approval['current_pre_hashes'], 'current_post_hashes': post, 'mutation_authority': False}
    rp = save('J-CURRENT6-ACTUAL-BUILD-RESULT.json', result)
    q = m.complete_task(qp, task, rp, 175)
    receipt = {'queue_revision': q['revision'], 'queue_sha256': sha(qp), 'status': q['tasks'][task]['status'], 'result_sha256': sha(rp), 'command': command, 'current_post_hashes': result.get('current_build_settlement_receipt', {}).get('current_post_hashes'), 'Source_Live_HostMemory_writes': 0}
    save('J-CURRENT6-NATIVE-ACTUAL-COMPLETION-RECEIPT.json', receipt)
    print(json.dumps(receipt), flush=True)
    if completed.returncode != 0:
        sys.exit(1)

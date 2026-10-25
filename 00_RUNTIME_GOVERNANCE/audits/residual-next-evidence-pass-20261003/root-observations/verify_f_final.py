"""Root read-only verification of the bounded F delivery, then one audit receipt."""
import os, sys, json, hashlib, importlib.util, datetime
from pathlib import Path

p = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
b = p / '00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003'
d = b / 'primary/lifecycle-f'
r = b / 'root-observations'
def sha(f):
    h = hashlib.sha256()
    with f.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()
packet_path = d / 'F-FINAL-BOUNDED-NATIVE-DELIVERY-PACKET.json'
assert sha(packet_path) == '2c22e4c2d4a2541b9119af8a5a01ead408fb71600296af687ee7600400baa88b'
packet = json.loads(packet_path.read_text())
envelope = r / 'ROOT-F-V8-CURRENT-SOURCE-PROFILE-ENVELOPE.json'
assert sha(envelope) == packet['Root_F_envelope_sha256']
os.environ.update({
    'PAISHU_CURRENT_PROFILE_PROJECT': str(p),
    'PAISHU_CURRENT_PROFILE_QUEUE_ID': 'queue-b4338a1fc282c8e06cd840f1',
    'PAISHU_CURRENT_PROFILE_ENVELOPE': str(envelope.relative_to(p)),
    'PAISHU_CURRENT_PROFILE_ENVELOPE_SHA256': sha(envelope),
})
entry = p / 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
assert sha(entry) == packet['Source_engine_sha256']
sys.path[:0] = [str(entry.parent), str(p / 'scripts')]
spec = importlib.util.spec_from_file_location('root_final_f_readonly', entry)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
qp = Path(packet['final_queue']['path'])
q = module.load_queue(qp)
assert q['revision'] == 199 and q['state'] == 'PARTIAL' and q['current_stage'] == 'CLOSEOUT'
assert sha(qp) == packet['final_queue']['sha256']
assert q['counts'] == packet['final_queue']['counts']
assert not any(t['lease'] for t in q['tasks'].values())
for state in ['FAILED', 'BLOCKED', 'READY', 'PENDING', 'RUNNING', 'WAITING_APPROVAL']:
    assert q['counts'][state] == 0
logs = {}
for f in d.glob('*'):
    if f.is_file() and f.suffix in ('.stdout', '.stderr'):
        logs.setdefault(sha(f), []).append(str(f.relative_to(p)))
verified = {}
for name, rec in packet['actual_required7'].items():
    task = q['tasks'][name]
    assert task['status'] == rec['status'] == 'SUCCEEDED'
    receipt = Path(rec['evidence_receipt_path'])
    assert sha(receipt) == rec['evidence_receipt_sha256']
    command = rec['actual_command']
    if name == 'VERIFY-REGISTRY-DISCOVERY':
        assert command['exit_code'] is None and command['command_not_run'] is True
    else:
        assert command['exit_code'] == 0
        for field in ('stdout_sha256', 'stderr_sha256'):
            assert command[field] in logs, (name, field)
        if task['command_evidence']:
            assert task['command_evidence']['exit_code'] == 0
            assert task['command_evidence']['stdout_sha256'] == command['stdout_sha256']
    verified[name] = {'status': 'SUCCEEDED', 'receipt_sha256': sha(receipt),
                      'command_exit': command['exit_code'],
                      'named_registry_scope_only': name == 'VERIFY-REGISTRY-DISCOVERY'}
for phase_name, phase in packet['G15_native_phases'].items():
    t = q['tasks'][phase['task_id']]
    assert t['status'] == 'SUCCEEDED'
    assert phase['actual_native_settlement']['finding_closed'] is True
    key = ('delegated_current_build_prerequisite' if phase_name == 'A4'
           else 'delegated_fixed_task_prerequisite')
    assert t['result'][key] == phase['actual_native_settlement']
release = (d / 'VERIFY-RELEASE-command17.stdout').read_text()
assert 'PASS: PAISHU Codex V7.0.0 Current-profile release checks passed' in release
release_json = json.loads(next(line for line in release.splitlines() if line.startswith('{')))
assert release_json['raw_audit_ok'] is False
parity = json.loads((d / 'VERIFY-RUNTIME-PARITY-command1.stdout').read_text())
assert parity['current_profile_ok'] is True and parity['source_ok'] is True
assert parity['raw_audit_ok'] is False
surface = p / '输出/资产包工作区/Current'
assert len(list(surface.iterdir())) == 6
zip_path = surface / 'PAISHU-Codex-Current.zip'
assert sha(zip_path) == packet['Current_zip_sha256']
proofs = {
    'ROOT-F-CURRENT6-FULL-CRC-AND-26-MEMBERS-ACCEPTANCE.json': packet['Root_Current_physical_acceptance_sha256'],
    'ROOT-F-HISTORICAL-AFTER-ACTUAL-CURRENT-CHANGE.json': 'a633d55aeff57add17b3b6a70589827752c2703a093b841ffa2ebb99a2edfb7b',
    'ROOT-F-LIVE26-INDEPENDENT-PHYSICAL-ACCEPTANCE.json': '5ff4511489d8d7ed72de7450ac6124fb7effd8a843f56c3b4c8328e5637da3e2',
    'ROOT-F-NATIVE-AGENT-CONTRACT-INDEPENDENT-ACCEPTANCE.json': 'effe3d96cf465bb8fa3f87caf1133ed303a4935753e2b63ec6e16a6056073b04',
}
for name, expected in proofs.items():
    assert sha(r / name) == expected
out = {
    'schema': 'paishu/root-F-final-bounded-acceptance-v1',
    'verified_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'primary_packet_sha256': sha(packet_path),
    'native_final_queue': packet['final_queue'],
    'required7': verified, 'G15_native_settled': True,
    'Current_zip_sha256': sha(zip_path), 'permanent_surface_files': 6,
    'prior_physical_proofs_revalidated': proofs,
    'bounded_internal_scope_accepted': True,
    'global_state': 'PARTIAL', 'global_accepted': False,
    'global_percent': 70, 'percent_is_estimate': True,
    'rights': packet['actual_rights_categories'],
    'Memory': packet['Memory'], 'Agent_acceptance': packet['Agent_acceptance'],
    'formal_F_STATUS': packet['formal_F_STATUS'],
    'read_only_final_verification': True,
    'verifier_repair': 'First read-only assertion used a nonexistent settlement key; repaired to actual native A3/A4 keys. No queue or asset mutation occurred.',
    'Source_Live_Current_Host_memory_writes_by_this_verifier': 0,
    'residuals': packet['residuals'],
}
dest = r / 'ROOT-FINAL-F-NATIVE-BOUNDED-ACCEPTANCE-199.json'
with dest.open('x') as stream:
    json.dump(out, stream, ensure_ascii=False, indent=2); stream.write('\n')
print(json.dumps({'accepted': True, 'global_accepted': False,
                  'revision': q['revision'], 'receipt': str(dest), 'sha256': sha(dest)}, ensure_ascii=False))

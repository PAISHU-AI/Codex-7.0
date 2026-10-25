"""Root acceptance and private context for one specific failed-caller repair."""
import copy
import hashlib
import importlib.util
import json
import os
import stat
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O = Path(__file__).parent
D = O.parent / 'primary/closure-capability-repair-20261006/primary-caller-dependency-repair'
fs = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
vs = lambda v: hashlib.sha256(json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()).hexdigest()

def new(p, v):
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(v, f, ensure_ascii=False, indent=2)
        f.write('\n')

oldp = O / 'ROOT-RESUME-20261006-PRODUCTION-ROOT-CONTEXT.json'
assert fs(oldp) == '094a71d46fb0ecc30ad29e45155e68d3bd4f0cf155a808465310119422528680'
c = json.loads(oldp.read_bytes())
qp = Path(c['queue_path'])
assert fs(qp) == '6ff05ed30bce335f1872004b2d58158d359e66e63130b4a2464e2dc56a611117'
q = json.loads(qp.read_bytes())
prep = json.loads((D / 'RENEW-EXACT-BINDINGS-PREPARATION.json').read_bytes())
old = q['postbuild_resume']
assert q['revision'] == 185 and old['native_frame']['active_attempt'] is None
assert vs(old) == prep['previous_epoch_sha256']
history = copy.deepcopy(old['native_frame']['epoch_history'])
archived = copy.deepcopy(old)
archived['native_frame'].pop('epoch_history')
history.append(archived)
assert vs(history) == prep['epoch_history_sha256']
repairp = O / 'ROOT-RESUME-20261006-CALLER-DEPENDENCY-REPAIR-A1.json'
assert fs(repairp) == 'c47d2ca50a67b345b397e651b39806dc787fb001b378f7cd0118dd8f0b4337d1'
physicalp = O / 'ROOT-RESUME-20261006-CALLER-CURRENT-PHYSICAL-ACCEPTANCE.json'
assert fs(physicalp) == '6f04c9d41828df87a3d135eb94a3b1f3382c181b8295a42a0bc09344e4f0a948'
physical = json.loads(physicalp.read_bytes())
commandp = D / 'CURRENT6-DIRECT-ACTUAL-COMMAND-RECEIPT.json'
command = json.loads(commandp.read_bytes())
assert fs(commandp) == '6269b7dd68d3505c0755cefa0bbed51a98c318079fd1b43660f3797a8ca9307b'
assert command['exit_code'] == 0 and command['failure'] is None
assert command['authorization_sha256'] == '5834dbb0d32eedfdc3bbf84a1e225744c5419eb6f7e31f7dd053be3b57f42adb'
for path, digest in physical['current_post_hashes'].items():
    assert fs(Path(path)) == digest
consumerp = D / 'new-current-consumer-probe/ACTUAL.json'
consumer = json.loads(consumerp.read_bytes())
plan = json.loads((D / 'NEW-CURRENT-CONSUMER30-EXACT-PLAN.json').read_bytes())
assert consumer['ok'] and consumer['failure'] is None and consumer['fixture_absent']
assert consumer['archive_sha256'] == physical['zip_sha256'] == plan['archive_sha256']
assert len(consumer['members']) == 30 and len(consumer['cases']) == 3
assert [x['member'] for x in consumer['members']] == [x['member_name'] for x in plan['rows']]
assert [x['actual_exit'] for x in consumer['cases']] == [0, 0, 2]
assert not Path(plan['fixture_path']).exists() and not Path(plan['fixture_path']).is_symlink()
for case in consumer['cases']:
    for side in ('stdout', 'stderr'):
        p = Path(case[side + '_path'])
        assert p.parent == consumerp.parent and not p.is_symlink()
        assert fs(p) == case[side + '_sha256'] and stat.S_IMODE(p.stat().st_mode) == 0o600
negative = json.loads(Path(consumer['cases'][2]['stdout_path']).read_bytes())
assert negative['rejected'] and 'material' in negative['error_code']
consumerproofp = O / 'ROOT-RESUME-20261006-CALLER-CONSUMER30-INDEPENDENT-ACCEPTANCE.json'
new(consumerproofp, {'schema': 'root/new-current-consumer30-acceptance-v1', 'accepted': True,
    'actual_receipt_path': str(consumerp), 'actual_receipt_sha256': fs(consumerp),
    'archive_sha256': physical['zip_sha256'], 'named_members': 30,
    'actual_exits': [0, 0, 2], 'fixture_absent': True, 'full_crc_repeated': False,
    'Source_Live_Current_Queue_HostMemory_DB_writes': 0})
old_source = copy.deepcopy(c['source_code_hashes'])
for relative in c['source_code_hashes']:
    c['source_code_hashes'][relative] = fs(P / relative)
assert {k for k in old_source if old_source[k] != c['source_code_hashes'][k]} == {
    'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py',
    'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/postbuild_resume_bridge.py'}
assert c['source_code_hashes']['portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'] == 'f3ecc0e1ff4017618a5448eca96d66fd921e4dfc2729d64cd83e5db2201701ce'
assert c['source_code_hashes']['portable-runtime/.codex/agents/paishu-ceo-agent/scripts/postbuild_resume_bridge.py'] == 'bf75046a211022a38982efc3a575c64c189d0a797c779ce674344dc5aaacf198'
for relative, row in c['live_code_hashes'].items():
    row['sha256'] = c['source_code_hashes'][row['source_relative']]
    assert fs(Path(c['live_projection_root']) / relative) == row['sha256']
c['engine_sha256'] = c['source_code_hashes']['portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py']
c['current_post_hashes'] = physical['current_post_hashes']
c['new_current_pre_hashes'] = json.loads((D / 'CURRENT6-DIRECT-PREPARATION.json').read_bytes())['expected_prestate']
normalizedp = O / 'ROOT-RESUME-20261006-CALLER-NEW-BUILD-NORMALIZED-EVIDENCE.json'
normalized = json.loads((O / 'ROOT-RESUME-20261006-REPAIRED-NEW-BUILD-NORMALIZED-EVIDENCE.json').read_bytes())
normalized['source_epoch_hashes'] = copy.deepcopy(c['source_code_hashes'])
normalized['current_post_hashes'] = copy.deepcopy(c['current_post_hashes'])
normalized['actual_build_command_sha256'] = fs(commandp)
result = normalized['actual_build_result']
result['redacted_summary'] = 'Actual caller-dependency repaired internal Current accepted; historical native Build preserved.'
result['evidence_refs'] = [str(commandp), str(physicalp), str(consumerproofp), str(O / 'ROOT-RESUME-20261006-CALLER-CURRENT6-DIRECT-EXACT-A2.json')]
settlement = result['current_build_settlement_receipt']
settlement['current_pre_hashes'] = copy.deepcopy(c['new_current_pre_hashes'])
settlement['current_post_hashes'] = copy.deepcopy(c['current_post_hashes'])
settlement['target_realpaths'] = list(c['current_post_hashes'])
new(normalizedp, normalized)
c['new_current_acceptance_relative_path'] = str(normalizedp.relative_to(P))
c['new_current_acceptance_sha256'] = fs(normalizedp)
c['new_build_evidence'] = {'result': copy.deepcopy(result)}
c.update({k: prep[k] for k in ('renewal_revision', 'renewal_queue_sha256', 'previous_epoch_sha256', 'epoch_history_sha256', 'caller_environment_bindings')})
c['caller_dependency_repair'] = {'approval_relative_path': str(repairp.relative_to(P)),
    'approval_sha256': fs(repairp), 'previous_context_relative_path': str(oldp.relative_to(P)),
    'previous_context_sha256': fs(oldp)}
c['evidence_directory'] = str(D / 'production-renewed-postbuild-evidence')
assert Path(c['evidence_directory']).is_dir() and not Path(c['evidence_directory']).is_symlink()
beforep, afterp = D / 'POSTBUILD-FRESH-BEFORE.json', D / 'POSTBUILD-FRESH-AFTER.json'
before, after = json.loads(beforep.read_bytes()), json.loads(afterp.read_bytes())
assert before == after and before['raw_memory_parity'] is False
c['new_pair_evidence_refs'] = [str(beforep.relative_to(P)), str(afterp.relative_to(P))]
sdk = P / 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
sys.path[:0] = [str(P / 'scripts'), str(sdk.parent)]
spec = importlib.util.spec_from_file_location('root_caller_renew_sdk', sdk)
r = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r
spec.loader.exec_module(r)
observed = r.current_profile_memory_snapshot(q)
assert observed == after
new(O / 'ROOT-RESUME-20261006-CALLER-FRESH-METADATA-OBSERVATION.json', observed)
authp = O / 'ROOT-RESUME-20261006-CALLER-PRODUCTION-FIXED-VERIFY-A1.json'
c['authorization_relative_path'] = str(authp.relative_to(P))
c.pop('authorization_sha256')
now = datetime.now(timezone.utc).replace(microsecond=0)
authorization = {'schema_version': 'paishu/root-postbuild-verify-resume-v1', 'decision': 'approved',
    'scope': 'postbuild-fixed-verify-only', 'context_sha256': vs(c),
    'host_memory_write_authorized': False, 'source_current_write_authorized': False,
    'public_distribution_authorized': False, 'issued_at': (now - timedelta(seconds=1)).isoformat(),
    'expires_at': (now + timedelta(hours=3)).isoformat()}
new(authp, authorization)
c['authorization_sha256'] = fs(authp)
contextp = O / 'ROOT-RESUME-20261006-CALLER-PRODUCTION-ROOT-CONTEXT.json'
new(contextp, c)
from postbuild_resume_cli import configure_from_file
bridge = configure_from_file(r, contextp, fs(contextp))
assert bridge.caller_dependency_repair(old, fs(qp))
assert r.sha256_bytes(r.canonical_json(bridge.base(q))) == c['original_queue_canonical_sha256']
assert fs(qp) == prep['renewal_queue_sha256']
new(O / 'ROOT-RESUME-20261006-CALLER-RENEW-PREFLIGHT-ACCEPTANCE.json',
    {'schema': 'root/caller-renew-preflight-v1', 'accepted': True, 'context_sha256': fs(contextp),
     'authorization_sha256': fs(authp), 'queue_pre_sha256': fs(qp),
     'raw_difference_count': after['raw_difference_count'], 'raw_memory_parity': False,
     'previous_failed_epoch_preserved': True, 'Queue_HostMemory_DB_writes': 0})
print(json.dumps({'context_path': str(contextp), 'context_sha256': fs(contextp),
    'authorization_sha256': fs(authp), 'normalized_build_sha256': fs(normalizedp),
    'consumer_acceptance_sha256': fs(consumerproofp), 'raw_difference_count': after['raw_difference_count']}))

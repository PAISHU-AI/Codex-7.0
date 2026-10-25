"""Root production acceptance and specific failed-Release repaired epoch."""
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
C = O.parent / 'primary/closure-capability-repair-20261006/primary-caller-dependency-repair/release-source-applicability-repair'
fs = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
vs = lambda v: hashlib.sha256(json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode()).hexdigest()

def new(p, v):
    fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        json.dump(v, f, ensure_ascii=False, indent=2)
        f.write('\n')

oldp = O / 'ROOT-RESUME-20261006-CALLER-PRODUCTION-ROOT-CONTEXT.json'
assert fs(oldp) == 'c2137eb8a0c0a2dc3595515adf2f6827eda93f0965166b045d5e08d730336dfb'
c = json.loads(oldp.read_bytes())
oldc = copy.deepcopy(c)
qp = Path(c['queue_path'])
assert fs(qp) == '1c103a5f7bc8fa105c31fe2f3f1fd9414350a9e76668dd6975f40dd1cdf4560e'
q = json.loads(qp.read_bytes())
old = q['postbuild_resume']
assert q['revision'] == 196 and old['native_frame']['active_attempt'] is None
assert vs(oldc) == old['context_sha256']
assert len(old['attempts']) == 5 and all(x['status'] == 'SUCCEEDED' for x in old['attempts'][:4])
failed = old['attempts'][-1]
assert failed['task_id'] == 'VERIFY-RELEASE' and failed['status'] == 'FAILED'
assert failed['command_evidence']['exit_code'] == 1 and failed['post_command_guard'] == 'matched'
history = copy.deepcopy(old['native_frame']['epoch_history'])
archived = copy.deepcopy(old)
archived['native_frame'].pop('epoch_history')
history.append(archived)
assert len(history) == 2 and history[0]['attempts'][-1]['task_id'] == 'VERIFY-RESTORE'
physicalp = O / 'ROOT-RESUME-20261006-RELEASE-CURRENT-PHYSICAL-ACCEPTANCE.json'
assert fs(physicalp) == '9d81a401c4084324394c2ee732861005a9429475d154118c47e75fb18684103b'
physical = json.loads(physicalp.read_bytes())
commandp = C / 'CURRENT6-DIRECT-ACTUAL-COMMAND-RECEIPT.json'
assert fs(commandp) == '2a3d18ae311b75072372acb14ccff6d9dc5837834d0793cf75d6da2455fa6f30'
command = json.loads(commandp.read_bytes())
assert command['exit_code'] == 0 and command['failure'] is None
assert command['authorization_sha256'] == '0ef94badea8a6323b6a40b45b82c553ae5242eccca0041aacfb3f370c19b6195'
for path, digest in physical['current_post_hashes'].items():
    assert fs(Path(path)) == digest
consumerp = C / 'new-current-consumer-probe/ACTUAL.json'
consumer = json.loads(consumerp.read_bytes())
plan = json.loads((C / 'NEW-CURRENT-CONSUMER30-EXACT-PLAN.json').read_bytes())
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
consumerproofp = O / 'ROOT-RESUME-20261006-RELEASE-CONSUMER30-INDEPENDENT-ACCEPTANCE.json'
new(consumerproofp, {'schema': 'root/new-current-consumer30-acceptance-v1', 'accepted': True,
    'actual_receipt_path': str(consumerp), 'actual_receipt_sha256': fs(consumerp),
    'archive_sha256': physical['zip_sha256'], 'named_members': 30,
    'actual_exits': [0, 0, 2], 'fixture_absent': True, 'full_crc_repeated': False,
    'Source_Live_Current_Queue_HostMemory_DB_writes': 0})
for relative in c['source_code_hashes']:
    c['source_code_hashes'][relative] = fs(P / relative)
assert {k for k in oldc['source_code_hashes'] if oldc['source_code_hashes'][k] != c['source_code_hashes'][k]} == {
    'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py',
    'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/postbuild_resume_bridge.py',
    'scripts/final_release_check.sh'}
assert c['source_code_hashes']['portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'] == '6f663ec36a89673d0c58090942334e665ee39dc8a8947e8ff10def906d491271'
assert c['source_code_hashes']['portable-runtime/.codex/agents/paishu-ceo-agent/scripts/postbuild_resume_bridge.py'] == '2b7d835152b957aaee1eca6375560bc88884272a0297ed86e988b0795ba2b9ab'
for relative, row in c['live_code_hashes'].items():
    row['sha256'] = c['source_code_hashes'][row['source_relative']]
    assert fs(Path(c['live_projection_root']) / relative) == row['sha256']
c['engine_sha256'] = c['source_code_hashes']['portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py']
c['current_post_hashes'] = physical['current_post_hashes']
c['new_current_pre_hashes'] = json.loads((C / 'CURRENT6-DIRECT-PREPARATION.json').read_bytes())['expected_prestate']
normalizedp = O / 'ROOT-RESUME-20261006-RELEASE-NEW-BUILD-NORMALIZED-EVIDENCE.json'
normalized = json.loads((O / 'ROOT-RESUME-20261006-CALLER-NEW-BUILD-NORMALIZED-EVIDENCE.json').read_bytes())
normalized['source_epoch_hashes'] = copy.deepcopy(c['source_code_hashes'])
normalized['current_post_hashes'] = copy.deepcopy(c['current_post_hashes'])
normalized['actual_build_command_sha256'] = fs(commandp)
result = normalized['actual_build_result']
result['redacted_summary'] = 'Actual release source-applicability repaired internal Current accepted; historical native Build preserved.'
result['evidence_refs'] = [str(commandp), str(physicalp), str(consumerproofp), str(O / 'ROOT-RESUME-20261006-RELEASE-CURRENT6-DIRECT-EXACT-A2.json')]
settlement = result['current_build_settlement_receipt']
settlement['current_pre_hashes'] = copy.deepcopy(c['new_current_pre_hashes'])
settlement['current_post_hashes'] = copy.deepcopy(c['current_post_hashes'])
settlement['target_realpaths'] = list(c['current_post_hashes'])
new(normalizedp, normalized)
c['new_current_acceptance_relative_path'] = str(normalizedp.relative_to(P))
c['new_current_acceptance_sha256'] = fs(normalizedp)
c['new_build_evidence'] = {'result': copy.deepcopy(result)}
c.update(renewal_revision=196, renewal_queue_sha256=fs(qp), previous_epoch_sha256=vs(old), epoch_history_sha256=vs(history))
c.pop('caller_dependency_repair', None)
receiptp = C / 'SOURCE-INVALIDATION1-ACTUAL-RECEIPT.json'
assert fs(receiptp) == 'b73ff41c936843b32436f52c820527d9bb6ea7f7c96307ee1a35d4d2fc68886d'
receipt = json.loads(receiptp.read_bytes())
item = {k: receipt[k] for k in ('pre_sha256', 'post_sha256', 'prefix_size', 'appended_record_sha256', 'retired_source_sha256')}
item.update(path=receipt['target_relative_path'], receipt_relative_path=str(receiptp.relative_to(P)), receipt_sha256=fs(receiptp))
assert fs(P / item['path']) == item['post_sha256']
assert fs(P / 'docs/memory/evidence/index.jsonl') == receipt['source_index_sha256']
repairp = O / 'ROOT-RESUME-20261006-RELEASE-SOURCE-APPLICABILITY-REPAIR-A1.json'
repair = {'schema_version': 'paishu/root-postbuild-release-source-applicability-repair-v1',
    'decision': 'approved', 'scope': 'fixed-release-source-applicability-repair',
    'queue_id': c['queue_id'], 'queue_sha256': fs(qp), 'previous_epoch_sha256': vs(old),
    'previous_context_sha256': fs(oldp), 'failed_command_evidence_sha256': vs(failed['command_evidence']),
    'old_release_source_sha256': oldc['source_code_hashes']['scripts/final_release_check.sh'],
    'new_release_source_sha256': c['source_code_hashes']['scripts/final_release_check.sh'],
    'invalidation': item, 'source_index_sha256': receipt['source_index_sha256'],
    'current_post_hashes': c['current_post_hashes'],
    'host_memory_write_authorized': False, 'source_current_write_authorized': False}
new(repairp, repair)
c['release_source_applicability_repair'] = {'approval_relative_path': str(repairp.relative_to(P)),
    'approval_sha256': fs(repairp), 'previous_context_relative_path': str(oldp.relative_to(P)),
    'previous_context_sha256': fs(oldp)}
c['evidence_directory'] = str(C / 'production-release-repaired-postbuild-evidence')
assert Path(c['evidence_directory']).is_dir() and not Path(c['evidence_directory']).is_symlink()
beforep, afterp = C / 'POSTBUILD-FRESH-BEFORE.json', C / 'POSTBUILD-FRESH-AFTER.json'
before, after = json.loads(beforep.read_bytes()), json.loads(afterp.read_bytes())
assert before == after and before['raw_memory_parity'] is False
c['new_pair_evidence_refs'] = [str(beforep.relative_to(P)), str(afterp.relative_to(P))]
sdk = P / 'portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
sys.path[:0] = [str(P / 'scripts'), str(sdk.parent)]
spec = importlib.util.spec_from_file_location('root_release_renew_sdk', sdk)
r = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = r
spec.loader.exec_module(r)
observed = r.current_profile_memory_snapshot(q)
assert observed == after
new(O / 'ROOT-RESUME-20261006-RELEASE-FRESH-METADATA-OBSERVATION.json', observed)
authp = O / 'ROOT-RESUME-20261006-RELEASE-PRODUCTION-FIXED-VERIFY-A1.json'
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
contextp = O / 'ROOT-RESUME-20261006-RELEASE-PRODUCTION-ROOT-CONTEXT.json'
new(contextp, c)
from postbuild_resume_cli import configure_from_file
bridge = configure_from_file(r, contextp, fs(contextp))
assert bridge.release_source_applicability_repair(old, fs(qp))
bridge.release_source_document_pins()
assert r.sha256_bytes(r.canonical_json(bridge.base(q))) == c['original_queue_canonical_sha256']
assert fs(qp) == c['renewal_queue_sha256']
new(O / 'ROOT-RESUME-20261006-RELEASE-RENEW-PREFLIGHT-ACCEPTANCE.json',
    {'schema': 'root/release-renew-preflight-v1', 'accepted': True, 'context_sha256': fs(contextp),
     'authorization_sha256': fs(authp), 'repair_approval_sha256': fs(repairp),
     'queue_pre_sha256': fs(qp), 'archived_complete_epochs': 2,
     'raw_difference_count': after['raw_difference_count'], 'raw_memory_parity': False,
     'Queue_HostMemory_DB_writes': 0})
print(json.dumps({'context_path': str(contextp), 'context_sha256': fs(contextp),
    'authorization_sha256': fs(authp), 'release_repair_sha256': fs(repairp),
    'normalized_build_sha256': fs(normalizedp), 'consumer_acceptance_sha256': fs(consumerproofp),
    'raw_difference_count': after['raw_difference_count']}))

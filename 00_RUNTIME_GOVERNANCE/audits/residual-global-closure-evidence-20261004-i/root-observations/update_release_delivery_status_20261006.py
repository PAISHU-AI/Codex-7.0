"""Root-only current status update after actual required7 independent acceptance."""
import copy
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
O = Path(__file__).parent
I = O.parent
C = I / 'primary/closure-capability-repair-20261006/primary-caller-dependency-repair/release-source-applicability-repair'
fs = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
vs = lambda v: hashlib.sha256(json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()
ap = O / 'ROOT-RESUME-20261006-RELEASE-ACTUAL-REQUIRED7-INDEPENDENT-ACCEPTANCE.json'
a = json.loads(ap.read_bytes())
assert a['all7_accepted_internal'] and a['active_attempts'] == 0 and a['global_accepted'] is False
assert fs(Path(a['queue_path'])) == a['queue_sha256']
pp = O / 'ROOT-RESUME-20261006-RELEASE-CURRENT-PHYSICAL-ACCEPTANCE.json'
physical = json.loads(pp.read_bytes())
assert physical['zip_sha256'] == '81b56cb01b7ec9e90ad949b6c0529b4934b26ebfdddf7ddaf83d3a85b357c75e'
now = datetime.now(timezone.utc).astimezone().isoformat()
stamp = f'<!-- PAISHU_META updated_at={now} last_verified_at={now} authority_scope=project-audit source_hash=sha256:{fs(ap)} freshness_status=current supersedes=previous-active-Source-window-status-only superseded_by=none -->'
header = f'''# Current 内部七项实际验收通过；全局仍为部分验收 — {now}

本节为当前结论。以下旧章节按原日期及范围保留为历史证据。

- Source 修复及 Home Live 精确同步已经执行并独立验收。发布失败的
  旧源码捕获记录已追加一条失效登记；原 1,607 条前缀和 1,894 条
  证据索引保持。未将旧捕获哈希改为新哈希，未声称旧测试重新通过。
- 新 Current ZIP SHA-256：{physical['zip_sha256']}。
  实物六件及三组侧车、一次完整 CRC、{physical['member_count']} 个成员、
  {len(physical['source_projection_rows'])} 项 Source 投影通过，其中包括证据索引和失效登记。
  338 个 Skill、227 份原归属声明和两件附属文档均已核验。
- 包内实际消费者三例通过（退出 0、0、2），30 件指定成员独立读取，
  篡改附属文档被拒绝，临时消费者目录已不存在。
- 新生产阶段实际执行并独立接受七项：新包构建、运行态一致性、
  恢复、新鲜度、校验和、发布检查、最终状态。旧恢复失败和旧发布
  失败两个完整阶段及原 R180 队列保持；没有重标旧失败结果。
- 当前原生队列 revision={a['queue_revision']}，原历史状态仍为
  {a['native_state']}/{a['native_stage']}；新的有效视图七项通过、无活动租约。
  原 BLOCKED 收尾任务没有通过投影写回。项目交付 hook 单独收尾。
- PAISHU 提供且材料本身没有来源证明的内容，按用户声明登记为
  PAISHU；不再索取原始 ZIP 或资产授权文件。既有上游许可信息保持，
  整包公开分发验收仍未完成。
- 当前实际原始 Memory 差异为 {a['raw_difference_count']}，raw parity=false，
  actor attribution=unknown；精确宿主写入通道未暴露，Host Memory/DB 写入为 0。
  元数据稳定和 Current 内部通过不能代替原始字节精确一致。
- 全部 Agent 的后台身份、外部账号资源权限及全局隐私仍未验收。
  原外部六件临时产物的历史处置闭环保持，本次没有新增删除。
- 当前续接凭据有三小时有效期。现有 SDK inspect 同样校验期限，
  已成功阶段过期后的重绑定入口尚未实现；不声明跨会话永久可用。
- 无需重复人类授权。需要用户协助的第一步是查看 Codex 设置中
  是否有受支持的记忆导出/恢复入口；详细步骤见同目录协助说明。
- 全局 70% 保留为历史估算，不是当前精确比例；本次内部验收为 7/7。
  角色、进度原模板与样式保持，未新增原生客户端显示或 headless 验收声明。

独立验收：root-observations/{ap.name}。

{stamp}

'''
changes = []
for path in (I / 'PAYLOAD-CHANNEL-VERIFICATION-RESULT-20261006.md', P / '00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md'):
    before = path.read_bytes()
    after = header.encode() + before
    path.write_bytes(after)
    assert path.read_bytes().endswith(before)
    changes.append({'path': str(path), 'B0_sha256': hashlib.sha256(before).hexdigest(),
        'B1_B2_sha256': fs(path), 'historical_suffix_byte_preserved': True, 'trace_cleanup': 'no-op'})
lp = I / 'DELIVERY-RECEIPT.json'
before = lp.read_bytes()
d = json.loads(before)
protected_historical = {k: vs(v) for k, v in d.items() if k.startswith('historical_')}
active_keys = ('queue', 'required7', 'current', 'raw_HostMemory', 'UI', 'project_closeout', 'bulk_execution', 'postbuild_source_implementation_20261006')
assert 'historical_before_release_repaired_actual_epoch_20261006' not in d
d['historical_before_release_repaired_actual_epoch_20261006'] = {k: copy.deepcopy(d[k]) for k in active_keys}
d.update(updated_at=now, last_verified_at=now, source_hash='sha256:' + fs(ap),
    status='PARTIAL', internal_current_accepted=True, global_accepted=False,
    public_distribution_accepted=False, explicit_human_approval_question_pending=False,
    execution_protocol_accepted=True)
d['global_progress_estimate'] = 70
d['progress_basis'] = 'Historical global estimate preserved; actual repaired internal Current verification is 7/7; external and raw Memory acceptance remain separate.'
d['bulk_execution'] = {'operational_primary': '/root/residual_primary_v3',
    'latest_scope': 'actual release-repaired postbuild fixed verification chain',
    'actual_fixed_attempts': copy.deepcopy(a['actual_fixed_attempts']),
    'Source_Live_Current_production_changes_accepted': True,
    'backend_identity_attested': False}
d['current_postbuild_effective_sequence_accepted'] = True
d['historical_named_native_sequence_flags_not_this_epoch'] = [
    k for k in d if k.startswith('current_') and k.endswith('_native_sequence_accepted')]
d['queue'] = {'queue_id': a['queue_id'], 'path': a['queue_path'], 'sha256': a['queue_sha256'],
    'revision': a['queue_revision'], 'native_state': a['native_state'], 'native_stage': a['native_stage'],
    'native_counts': copy.deepcopy(a['native_counts']), 'active_leases': 0,
    'historical_native_failure_preserved': True, 'effective_next_stage': a['effective_next_stage']}
d['required7'] = {'all_succeeded': True, 'scope': 'repaired internal Current actual postbuild effective epoch',
    'records': {k: {'status': v} for k, v in a['effective_required7'].items()},
    'native_original_records_not_relabelled': True,
    'independent_acceptance': {'path': str(ap), 'sha256': fs(ap)}}
d['current'] = {'internal_only_accepted': True, 'public_distribution_accepted': False,
    'ZIP': {'path': str(P / '输出/资产包工作区/Current/PAISHU-Codex-Current.zip'), 'sha256': physical['zip_sha256']},
    'size': physical['zip_size'], 'members': physical['member_count'], 'exact_six_only': True,
    'post_hashes': copy.deepcopy(a['current_post_hashes']), 'stale_against_new_Source': False,
    'new_build_this_wave': True, 'full_CRC_runs_for_this_SHA': 1,
    'source_projection_count': len(physical['source_projection_rows']), 'ownership_notes': 227,
    'supplement_materials': 2, 'source_doc_projections': 2,
    'independent_physical_acceptance': {'path': str(pp), 'sha256': fs(pp)}}
d['raw_HostMemory'].update(actual_fresh_difference_count=a['raw_difference_count'], raw_parity=False,
    accepted=False, writes=0, actor_attribution='unknown', production_resume_accepted=True,
    count_freshness_note='Actual latest stable pair and Root independent same snapshot; raw parity remains false',
    latest_observation={'path': str(O / 'ROOT-RESUME-20261006-RELEASE-FRESH-METADATA-OBSERVATION.json'),
        'sha256': fs(O / 'ROOT-RESUME-20261006-RELEASE-FRESH-METADATA-OBSERVATION.json')})
d['residual_requirements'] = [
    'User-supplied no-source material registered PAISHU; known upstream obligations preserved; complete public distribution unaccepted.',
    'Raw Host Memory233 remains false; exact supported target transport unbound; Codex settings UI access denied.',
    'Backend Agent identity, external account resource scopes and global privacy remain unaccepted.',
    'Completed epoch renewal after private-context expiry is not implemented; current actual7 is scope/time bounded.']
d['postbuild_source_implementation_20261006'] = {'accepted_actual_source_and_live': True,
    'SDK_current_sha256': '6f663ec36a89673d0c58090942334e665ee39dc8a8947e8ff10def906d491271',
    'release_repair_source_targets': 5, 'release_repair_Live_targets': 2,
    'targeted_new_tests': 6, 'compatibility_tests': 21, 'Source14_execution': True,
    'new_Current_build': True, 'production_rebind': True, 'actual_required7_accepted': True,
    'complete_failed_epochs_preserved': 2, 'completed_epoch_expiry_renewal_implemented': False,
    'Root_acceptance': {'path': str(ap), 'sha256': fs(ap)}}
assert all(vs(d[k]) == digest for k, digest in protected_historical.items())
lp.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n')
changes.append({'path': str(lp), 'B0_sha256': hashlib.sha256(before).hexdigest(), 'B1_B2_sha256': fs(lp),
    'historical_existing_objects_preserved': True, 'trace_cleanup': 'no-op'})
guide = O / 'HOST-MEMORY-SUPPORTED-CHANNEL-USER-STEPS-20261006.md'
oldguide = guide.read_text()
old = '正在本地实现。这些工作不要求你提供新资料；它们不能把原始记忆'
newtext = '已完成本次实际执行验收。这些工作不要求你提供新资料；它们不能把原始记忆'
assert oldguide.count(old) == 1
guide.write_text(oldguide.replace(old, newtext) + '\n' + stamp + '\n')
receipt = O / 'ROOT-RESUME-20261006-RELEASE-CURRENT-STATUS-UPDATE-ACCEPTANCE.json'
assert not receipt.exists()
fd = os.open(receipt, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, 'w', encoding='utf-8') as f:
    json.dump({'schema': 'root/current-status-update-acceptance-v1', 'accepted': True,
        'scope': 'current header and active pointers only', 'changes': changes,
        'guide_sha256': fs(guide), 'trace_guard': 'B1 equals B2; audit history and boundaries retained',
        'Source_Live_Current_Queue_HostMemory_DB_writes': 0}, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps({'receipt_path': str(receipt), 'sha256': fs(receipt), 'ledger_sha256': fs(lp)}))

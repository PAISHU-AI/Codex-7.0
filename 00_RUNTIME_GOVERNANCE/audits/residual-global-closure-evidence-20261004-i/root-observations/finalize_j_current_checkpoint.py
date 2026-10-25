"""Publish audit-only current state after accepting the actual terminal Queue."""
from pathlib import Path
import datetime
import hashlib
import json
import os

P = Path('/Users/hinchamtsang/GPT Codex PAISHU HONE ')
A = P / '00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i'
O = A / 'root-observations'
N = A / 'primary/next6-source-apply/native-i/finding-repair-j/native-j'
QP = P / '00_RUNTIME_GOVERNANCE/queues/queue-20261004-global-closure-finding-repair-successor-j.json'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
q = json.loads(QP.read_text())
assert q['state'] == 'PARTIAL' and q['current_stage'] == 'CLOSEOUT'
assert not any(t.get('lease') for t in q['tasks'].values())
assert all(q['counts'][s] == 0 for s in ['FAILED', 'BLOCKED', 'READY', 'PENDING', 'RUNNING', 'WAITING_APPROVAL'])
required = ['VERIFY-BUILD-CURRENT-PACKAGE', 'VERIFY-RUNTIME-PARITY', 'VERIFY-REGISTRY-DISCOVERY', 'VERIFY-RESTORE', 'VERIFY-PACKAGE-FRESHNESS', 'VERIFY-CHECKSUM', 'VERIFY-RELEASE']
checks = {}
for k in required:
    t = q['tasks'][k]
    assert t['status'] == 'SUCCEEDED' and t['attempts'] == 1
    ce = t.get('command_evidence')
    if ce:
        assert ce['exit_code'] == 0
        matches = [p for p in N.glob(k + '-command*.stdout') if sha(p) == ce['stdout_sha256']]
        assert len(matches) == 1
        stderr = matches[0].with_suffix('.stderr')
        assert sha(stderr) == ce['stderr_sha256']
    checks[k] = {'status': t['status'], 'attempts': t['attempts'], 'command_evidence': ce}
post = q['tasks']['VERIFY-BUILD-CURRENT-PACKAGE']['result']['current_build_settlement_receipt']['current_post_hashes']
assert len(post) == 6 and all(sha(Path(p)) == h for p, h in post.items())
physical = O / 'ROOT-J-CURRENT6-PHYSICAL-CRC-AND-PROJECTION-ACCEPTANCE.json'
assert sha(physical) == 'f378e67f2828efac9962daf86e51fccafc26de117a50bad4bd4e7e7d70deb490'
final = N / 'J-FINAL-NATIVE-QUEUE-RECEIPT.json'
assert json.loads(final.read_text())['queue_sha256'] == sha(QP)
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat()
def new_json(path, value):
    with path.open('x', encoding='utf-8') as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write('\n')
accept = O / 'ROOT-J-TERMINAL-REQUIRED7-SCOPED-ACCEPTANCE.json'
new_json(accept, {'schema': 'paishu/root-j-terminal-scoped-acceptance-v1', 'updated_at': now, 'last_verified_at': now, 'authority_scope': 'project-audit', 'source_hash': sha(QP), 'queue_path': str(QP), 'revision': q['revision'], 'counts': q['counts'], 'required7': checks, 'physical_acceptance_sha256': sha(physical), 'native_terminal_receipt_sha256': sha(final), 'current_post_hashes': post, 'internal_current_accepted': True, 'global_accepted': False, 'public_distribution_accepted': False, 'raw_HostMemory_parity': False, 'raw_HostMemory_differences': 230, 'HostMemory_writes': 0, 'no_active_leases': True, 'mutation_authority': False})
state = {'schema': 'paishu/v7-message/v1', 'roles': ['刘亦菲', '编排专家彼得', '治理专家吉恩'], 'progress': {'schema': 'paishu/progress-card/v1', 'task_title': '全局整改与验收', 'percent': 70, 'completed_nodes': 2, 'nodes': ['证据与执行路径', '补证与实际处理', '全局独立验收'], 'status': '本轮内部验收7/7；全局仍缺证据', 'tone': 'warn', 'evidence': '来源修复、Live188与新Current通过；70%为既有阶段估计', 'next_action': '补齐完整权利、Host Memory精确对账与全部Agent及账号验收证据', 'accepted': False, 'estimate': True}}
new_json(O / 'J-TERMINAL-VERIFIED-UI-STATE.json', state)
zip_path = P / '输出/资产包工作区/Current/PAISHU-Codex-Current.zip'
headline = f'''# 当前有效验收节点 — {now}

- 本轮内部 Current 七项必需验收均首次实际 SUCCEEDED；终态 J{q['revision']}，PARTIAL/CLOSEOUT。
  原生任务计数：{json.dumps(q['counts'], ensure_ascii=False)}；无活动租约、待执行或待审批任务。
- 新 Current ZIP SHA-256：{sha(zip_path)}；481,655,825 bytes，11,890 members。
  六项实物哈希、CRC、三组校验和边文件及两份新来源说明与14项投影独立核验通过。
- Source 分类：206 待来源复核 /65 许可登记待分发复核 /67 已复核；Live188 字节及权限接受。
  Source953真实验证与本次发布验收通过；没有对外发布或新增整包公开分发许可。
- 原始 Host Memory 仍有230项差异，parity=false，零写入。
  325/173是Portable/Live实际文件数；目录均15项。限定包验收不替代原始记忆对账。
- 全部18 Agent工作流、未点名自动选择、独立后台身份、外部账号及全局隐私仍缺完整证据。
  36份TOML元数据和本轮实际AgentEyes调用只证明对应已观察范围。
- 全局仍PARTIAL/accepted=false；70%保留为旧阶段估计，不是实时任务完成率，也不是待用户重复授权。
  外部六件临时产物处置已有历史接受；本轮没有新增清理。
- Root限定终态接受：{sha(accept)}。

以下旧节点只保留各自日期下的历史证据；旧计数、待授权或旧Current描述不覆盖上方当前结论。

<!-- PAISHU_META updated_at={now} last_verified_at={now} authority_scope=project-audit source_hash=sha256:{sha(accept)} freshness_status=current supersedes=previous-active-evidence-index superseded_by=none -->

'''
old_hashes = {}
for f in [A / 'SUMMARY.md', P / '00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md']:
    old = f.read_text()
    old_hashes[str(f)] = sha(f)
    f.write_text(headline + old, encoding='utf-8')
receipt = A / 'DELIVERY-RECEIPT.json'
old_sha = sha(receipt)
old = json.loads(receipt.read_text())
fresh = {'schema': 'paishu/root-j-current-scoped-delivery-v2', 'updated_at': now, 'last_verified_at': now, 'authority_scope': 'project-audit', 'source_hash': sha(accept), 'status': 'PARTIAL', 'internal_current_accepted': True, 'global_accepted': False, 'public_distribution_accepted': False, 'global_progress_estimate': 70, 'progress_basis': 'legacy stage estimate; not real-time task completion fraction', 'queue': {'path': str(QP), 'revision': q['revision'], 'sha256': sha(QP), 'counts': q['counts'], 'state': q['state'], 'current_stage': q['current_stage'], 'active_leases': 0}, 'required7_succeeded': 7, 'Current_fresh': True, 'current_post_hashes': post, 'SourceReview_counts': {'manual-review-required': 206, 'license-recorded-review-before-sharing': 65, 'reviewed-license-and-attribution': 67}, 'Live188_applied_and_accepted': True, 'explicit_human_option_pending': False, 'HostMemory_writes': 0, 'raw_HostMemory_differences': 230, 'raw_HostMemory_parity': False, 'new_external_cleanup_deletions': 0, 'root_acceptance_sha256': sha(accept), 'summary_sha256': sha(A / 'SUMMARY.md'), 'current_index_sha256': sha(P / '00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md'), 'UI_state_sha256': sha(O / 'J-TERMINAL-VERIFIED-UI-STATE.json'), 'previous_receipt': {'freshness_status': 'historical-evidence', 'sha256': old_sha, 'payload': old}, 'supersedes': 'previous I partial delivery receipt', 'superseded_by': None, 'freshness_status': 'current'}
receipt.write_text(json.dumps(fresh, ensure_ascii=False, indent=2) + '\n')
new_json(O / 'ROOT-J-AUDIT-STATE-PUBLICATION-RECEIPT.json', {'updated_at': now, 'changed_old_hashes': old_hashes, 'delivery_receipt_sha256': sha(receipt), 'Current_post_hashes_preserved': all(sha(Path(p)) == h for p, h in post.items()), 'package_included_source_writes': 0})
print(json.dumps({'revision': q['revision'], 'root_acceptance_sha256': sha(accept), 'updated_audit_paths': [str(x) for x in [A / 'SUMMARY.md', P / '00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md', receipt]]}, ensure_ascii=False))

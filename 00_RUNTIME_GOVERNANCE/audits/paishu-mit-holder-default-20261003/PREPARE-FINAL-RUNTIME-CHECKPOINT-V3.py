"""Generate exact excluded runtime-index checkpoint only after native terminal closeout; no target write."""
import json,hashlib,runpy,datetime,collections
from pathlib import Path
D=Path(__file__).resolve().parent;n=runpy.run_path(str(D/'NATIVE-TRUSTED-V8.py'));q=n['queue']();e=n['engine'];P=n['PROJECT'];assert q['state']=='PARTIAL' and q['tasks']['REMEDIATE-CLOSEOUT']['status']=='MANUAL_CHECK'
assert not any(t['status'] in ['READY','PENDING','RUNNING','WAITING_APPROVAL','FAILED'] or t['lease'] for t in q['tasks'].values())
required=['VERIFY-BUILD-CURRENT-PACKAGE','VERIFY-RUNTIME-PARITY','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RESTORE','VERIFY-RELEASE','VERIFY-FINAL-STATUS'];assert all(q['tasks'][t]['status']=='SUCCEEDED' for t in required)
import current_package_contract as c
relative='00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md';assert c.is_current_source_excluded(Path(relative).parts)
p=P/relative;pre=p.read_bytes();prehash=hashlib.sha256(pre).hexdigest();suffix=pre[pre.index(b'# Current Runtime Audit'):];now=datetime.datetime.now(datetime.timezone.utc).isoformat();counts=dict(collections.Counter(t['status'] for t in q['tasks'].values()));zip_path=Path(e._current_exact_six(q)[0]);zsha=hashlib.sha256(zip_path.read_bytes()).hexdigest()
header=f"""# Latest verified runtime checkpoint — {now}

- 最新原生终态：`paishu-mit-holder-default-20261003`，唯一 Queue
  `queue-20261003-sol-paishu-mit-holder-successor.json`，revision{q['revision']}，
  `PARTIAL/CLOSEOUT`；{counts.get('SUCCEEDED',0)}成功、{counts.get('MANUAL_CHECK',0)}手动、{counts.get('SKIPPED',0)}跳过，无活动、失败或租约。
- 本机管理默认 owner 为 PAISHU；PAISHU 原创及其有权许可的新增贡献默认
  `Copyright (c) 2026 PAISHU`。第三方原版权声明与完整 MIT LICENSE 均保留。
  该默认不追溯授予未知来源权利，不等于整包公开许可。
- 新内部 Current ZIP：`{zsha}`；{zip_path.stat().st_size}bytes，11849members，
  338selected Skills。实际六件、独立 ZIP 与原生 required7 已接受。
- Source8、项目索引1、snapshot1、精确 Live9、derived14 已按本轮审批实施；
  Source review 仍为207manual/84license-recorded/47reviewed，历史213权利未追溯授予。
- 18不同注册身份为既有跨阶段有界组件验收，不证明18完整正向工作流、
  匿名Host选择、后台模型身份或全局隐私；当前聊天两卡已有用户显示验收。
- Host Memory观察-only；本轮原始226差异/raw parity false，零Host/Portable Memory写入。
  公共整包 grant false；50残留仅历史/只读报告候选，未授权泛清理。
- 本轮证据：`paishu-mit-holder-default-20261003/SUMMARY.md`、`DELIVERY-RECEIPT.json`；
  物理接受：`root-observations/ACTUAL-CURRENT-PACKAGE-INDEPENDENT-ACCEPTANCE.json`；
  后续原生门接受与终态由本轮实际 Root 收据支撑。

以下全部旧checkpoint保留为历史观察，其“Latest”仅指当时窗口。

<!-- PAISHU_META updated_at={now} last_verified_at={now} authority_scope=project-audit source_hash=sha256:{prehash} freshness_status=current supersedes=previous-checkpoint-header superseded_by=none -->

""".encode()
post=header+suffix;candidate=D/'CURRENT_RUNTIME-FINAL-CANDIDATE.md';candidate.write_bytes(post);plan={'target':str(p),'target_relative':relative,'pre_sha256':prehash,'post_sha256':hashlib.sha256(post).hexdigest(),'candidate':str(candidate),'mode':420,'entire_historical_suffix_preserved':True,'suffix_sha256':hashlib.sha256(suffix).hexdigest(),'Current_source_excluded':True,'Current_rebuild_required':False,'queue_revision':q['revision'],'queue_sha256':e.sha256_path(n['QUEUE']),'actual_Current_zip_sha256':zsha};(D/'CURRENT-RUNTIME-FINAL-EXACT1-PLAN.json').write_text(json.dumps(plan,indent=2)+'\n');print(json.dumps(plan))

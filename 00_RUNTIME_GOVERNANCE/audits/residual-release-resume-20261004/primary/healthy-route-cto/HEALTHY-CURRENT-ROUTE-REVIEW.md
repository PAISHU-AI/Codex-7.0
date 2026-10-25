# Healthy Current 最短路径只读审查

状态：complete（只读技术审查完成）；路径结论：blocked（现有 API 全链不可达）。
Primary=/root/residual_primary_v3；Root 独立审批；mutation_authority=false。
未修改 Source、Queue、Current、预算；未执行 native task、suite、CRC、builder、Memory 内容读取。

## 结论

空 selected + 空 targets 在现有引擎合法，但它只省去选中 Finding 的修复，不自动省去固定 REMEDIATE 任务。
在保持 Source14 不变、零 Current 重建的本轮约束下，无法从新 AUDIT→REMEDIATE 到真实 VERIFY-RELEASE RUNNING：

1. required REMEDIATE-APPROVAL-GATE 强制非空targets的 Portable-only持久计划bundle，没有emptyScope例外。
2. required command REMEDIATE-REFRESH-MANIFESTS 没有 supported skip/no-op。
3. 若新的 freshMemory 使用当前 v8，Healthy Current eligibility 仅收 v4-v7，拒绝 v8。

G188 原 FAILED 1/1 保留；本报告不赋予重试、Source repair 或新审批权。

## 准入与 API

- part_13.py:615 validate_empty_healthy_current_scope：selected=[]；actionable 必须非空、全部 omitted，且其 ID 是 G01-LIVE-RUNTIME-PARITY-DRIFT / G08-DURABLE-MEMORY-PARITY 子集，无 G15。
- part_13.py:705 bind_prebinding_scope：仅 INGEST SUCCEEDED、PLAN READY 的未绑定窗口；当前 revision/SHA/catalog/engine/audit/Finding snapshot 精确绑定。引擎对 omitted Finding 改 required=false/status=SKIPPED、标记 report_only_unbound 并从 barrier移除。不是修复成功。
- part_14.py:3 apply_target_bindings：选中 actionable 为空时 finding_bindings=[] 被允许；冻结 SHA(canonical_json([]))，phase slices同为空。
- part_16.py:307 healthy_current_eligibility：无任何 G15 Finding/slice、无 delegated rebuild；空 scope/target/slices；10项 evidence 全部 SUCCEEDED；fresh settlement 仅允许 v4-v7。不能 MANUAL_CHECK 代替。
- part_16.py:342 healthy_current_expected：生成预期 typed receipt 的计算 API，非 mutation；随后 validator重算所有绑定、exact-six文件hash、三checksum sidecar、selected ZIP/profile验证。
- part_16.py:393 accept_healthy_current：仅 build WAITING_APPROVAL、approval/lease/result均None、attempts=0，匹配 exact revision/SHA；引擎写 build SUCCEEDED，receipt明确 build_performed=false/runtime_mutation=false/mutation_authority=false，重采exact-six防漂移。不是手工complete伪success。
- part_10.py:553 Current result validation 将 healthy acceptance 与 delegated build分开验证。

## 逐固定任务的合法处置

| 任务 | 当前支持与限制 |
|---|---|
| REMEDIATE-INGEST-FINDINGS | 必须真实 enqueue_findings；complete_task禁止自行完成（part_11:395）。 |
| REMEDIATE-PLAN | required；可真实完成无变更计划并固定 digest；不能SKIPPED（part_10:505、part_11:440）。 |
| REMEDIATE-TARGET-BINDINGS | required；真实claim/complete且finding_bindings=[]，通过apply_target_bindings；不是SKIP。 |
| REMEDIATE-APPROVAL-GATE | required A3/用户A1兼容标签；not_applicable拒绝required task（part_11:622）。part_02:3 approval_requires_persisted_plan_bundle 无emptyScope例外，part_11:510强制bundle，part_02:88-90要求非空targets。这是最早确定阻断；不能以假target批准空计划。 |
| REMEDIATE-PREHASH-CHECK | required；可真实验证空目标、plan/approval绑定，结果runtime_mutation=false；不能SKIP。 |
| REMEDIATE-APPLY-BARRIER | required；确认 omitted Finding已report_only、无active修复，真实零操作结算；不能SKIP。 |
| REMEDIATE-PROJECT-RECORD | required；真实记录本lineage的空变更/未修复证据，可runtime_mutation=false；不能假称写入Source。 |
| REMEDIATE-RUNTIME-MEMORY-SYNC | required=false A3；approve_task decision=not_applicable 可引擎SKIP，需合法审批包；不读取/改Memory正文。 |
| REMEDIATE-REFRESH-MANIFESTS | required command：无法SKIP/not_applicable/手工complete。必须 execute真实handler。这是第二处确定阻断。 |
| REMEDIATE-SYNC-LIVE | required=false A4；合法not_applicable审批可SKIP，但依赖fixed14已闭合。 |
| REMEDIATE-SAFE-CLEANUP | required；只能真实只读disposition/有界Cleaner handoff，不执行删除；可no-action结果，不能SKIP。 |
| VERIFY-FINDINGS | required；真实核验遗漏的G01/G08仍未修复、仅report_only，无所选目标；不能把仍有的Finding写成fixed。 |
| VERIFY-POST-AUDIT-* | 全套新post audit G01-G15+synthesize+seven artifacts+validate真实新证据；非SKIP。 |
| VERIFY-REGISTRY-DISCOVERY | 真fresh-session discovery，Healthy准入要求SUCCEEDED。 |
| VERIFY-POST-FRESH-MEMORY-SETTLEMENT | 真实新profile settlement SUCCEEDED；当前v8与Healthy准入不兼容。 |
| VERIFY-BUILD-CURRENT-PACKAGE | 在满足全部Healthy准入时accept_healthy_current可合法无builder结算；v8目前拒绝。 |
| VERIFY-RUNTIME-PARITY / VERIFY-RESTORE / VERIFY-PACKAGE-FRESHNESS / VERIFY-CHECKSUM | required command；分别真实execute。Healthy acceptance不替代它们。 |
| VERIFY-RELEASE | 以上依赖成功才能READY，execute_task/claim真实RUNNING；required且max_attempts=1。不能沿用G FAILED任务、手工复写或伪造metadata。 |
| VERIFY-FINAL-STATUS / REMEDIATE-CLOSEOUT-* | 仍须真实状态与receipt；optional candidate handoff可SKIP且须真实no-candidate证据。未能到release则不得宣告native7完成。 |

## empty approval-gate 阻断

part_02.py:3-16 approval_requires_persisted_plan_bundle 对current REMEDIATE + A3 approval-gate一律为True。
part_11.py:470/510 将plan_authorization_bundle_path/SHA列为必需字段并真实validate。
part_02.py:87-90 targets=[]直接报 approval bundle targets are missing；:83-85 scope须Portable-only。
没有针对selected=[]的例外，也没有required gate not_applicable路径。不能杜撰非空target来掩盖空变更计划。

## fixed14 阻断的代码证据

catalog:715 固定 required command，handler=generate-runtime-governance-manifests。
part_10:505仅required=false允许SKIPPED。
part_11:396 command tasks只能execute；approve_task:623 required A3/A4不能not_applicable，且fixed14是A2。
part_02:589 argv固定 exact_manifest_transaction.py apply；:787精确新plan+authorization preflight。
exact_manifest_transaction.py:18目标必须14；:60 apply生成暂存结果后:74-75逐14调用_replace。
无empty/noop/unchanged分支；:81返回status=applied；part_12:93成功记录runtime_mutation=true。
因此即使bytes碰巧不变，仍发生14次原子替换，不能报告no-mutation。禁止复用旧G123 runner或审批。

## v8 阻断与 lineage

G188 settlement schema=paishu-ceo-agent/fresh-memory-settlement-v8。
part_16:337 allowset为v4/v5/v6/v7，无v8。
part_17:52/58仅扩展通用live/zip validator；没有替换healthy_current_eligibility。
不能凭文档“稳定v4”把v8当已支持，也不能改变profile或降级掩盖此限制。

part_09:342 successor_from_complete_audit保留同queue_id、新run_id；仅COMPLETE AUDIT/CLOSEOUT源，G188是PARTIAL REMEDIATE，不能直接作为该API源。
part_09:263 successor_from_terminated仅适用于严格验证superseded terminal predecessor（相关状态变更需独立Root边界）；不能把G失败改成成功。
新的合法AUDIT closeout后part_09:607 continue_to_remediate需要新post-audit路径与绑定authorization；旧审批不继承。

## Healthy 必需10项 evidence（part_01:477）

STATUS-PACKAGE-FRESHNESS、AUDIT-PACKAGE-FRESHNESS、STATUS-RESTORE-READINESS、AUDIT-RESTORE-DRY-RUN、
VERIFY-POST-AUDIT-G01/G14/G15/VALIDATE-ARTIFACTS、VERIFY-REGISTRY-DISCOVERY、VERIFY-POST-FRESH-MEMORY-SETTLEMENT。
它们必须SUCCEEDED/outcome SUCCEEDED；receipt绑定初次与post audit、exact-six、policy、profile、checksum，任何漂移失效。

下一安全动作：Primary/Root接受此阻断证据，在新exact边界独立选择治理决策。
在本次只读范围内没有现成合法的 empty approval bundle、fixed14 no-op API，也没有v8 healthy acceptance；不能声称已有全链最短路径。

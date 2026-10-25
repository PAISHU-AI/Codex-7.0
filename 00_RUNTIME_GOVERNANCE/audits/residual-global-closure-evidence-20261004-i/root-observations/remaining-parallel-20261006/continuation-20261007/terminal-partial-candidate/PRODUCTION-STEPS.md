# Root正式推进步骤（候选尚待最终验收）

本文件给输入接口和真实命令模板，不构成第二授权/执行控制平面。
`PRODUCTION-RUNNER.py` 只读校验最终Apply Map并打印步骤；不执行正式事务，
不生成已批准Root凭据。Root沿现有工具逐stage直接执行并保存实际回执。

## 依赖顺序

1. 最终七target Map、当前preSHA、测试对应七SourceSHA、CQO/Primary接受。
2. Root用已采用的exact前后SHA文件事务/平台工具应用Canonical7；
   再以独立平台许可精确镜像Live7（含contract、Agent/tests）。
   不通过旧native任务claim/complete，不更改冻结原任务。
3. 使用现有 `scripts/generate_runtime_governance_manifests.py` 和
   `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/exact_manifest_transaction.py`
   生成、preview并Root批准exact14派生计划后apply。
   make_plan签名是 `make_plan(project,generator,targets,generator_sha,queue_binding)`；
   apply签名是 `apply(plan_path,auth_path)`。本次exact7与现有project evidence ledger精确交集只有两个旧capture，
   均早已失效：ev.2026-07-18.229→inv.2026-07-18.166、
   ev.2026-07-18.231→inv.2026-07-18.168。其余5target无capture。
   此依赖为no-op：不重跑旧ScriptBehavior-v2、不生成多余audit/invalidations，
   不改docs/memory两个ledger。支持检查入口是只读
   `python3 -B scripts/audit_project_memory_evidence.py`，默认消费
   `docs/memory/evidence/index.jsonl`与`docs/memory/invalidations.jsonl`。
4. Root保存当前exact6 prestate，独立许可后调用真实builder：

```bash
/opt/homebrew/opt/python@3.14/bin/python3.14 -B scripts/build_current_package.py \
  --expected-prestate <Root-exact6-prestate.json> \
  --source-selection <Root-internal-source-policy.json> \
  --source-selection-sha256 <actual-policy-SHA> --source-selection-v3
```

   policy四implementations未变且envelope未过期时可实核复用；不能虚造新policy。
   Root必须保存actual build command/stdio SHA、result/newCurrent6及独立CRC/源码投影。
5. Source升级后旧过期context只能archive校验。Root保存fresh metadata双快照，
   完整old→new delta、actor=unknown、raw/globalfalse；已有文件变化/缺席不能
   append豁免。Root独立接受完整delta，实际写前再采样相同新基线。
6. 用下面的helper吐draft；Root按准确顺序最终化，fresh UTC整秒授权。
7. 实际CLI completed-epoch-replace，逐项串行真实固定六门，再独立接受真实新7。
8. 复用同run既有一次fingerprint/record/query/route/handoff/project hook，
   以fresh terminal权限绑定新7真实证据，执行terminal-partial。
   它是PARTIAL，仍保留G08/rawfalse和原native任务/counts/历史。
   未来continue-partial必须Root新exact权限、完整封存关系、新验证结果为空。

## Helper准确入口与request

```bash
/opt/homebrew/opt/python@3.14/bin/python3.14 -B \
  portable-runtime/.codex/agents/paishu-ceo-agent/scripts/prepare_source_upgrade_draft.py \
  --lifecycle-request <0600-Root-request.json> \
  --lifecycle-request-sha256 <raw-request-SHA> \
  --output-directory <root-observations/新的draft目录>
```

request只含以下字段，所有ref格式是
`{"relative_path":"00_RUNTIME_GOVERNANCE/audits/.../root-observations/file.json","sha256":"真实SHA"}`。
字段集合以已hash绑定的 `prepare_lifecycle_draft` 实现为准：

```json
{
  "operation": "completed-epoch-replace",
  "project_root": "<当前真实绝对project路径>",
  "predecessor": {
    "queue_archive": {"relative_path":"<R224-RAW-QUEUE>","sha256":"72e3d51514189d6868ecbddef251374855b3c49fdc2c6d074a3a4fa85adbc466"},
    "previous_context": {"relative_path":"<ROOT-CONTINUE-CONTEXT>","sha256":"a5cb3f7d935f36cde53f57bafc3fd83a50414741d8d589f1abaac5d279685c1d"},
    "readonly_receipt": {"relative_path":"<R224-READONLY-ACTUAL>","sha256":"8df60aacacad0f880cb4839675c1beb9a59d3bf4dc7c431ee02fb43eaf52fee0"},
    "history_acceptance": {"relative_path":"<Root-final-history>","sha256":"<Root-final-history-SHA>"}
  },
  "new_current_acceptance": {"relative_path":"<实际newCurrent evidence>","sha256":"<真实SHA>"},
  "new_root_profile_context": {"relative_path":"<实际四字段V8绑定JSON>","sha256":"<真实SHA>"},
  "fresh_pair": {"before":{"relative_path":"<freshbefore>","sha256":"<真实SHA>"},"after":{"relative_path":"<freshafter>","sha256":"<真实SHA>"}},
  "residual_findings": [{"finding_id":"G08-DURABLE-MEMORY-PARITY","evidence":["EV-G08-08"],"pending_acceptance_requirements":["Privacy scan, candidate provenance, and exact Portable/Live memory parity pass."]}],
  "package_host_observation_policy": "<完整已批准policy对象或null>",
  "new_evidence_directory": "<Root新独立actual evidence目录>",
  "acceptance": null,
  "final_names": {"history":"<history.json>","proof":"<proof.json>","verification_context":"<verification-context.json>","verification_authority":"<verification-auth.json>","lifecycle_context":"<lifecycle-context.json>","lifecycle_authority":"<lifecycle-auth.json>"}
}
```

其中package policy须使用真实已有完整对象，不能把此示意字符串当JSON执行输入。
Root既有R224两0600原件直接复用，不重新造旧read-only回执或替换原件。
newCurrent evidence必须真实新Source全pins、新Current6、actual build result和command。
terminal request的acceptance改为5refs：build、build_command、fixed_six、
independent_acceptance、closeout；fixed_six按固定顺序每项task_id/command ref。
closeout指向Root typed接受件，引用真实既有summary/record/query/route/handoff/hook，
不修改0644旧产物，也不重复record。

## Root最终化顺序

helper只输出DRAFT-VERIFICATION-CONTEXT、DRAFT-LIFECYCLE-CONTEXT、
DRAFT-LIFECYCLE-PROOF、DRAFT-HISTORY-ACCEPTANCE，均unapproved。

1. Root根据actual archive/readonly/历史完整性把history decision置accepted，保存0600。
2. 回填predecessor.history_acceptance真实SHA；更新proof/predecessor并明确完整delta；
   Root设置proof decision=approved及当前UTC整秒issued_at/有界expires_at，保存0600。
3. 回填verification_context.lifecycle_parent中的proof ref/真实SHA，
   所有Source/Livepins保留并添加新module，epoch_history绑定新空数组；
   Root按现有verification AUTH_SCHEMA独立批准、回填auth rawSHA并保存0600。
4. 回填lifecycle_context.verification_context和proof refs真实SHA；
   Root按AUTH_SCHEMA=paishu/root-postbuild-lifecycle-authority-v1批准该操作。
   auth.context_sha256使用该context去掉authorization_sha256后的规范sha；
   最后回填auth rawSHA并保存lifecycle context0600及独立caller SHA。
5. terminal不得改写原verification context或继承过期权限；它使用独立fresh lifecycle
   auth批准事务、引用相同完整verification epoch。历史读取不授予写权。

上述所有布尔批准由Root按已有用户授权和实际证据最终化；helper不得自签批准。
最终schema由newmodule PROOF_FIELDS、validate_archive、validate_actual_seven强验证。

## 真实CLI

```bash
/opt/homebrew/opt/python@3.14/bin/python3.14 -B \
  portable-runtime/.codex/agents/paishu-ceo-agent/scripts/postbuild_resume_cli.py \
  completed-epoch-replace --root-context <fresh-lifecycle-context.json> \
  --root-context-sha256 <raw-context-SHA> --expected-revision <实际revision> \
  --expected-queue-sha256 <实际rawQueue-SHA>
```

六门使用同CLI的 `attempt`，fresh verification-context/SHA，逐次新CAS与
`--task-id`：VERIFY-RUNTIME-PARITY、VERIFY-RESTORE、VERIFY-PACKAGE-FRESHNESS、
VERIFY-CHECKSUM、VERIFY-RELEASE、VERIFY-FINAL-STATUS。
terminal-partial和continue-partial使用相同exact CLI参数及相应操作权限。
每stage保存actual stdout/stderr及SHA、argv、exit、tested/installed Source SHA；
失败保留，guard拒绝不能作为通过。当前候选尚未全部验收，不晋级。

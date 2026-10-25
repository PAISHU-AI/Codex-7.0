# Root 本次 idle replacement 执行接续

仅 Root 正式应用；Primary 候选不含生产授权。先按最终 map 应用 Source7
脚本+测试，精确镜像 Live7，再生成现行 Derived14 与 caller manifest、实际构建
Current6，并独立保存新的 build acceptance。不得沿用旧 7/7 作为新验证。

现有不可变历史输入：
- R210-RAW-QUEUE：d0f0dfc43a2f65118b3ac36c386aa41b2ccdc116e502de60e345c5b4ab49f652
- R210-READONLY-ACTUAL：ab34c2f9634644af6a7aa863c9c9707d0f0fe99332709ec51bc5e44385266005
- FRESH3-CONTEXT：e97d22af8dd492afc2a4bdc5a6cc2c3f1b77bf1919f0fd716206de548e89f348

下面的新 profile context、新 Current acceptance、新稳定 before/after、独立 evidence
目录先由 Root 真实生成。所有参数 SHA 从对应原字节计算；目录/文件名为本次建议
明确目标，若采用其他新目标应按实际名称传参。旧证据不得覆盖。

```bash
TASK_ROOT='/Users/hinchamtsang/GPT Codex PAISHU HONE '
TASK_O="$TASK_ROOT/00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/root-observations"
python3 -B "$TASK_ROOT/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/prepare_source_upgrade_draft.py" \
  --idle-replace --package-append-observation \
  --previous-context "$TASK_O/ROOT-PARALLEL-20261006-FRESH3-CONTEXT.json" \
  --previous-context-sha256 e97d22af8dd492afc2a4bdc5a6cc2c3f1b77bf1919f0fd716206de548e89f348 \
  --queue-revision 210 \
  --queue-sha256 d0f0dfc43a2f65118b3ac36c386aa41b2ccdc116e502de60e345c5b4ab49f652 \
  --queue-archive "$TASK_O/ROOT-PARALLEL-20261006-R210-RAW-QUEUE.json" \
  --queue-archive-sha256 d0f0dfc43a2f65118b3ac36c386aa41b2ccdc116e502de60e345c5b4ab49f652 \
  --readonly-receipt "$TASK_O/ROOT-PARALLEL-20261006-R210-READONLY-ACTUAL.json" \
  --readonly-receipt-sha256 ab34c2f9634644af6a7aa863c9c9707d0f0fe99332709ec51bc5e44385266005 \
  --final-history-acceptance-name ROOT-PARALLEL-20261006-IDLE-HISTORY-ACCEPTANCE.json \
  --new-profile-context "$TASK_O/ROOT-PARALLEL-20261006-IDLE-PROFILE-CONTEXT.json" \
  --new-profile-context-sha256 "$TASK_PROFILE_SHA" \
  --new-current-acceptance "$TASK_O/ROOT-PARALLEL-20261006-IDLE-NEW-BUILD-ACCEPTANCE.json" \
  --new-current-acceptance-sha256 "$TASK_BUILD_ACCEPTANCE_SHA" \
  --fresh-memory-before "$TASK_O/ROOT-PARALLEL-20261006-IDLE-FRESH-BEFORE.json" \
  --fresh-memory-before-sha256 "$TASK_BEFORE_SHA" \
  --fresh-memory-after "$TASK_O/ROOT-PARALLEL-20261006-IDLE-FRESH-AFTER.json" \
  --fresh-memory-after-sha256 "$TASK_AFTER_SHA" \
  --new-evidence-directory "$TASK_O/idle-real-fixed6-20261006" \
  --output-directory "$TASK_O/idle-root-drafts-20261006" \
  --final-context-name ROOT-PARALLEL-20261006-IDLE-CONTEXT.json \
  --final-migration-proof-name ROOT-PARALLEL-20261006-IDLE-PROOF.json \
  --final-root-authorization-name ROOT-PARALLEL-20261006-IDLE-AUTH.json
```

Helper 只读全部输入，只写四件 `draft-unapproved` JSON：context、proof、history
acceptance、finalization instructions。它不保存原 Queue、不签授权、不执行任何生产操作。
Schema 示例及精确字段在 DRAFT 文件中，不需要 Root 猜字段。

Root 明确批准 append-only 观察范围后按次序终结：
1. 独立核对原 archive/实际 inspect/旧 context/native base/历史，设置 history decision
   accepted，保存 0600；将其 rawSHA 同时填入 proof/context descriptor。
2. proof decision approved；issued/expires 使用当前 UTC 整秒及有界期限，保存 0600。
3. context.idle_replacement.approval_sha256 = proof rawSHA。
4. idle parent 语义 SHA = `sha({schema_version:'paishu/postbuild-idle-parent-v1',
   **context.idle_replacement})`，填入 context.idle_replacement_parent_sha256。
5. 独立新 Root AUTH 沿现有 AUTH_SCHEMA，context_sha256 使用 context 去掉
   authorization_sha256 后的语义 SHA；保存 AUTH 0600，把 rawSHA 回填 context。
6. 保存 final context 0600，并作为 CLI 的独立 caller rawSHA。

```bash
python3 -B "$TASK_ROOT/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/postbuild_resume_cli.py" \
  idle-replace \
  --root-context "$TASK_O/ROOT-PARALLEL-20261006-IDLE-CONTEXT.json" \
  --root-context-sha256 "$TASK_FINAL_CONTEXT_SHA" \
  --expected-revision 210 \
  --expected-queue-sha256 d0f0dfc43a2f65118b3ac36c386aa41b2ccdc116e502de60e345c5b4ab49f652
```

成功后针对每次最新 Queue CAS，串行执行固定六门，使用 final context 及实际 Root
caller environment。原 R210 完整 parent/failed2/old success6 不写回；新门不得继承成功。

观察范围只允许 `extensions/skysight/resources/` 内新增 regular file。每次完整 SHA
inventory/raw diff 继续读取和记录；已观察的新文件也经 command checkpoint 固定，
再修改/删除将失败。任何其他新增、已有条目 mode/size/kind/hash 改动、Portable 改动
均拒绝；缺少显式 policy 时仍为原完整严格 guard。

scope_engine_handover SHA ca10...保持；profile-module 两处 literal 各自绑定新 profile。
历史链最多8层且拒循环，只有0 attempt/no lease可替换，不支持任意失败/成功阶段重写。
Host memory excluded；raw_memory_parity=false、memory_settlement_accepted=false、
actor=unknown、global_accepted=false。Root 最后根据真正生产六门报告 scoped 结果。

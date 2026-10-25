---
schema_version: paishu-memory/reviewed-rollout-candidate-v1
candidate_id: reviewed-rollout-01a022b8-9425-7bc0-b9aa-915746451807
thread_id: 01a022b8-9425-7bc0-b9aa-915746451807
created_at: 2026-08-22T15:39:46+08:00
updated_at: 2026-08-22T15:39:46+08:00
last_verified_at: 2026-08-22T15:39:46+08:00
source_hash: sha256:84d2468dcc41924786dbbb0b122024af965600e54dbf67b8d31e896d08954bd4
source_authority: live-intake-not-authority
authority_scope: portable-candidate
freshness_status: intake-candidate
supersedes: none
superseded_by: none
content_class: redacted-rollout-summary
raw_live_copy: false
mutation_authority: false
---

# PAISHU V6.0.4 Memory 根因修复、同会话融合与发布闭环

## Scope and outcome

该次工作在 `GLOBAL_CONTROL_PLANE / CEO_SCOPE_V1 / REMEDIATE` 下完成 G01–G15 证据审查、Memory 自动生成根因修复、Portable/Live Memory 和 Current 的受控闭环。该记录是可复用治理摘要，不授权重放历史命令、旧 Queue、旧 approval 或旧 prehash。

## Reusable decisions

- Canonical Portable 是唯一 Runtime 与 Memory 源权威；Live 是执行镜像；Current 是交付衍生物。
- Memory parity 必须先于 Current build；package freshness、checksum、restore 与 full release 又必须在 rebuilt Current 上重新验证。
- Codex 内置 `memory_stage1` / `memory_consolidate_global` 被证实是漂移写入源。受控配置语义为 `generate_memories=false`、`use_memories=true`：停止自动生成，保留读取。
- Queue、authorization、Finding snapshot 或 prehash 一旦因 host settlement 或 source-byte drift 过期，必须建立 fresh lineage；不能因为目标相同而复用。
- 同一 session ID、相似文件名或时间戳只产生复核候选。融合只发生在受治理 aggregate/index 层，raw rollout summaries 保持不可改写。
- 同会话 overlap 采用 verified `updated_at` 选择 current primary，同时保留旧版本独有事实、引用和 append-only invalidation/supersession 关系。
- Required G10 审计必须区分服务不可用与沙箱无权访问；任何 token 不得输出、持久化或发送外部。

## Evidence boundaries

- 历史结果曾达到 Skills 333/333、Custom Agents 16/16、Agent Skills 11/11、Memory 317/317，以及 V6.0.4 release gate 通过；这些数量和 hash 都是时间特定证据，后续必须 fresh revalidate。
- 历史 Current ZIP hash、Queue receipt、localhost 状态和 package checksum 不能证明当前 release green。
- 旧 evidence 通过 append-only invalidation/replacement 退出当前有效集合，不等于物理删除。
- Closeout proposal 的 `mutation_authority=false` 不等于 Portable/Live Memory 已再次写入。

## Fail-closed lessons

- 不完整 Queue supersede、目标拼写漂移、旧 authorization 和静默长时验证都必须失败关闭并重新绑定。
- Handler-null inspection/aggregate 任务不能用任意 shell 命令伪装完成。
- 单项 checksum、静态发现或 Queue receipt 不得表述为完整 release closure。

## Current reuse route

未来复用时先 fresh STATUS/AUDIT，冻结完整 difference allowlist、source hash、target prehash、plan digest、A1/A2 和平台权限；完成 Portable-first promotion、Live parity、fresh-session discovery、Memory settlement、Current rebuild 及全部 release gates 后才能 closeout。

<!-- PAISHU_META updated_at=2026-08-22T15:39:46+08:00 last_verified_at=2026-08-22T15:39:46+08:00 authority_scope=portable-candidate source_hash=sha256:84d2468dcc41924786dbbb0b122024af965600e54dbf67b8d31e896d08954bd4 freshness_status=intake-candidate supersedes=none -->

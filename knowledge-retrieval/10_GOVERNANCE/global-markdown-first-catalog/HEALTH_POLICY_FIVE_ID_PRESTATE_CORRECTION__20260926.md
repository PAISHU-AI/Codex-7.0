# 五份健康政策修订计划的前态指纹勘误

- 核对时间：2026-09-26 10:51（Asia/Shanghai）；负责人：PAISHU。
- 性质：`PLAN_CORRECTION`；`mutation_authority=false`。保留原计划原字节，不把本勘误伪称为已经取得的 A1 授权或正式执行收据。
- 被勘误计划：[五 ID 修订就绪审查](HEALTH_POLICY_FIVE_ID_REVISION_READINESS__20260926.md)，其当前真实 SHA-256 为 `4a94c10239598e141b46d488b58e57366b6c4a0c5cf32844686808e582996a4f`。

## 唯一勘误项

原计划第三节“全局 `SOURCE_INDEX.md`”一行将 SHA-256 写成 `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c22588c1240a1e`；该字符串少了中部一个 `c8`，**不是文件实际 SHA-256**。

当前对 `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/SOURCE_INDEX.md` 真实字节重算得到 `sha256:f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e`。r08 台账 JSON 的 `source_inputs_sha256` 对同一路径也记录这个完整值；该文件的本机修改时间为 2026-09-25 20:19:49 +08:00，早于原计划 2026-09-26 09:48:46 +08:00 的修改时间。其余 12 项计划前态路径和实际 SHA 逐项一致。故本次属于**原计划抄录错误**，没有凭这项差异认定 SOURCE_INDEX 在本轮发生了内容漂移；修改时间只是辅助证据，真实字节与 r08 记录才是主要依据。

## 对正式事务的影响

原计划第三节这一行不能单独作为可信前态。任何五 ID 正式切换计划、备份清单与 A1 绑定必须同时引用原计划和本勘误，并采用上述完整真实 SHA；若执行时实际字节或其余任何前态漂移，重新冻结目标和计划，不自动放行。五份候选来源引用、五份候选 MD、旧登记 SOURCE、正式 KB、四索引、根标记、r08 和向量在本勘误中均未修改。

下一步仅运行只读批量预检，核对候选 10 文件真实 SHA、五份旧 MD/SOURCE、13 项前态、目标空位和来源号碰撞。预检通过也不等于 PAISHU 已核准整篇报告适用性、来源再利用权利、工作区外备份、平台权限或正式 A1 授权。

<!-- PAISHU_META created_at=2026-09-26T10:51:09+08:00 updated_at=2026-09-26T10:51:09+08:00 last_verified_at=2026-09-26T10:51:09+08:00 authority_scope=project-governance-plan-correction source_hash=sha256:4a94c10239598e141b46d488b58e57366b6c4a0c5cf32844686808e582996a4f freshness_status=current supersedes=none superseded_by=none -->

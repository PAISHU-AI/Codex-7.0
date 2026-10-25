# HEALTH8 本地索引错误核验日期：六格限定修复回执

- 知识负责人：PAISHU；业务日：2026-09-28；修复对象仅为 `health-industry-reports-2026/20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md` 的 6 个 `last_verified_at` 单元格。依据为 [HEALTH8 集成审查](HEALTH8_PDF_VERSION_INTEGRATED__20260928.md) 与 6 份现行正式 MD 的 `last_verified_at=null`；这些来源日期不能冒充负责人核验回执。
- 目标文件前态真实 SHA-256：`ba2fd3250be1bca667d8abd437f201e18abba96bcd6e31049ca1d2701856648c`；后态真实 SHA-256：`1ec33a3e787e79484a52f6f7db20d9e7daf004ff52f06a3a49aa444498d7615e`。对后态仅将 6 格恢复到各自旧日期所得字节，实算哈希恰等于前态，证明除这 6 格外没有其他字节变化。

| 完整 knowledge_id | 原索引的错误 `last_verified_at` | 修正后 |
| --- | --- | --- |
| `KB-71-HEALTH-REPORT-DF9B7602C349` | 2017-12-04 | null |
| `KB-71-HEALTH-REPORT-52E9AECF754E` | 2017-11-16 | null |
| `KB-71-HEALTH-REPORT-D2FCDB5630B4` | 2021-10-29 | null |
| `KB-71-HEALTH-REPORT-4798E4272FF3` | 2021-10-29 | null |
| `KB-71-HEALTH-REPORT-E6FF4F7B77EF` | 2021-10-29 | null |
| `KB-71-HEALTH-REPORT-7CA415CC1CD4` | 2018-05-24 | null |

这只是纠正索引中的**假核验日期**，不是声称今日已完成来源与现时适用性核验。正式 MD、登记 SOURCE、全局索引、r09、状态、访问级别、数据库、向量、Provider、Portable、Live 和 Current 未因本次修改而改变。原 30 格 Finding 剩余 24 格：本地 `review_due_at` 8 格排期依据未裁；本地及全局 `VERSION_INDEX.updated_at` 各 8 格需要统一派生目录与 r09 输入哈希的事务，未在此修复。

<!-- PAISHU_META created_at=2026-09-28 updated_at=2026-09-28 last_verified_at=2026-09-28 authority_scope=project-governance-evidence source_hash=sha256:cf3b27309d0da6a86a0e8be99de23c0798cdb7bae50855bc4b8db6c590f82fb6 freshness_status=current supersedes=none superseded_by=none -->

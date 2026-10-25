# HEALTH8 日期索引现时复核：16 格旧 Finding 已消除，8 格待裁

- 核查日：2026-09-29（Asia/Shanghai）；知识库唯一负责人：PAISHU；`mutation_authority=false`。本页只复核 8 个 `review_health_pdf_mismatch` 完整 ID 的正式 MD 与两级派生索引，不复核 PDF 正文、权利或现时业务命题。
- 现时输入真 SHA-256：全库 r24 JSON `c8fbbc163f9b8ed32472d502d161bca86a7a3f85493ce11987f12fd8b301bf70`；review 队列 r09 JSON `0f479ba506fe7c2ff6457dd40d941ba52f6afcf4e8a9a81d45749efbeb4edd5a`。8/8 当前正式 MD 路径与实算 SHA 均与这两份现行台账一致。
- 当前索引真 SHA-256：本地 `KNOWLEDGE_INDEX.md` `6194f90a1f68745684bf64b80e5eac8448f5e29291dd7d8d45f64910105f3d06`；全局 `KNOWLEDGE_INDEX.md` `962e27163bb6303174b37111026b292e26a1382291150fc8289fbaa35674b431`；本地 `VERSION_INDEX.md` `01fd02c1eba1a924f72133963aabbdd3d0af5b1c51ead64d7cc0717c6a0a98b3`；全局 `VERSION_INDEX.md` `4abcfe68c3e90f4a8b9e9a82959fc7432243afabb80180823c857c5507a9ab8a`。本地索引在 `health-industry-reports-2026/20_治理索引_GOVERNANCE/`，全局索引在本页父目录。

| 完整 knowledge_id | 本地 KNOWLEDGE_INDEX 行 | 当前 MD / 全局索引复核日 | 本地索引复核日 | 当前 VERSION_INDEX updated_at；本地/全局行 |
| --- | ---: | --- | --- | --- |
| `KB-71-HEALTH-REPORT-4798E4272FF3` | 363 | 2026-09-17 | 2026-09-22 | 2026-09-22；547/411 |
| `KB-71-HEALTH-REPORT-52E9AECF754E` | 24 | 2026-09-17 | 2026-09-22 | 2026-09-22；33/444 |
| `KB-71-HEALTH-REPORT-55300EC7432F` | 240 | 2026-09-17 | 2026-09-22 | 2026-09-28；374/456 |
| `KB-71-HEALTH-REPORT-74E0B9706D57` | 241 | 2026-09-17 | 2026-09-22 | 2026-09-22；375/552 |
| `KB-71-HEALTH-REPORT-7CA415CC1CD4` | 438 | 2026-09-17 | 2026-09-22 | 2026-09-22；667/591 |
| `KB-71-HEALTH-REPORT-D2FCDB5630B4` | 362 | 2026-09-17 | 2026-09-22 | 2026-09-22；546/908 |
| `KB-71-HEALTH-REPORT-DF9B7602C349` | 23 | 2026-09-17 | 2026-09-22 | 2026-09-22；32/952 |
| `KB-71-HEALTH-REPORT-E6FF4F7B77EF` | 364 | 2026-09-17 | 2026-09-22 | 2026-09-22；548/970 |

## 现时判断

1. [旧六格修复回执](../HEALTH8_FALSE_VERIFICATION_DATE_INDEX_REPAIR__20260928.md)记录的另 6 个假 `last_verified_at` 已恢复为 `null`；本批 8 个正式 MD 与本地知识索引仍均为 `last_verified_at=null`。这不是负责人完成有效性核验。
2. 旧回执另记本地/全局 `VERSION_INDEX.updated_at` 各 8 格差异。以现行文件逐 ID 重查，**16/16 已消除、当前待修改集合为 0/16**：7 项当前 v1.0 的正式 MD 与两级 V 行均为 `2026-09-22`；`55300…` 当前 v1.1 三处均为 `2026-09-28`，其历史 v1.0 三处均为 `2026-09-22`。不能按旧报告的 SHA 或行号重复“修复”当前正确的版本索引。
3. 本地 `KNOWLEDGE_INDEX.review_due_at` 的 8 格仍与正式 MD/全局索引不同。差异可以定位，但 `2026-09-17` 与 `2026-09-22` 哪一天是 PAISHU 批准的下次复核日，现有证据没有裁定；`updated_at` 或新增官方 PDF 的登记日不能代替复核排期。**无需负责人日期裁定即可安全改写的集合为 0/8**，继续保留原状并标待裁，不擅自刷新正式 MD、索引或 `last_verified_at`。

这页纠正的是旧 Finding 的**当前状态**，不改写旧审计历史。8 项仍为 `review/internal/hold`；历史 PDF 同版、整文权利、隐私和当前适用性均未因索引日期一致而放行。此次未读带第三方插页风险的正文，未修改正式知识、SOURCE、四索引、状态、密级、数据库、向量、Provider、Portable、Live 或 Current。

<!-- PAISHU_META created_at=2026-09-29T22:01:45+08:00 updated_at=2026-09-29T22:01:45+08:00 last_verified_at=2026-09-29T22:01:45+08:00 authority_scope=project-governance-evidence source_hash=sha256:c8fbbc163f9b8ed32472d502d161bca86a7a3f85493ce11987f12fd8b301bf70 freshness_status=partial supersedes=none superseded_by=none -->

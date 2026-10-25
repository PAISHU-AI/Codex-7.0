# 健康行业 18 ID 一方来源核验批次 · 协同边界

- 业务日：2026-09-26（Asia/Shanghai）；知识库负责人：PAISHU。
- 基线：`FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` 当前真实 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。修正后本批 18/18 均为其 `review_health_pdf_missing` 当前项；与已完成的专项单项来源报告、29 个逐项政策/业务目标、四份养老版次和 13 份近期健康报告一方审计 ID 不重叠。
- 模式：只读证据核验；仅三个互斥分组报告及一份集成验收可新建在本治理目录。`mutation_authority=false`；**不**修改正式 MD、登记 SOURCE、四索引、根标记、r08、数据库、向量、访问级别、Portable、Live、Current；不下载原 PDF 冒充历史原件。
- 单一执行主责：既有 `paishu-cio-agent` 知识治理 Primary；其原 A/B/C 子任务可复用但必须重新绑定本页精确 ID 和分组写入路径。Root 只做最终验收与全局控制页更新，不与分组争写。

## 固定分组与当前 MD 指纹

以下 SHA 均从 r08 当前行提取；执行者要重新计算当前文件真实 SHA 并核对，不能只抄表。

| 组 | knowledge_id 后缀 | r08 当前 MD SHA-256 |
| --- | --- | --- |
| A | `016939282A96` | `855ff8894749021c6f4c6514e2f0741c1ded1271f297edffb9aba4b1302c84bc` |
| A | `17176CC5AAD6` | `846418d95092c0b6788767c4d50ec7fa90f09a787c7d9dd9f0ce3ee0a54c331b` |
| A | `18A7221A0DFF` | `bc24a65256b81c98445478fabac89210e8c5d584338e28194a570ae0331e71e0` |
| A | `0870C58C6512` | `5f31ebb22bf28f66eabae326ad06186d935882ab2d32eae6b38a9ab770ec339e` |
| A | `0D59D4EF72CA` | `1fd428017faa12fe292651e5bb93ccf08532af852f146225a62f24a138e15392` |
| A | `0FFA94E26288` | `42c5fdc8928d5691ca69382ec5d5319b6c925971850df555a2b8b09da1400714` |
| B | `0C140EAD54BF` | `2945d6b54c981481219db957ef2684fd358deabf084eea3afaad5178572d71b9` |
| B | `0C58B0738FF9` | `ee98f26802026a3631288527032acb7b8f0b2da4bfaca8a7217ad6a002095afa` |
| B | `1E2CE583D6AC` | `d917c3535c1a8244e0c546a56d949d3426c32dfa91171d6817f089f210898cc7` |
| B | `141E0EA82D50` | `cd92d9f543116299cfdb9545c779ddc2fa1d4a64e082b7a046771e8a1e67c659` |
| B | `04E31FC3D018` | `bdcd1b5833660369f59373f739678cf27d7dc17a036fc9c6913b5e90c7d108a1` |
| B | `08E6F14445FE` | `85aaac20b2335512f0e17d4096efc670a03f6c5486f5b50c4d8e8a4d273a5e08` |
| C | `00AF1CA81040` | `0346eba00fc0fa66ea67287ff35a62f6cb568a2a25c12e3ffbc6229f1b46a052` |
| C | `0245ECC43677` | `6572bae5fc1d080d0e88c15f2b898ca89aac3d4e161312b4c939d9cdd1918072` |
| C | `09B9C3E46366` | `a06651d33a449d6086121c366d98845c95d18bd91fd059248254bd7d239d9ac9` |
| C | `09EB5E525EFB` | `b7d402e62bff9cd7e32c4e336741cfa79e24ce5da6486241ae9f1106079a4ba8` |
| C | `1B2CDA94C4AA` | `362f2c605bdd4407eb5a6b8b66e3b3b9c5756501c0fae40af65a7e444423a66a` |
| C | `15801DD886CE` | `6c30257d0a11e95ed6969e7794c440636a4213409ba2047099e5d49c3387b8d0` |

## 派发前去重勘误

初稿曾列入 `02B5484048DA`、`0B7AE5DE49C3`、`0BE5052A9B5F`、`08BCCBECF95A`。CIO 主责在**派发前**指出其中两项已审；Root 扩展扫描专项报告后确认这四项分别已见于 Batch42、Batch41、phase7 `OFFICIAL_SOURCE_RECOVERY_BATCH01`、Batch42。第一次替换时误选 `0BC1709E8F3A`，进一步扫描发现它也已在 `HEALTH_TARGETS_17_A__20260926.md` 单项审过；另确认初稿 `047A28960710` 已在 phase7 `FIRST_PARTY_TEXT_CANDIDATES_BATCH05.md` 核过第一方版本。继续将 `073BC7E2B200`、`08BDA99F78EA`、`190CF04603B9` 从执行表撤出：它们虽非同一类一方审计，但已分别出现在标题/水印专项或代表信号审阅，按“已处理 ID 不重复”的保守边界避开。九个曾入草稿的号位均未被子任务实际处理。

最终替入 A 组 `016939282A96`、`17176CC5AAD6`、`18A7221A0DFF`、`0D59D4EF72CA`、`0FFA94E26288`，B 组 `0C140EAD54BF`、`08E6F14445FE`，C 组 `1B2CDA94C4AA`；其它项保留。本执行表的 18 个后缀在剔除全局索引、r08、机器队列、审阅批次模板及本简报后，对治理目录其它实质报告作全文精确后缀扫描，均无命中；执行者仍应在写报告前复核，不能把搜索阴性当成历史绝对不存在。三组各 6 项、共 18 个唯一 ID。

## 分组交付与验收

- A 组仅写 `HEALTH_WAVE18_A_FIRST_PARTY_AUDIT__20260926.md`；B 组仅写 `HEALTH_WAVE18_B_FIRST_PARTY_AUDIT__20260926.md`；C 组仅写 `HEALTH_WAVE18_C_FIRST_PARTY_AUDIT__20260926.md`。报告各有 6 个且仅 6 个精确 ID。
- 每 ID 分开记录当前 MD 与已登记 SOURCE 的**真实字节 SHA**、历史 PDF 是否现存、旧报告可见出版身份/时间、能实际读取的一方新来源及其版本、一个改变使用结论的代表主张、`supported/partial/misleading/insufficient` 等窄判定、再用/敏感边界、仍待核内容。网页搜索摘要仅作线索，未读原文标 `not_read`；官方新版不自动等于旧 PDF。
- 旧报告的预测、政策目标和后验实际严格区分。无一方材料或访问受限时诚实 `insufficient/hold`，不补造年份、页数、哈希、权限或整文 active。不要为追求 6/6 `supported` 扩大结论。
- Primary 验收三个报告 ID 并集恰 18、交集 0、当前 MD/SOURCE 哈希、官方链接与范围、报告文件真 SHA，写唯一 `HEALTH_WAVE18_ACCEPTANCE__20260926.md`。Root 再抽查、跑 Markdown-first 和在线 G10；报告只作治理证据，18 份仍 `review/internal`，`last_verified_at=null`。
- 任一 ID 出现原件缺失、网页不可读、权利不明或主张错配，仍可完成**有界风险处置**，但不能称整篇有效、可正式激活或可发向量。

<!-- PAISHU_META created_at=2026-09-26T11:14:43+08:00 updated_at=2026-09-26T11:20:21+08:00 last_verified_at=2026-09-26T11:20:21+08:00 authority_scope=project-governance-coordination source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->

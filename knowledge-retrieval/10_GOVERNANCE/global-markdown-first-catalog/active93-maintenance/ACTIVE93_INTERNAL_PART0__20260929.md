# ACTIVE93 internal 偶数位结构与来源字节审计（Part 0）

- 审计日期：2026-09-29（Asia/Shanghai）
- 责任边界：CIO / Knowledge Base Architect，`mutation_authority=false`；本报告是只读证据，不是正式知识状态或当前适用性的复核批准。
- 输入：`FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json`，SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；当前正式 internal 向量审计清单 `knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json`，SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。
- 精确选择：r22 中 `status=active` 且 `access_tier=internal` 的 80 个完整 `knowledge_id`，按 ID 字典序排序，取 0-based 偶数位（`i % 2 == 0`），本报告恰好 40 项。其余 40 项由独立 Part 1 核对；本报告不读取 confidential 正文。

## 验收摘要

| 项目 | 结果 |
| --- | --- |
| 目标 ID | 40/40 已检查，0 重复；40 份现行 MD 的真实 SHA-256 均等于 r22 锁定值 |
| 元数据 | 40/40 的 `knowledge_id`、`id`、`owner=PAISHU`、`status=active`、`access_tier=internal` 和 `source_ids` 与 r22 一致 |
| 四索引 | 88 个唯一索引文件（22 个资产目录 × 四索引），对应 KNOWLEDGE、SOURCE、VERSION、TAG 关联与现行文件均吻合 |
| SOURCE | 91 个唯一已登记来源路径，逐文件读取真实字节计算 SHA-256，均等于 SOURCE_INDEX；未改名、覆盖或删除 |
| 正式向量清单 | 40/40 具有唯一行，`knowledge_id`、`external_id`、现行相对路径、文档哈希、active/internal 均吻合 |
| 日期边界 | 0 项 `review_due_at` 早于 2026-09-29；0 项明示 `effective_until` 已过。复核日不是失效日 |
| 明确不验收 | 未重新判断正文主张、来源权利、当前适用性、真实数据库/向量服务响应或外部 Provider；未刷新 `last_verified_at` |

索引文件路径与真实 SHA-256 的去重有序列表摘要：`sha256:644a51b22e1e561693893c9d83753ec895547ea009f006cc3042075ad57fcbae`。SOURCE 路径与真实 SHA-256 的去重有序列表摘要：`sha256:ee71d6c5f999e04ba3fb10c12c44224cb02d0d8b1d5ca3e9f3a47de417f28f14`。摘要算法：对各 `(知识根相对路径, SHA-256)` 配对去重、排序，JSON UTF-8（`ensure_ascii=false`, 无多余空格）后取 SHA-256。此摘要用于绑定审计输入，不能替代各 SOURCE_INDEX 行的真实哈希。

## 逐 ID 结果

| 0-based 位次 | 完整 knowledge_id | SOURCE 数 | review_due_at | effective_until | 对账 |
| ---: | --- | ---: | --- | --- | --- |
| 0 | KB-11-PAISHU-PERSONAL-IP-IP-COMMERCIAL-LOOP-9D1DEC2714F3 | 2 | 2026-12-21 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 2 | KB-11-PAISHU-PERSONAL-IP-RETRIEVAL-CARDS-34D06A94A82F | 2 | 2026-12-21 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 4 | KB-21-ACQUISITION-COPY-SCRIPT-COMPLETE-DOC-C102A68DC9B6 | 1 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 6 | KB-25-CLIENT-MATERIALS-INTAKE-CHECKLIST-SCHEMA-DE9060083FBF | 3 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 8 | KB-51-AI-MONETIZATION-MINIMUM-LOOP-01-CORE-CONCEPTS-FC4DDF6A0266 | 30 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 10 | KB-51-AI-MONETIZATION-MINIMUM-LOOP-04-CONTENT-SALES-DIALOGUE-C37140100349 | 30 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 12 | KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-02-ELEMENTS-AND-INDUSTRY-EXAMPLES-8A40283E3448 | 1 | 2027-03-24 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 14 | KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-01-WORKBENCH-METHOD-25C7F0690F68 | 12 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 16 | KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-01-NESTED-LIFECYCLE-MODEL-D39D8DEF5A0B | 1 | 2026-12-20 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 18 | KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-03-INDUSTRY-AND-VALUE-CHAIN-LIFECYCLE-54481D91FB5D | 1 | 2026-12-20 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 20 | KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-05-CHANNEL-BRAND-AND-CUSTOMER-LIFECYCLE-8ACA216F15E0 | 1 | 2026-12-21 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 22 | KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-07-INDUSTRIAL-CONVERGENCE-39C8DF8D9BE7 | 1 | 2026-12-20 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 24 | KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-09-SIGNALS-METRICS-AND-EVIDENCE-E069EC5F4CBF | 1 | 2026-12-20 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 26 | KB-51-ECOMMERCE-OPERATING-METHODOLOGY-00-FOUR-LAYER-TWELVE-LOOP-B2539B0CF40F | 1 | 2026-12-21 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 28 | KB-51-ECOMMERCE-OPERATING-METHODOLOGY-02-GROWTH-CONVERSION-METHODS-290CFF1165B9 | 1 | 2026-12-20 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 30 | KB-51-ECOMMERCE-OPERATING-METHODOLOGY-04-EXPERIMENT-REVIEW-SYSTEM-F7E88724E83D | 1 | 2026-12-21 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 32 | KB-51-ECOMMERCE-OPERATING-METHODOLOGY-06-LIFECYCLE-AND-PORTFOLIO-METHOD-0BBF2CC81654 | 1 | 2026-12-20 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 34 | KB-51-ECOMMERCE-OPERATING-SYSTEM-01-METRICS-DICTIONARY-4939977E543C | 1 | 2026-12-20 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 36 | KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-00-EXPERIENCE-CARD-SCHEMA-F64E6BFFADF4 | 1 | 2026-12-20 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 38 | KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-02-PRODUCT-FULFILLMENT-PATTERNS-8A7A6C26F746 | 1 | 2026-12-21 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 40 | KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-04-FAILURE-POSTMORTEM-TEMPLATE-9EB67BEBC38D | 1 | 2026-12-21 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 42 | KB-51-PAISHU-BUSINESS-METHODOLOGY-01-PHILOSOPHY-OPERATION-9E005BDB5DC9 | 9 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 44 | KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-ARCHITECTURE-470A359B9597 | 6 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 46 | KB-52-AI-CONTENT-ENGINEERING-COURSE-EXECUTION-PLAYBOOK-D60FAEE4BC54 | 6 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 48 | KB-52-AI-CONTENT-ENGINEERING-COURSE-KNOWLEDGE-MAP-278B745875F2 | 6 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 50 | KB-52-ECOMMERCE-SIMULATION-CASE-LIBRARY-CASE-LIBRARY-5335061A6696 | 1 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 52 | KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-ORIGINAL-STYLE-CORRECTED-PROMPT-38A6733423D7 | 1 | 2026-12-20 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 54 | KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-UNIFIED-MULTIMODAL-ARCHITECTURE-ANALYSIS-PROMPT-44935BB9D274 | 1 | 2026-12-20 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 56 | KB-65-AIGC-VISUAL-PRODUCTION-TROUBLESHOOTING-B8C8AAABA7B0 | 1 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 58 | KB-65-ECOMMERCE-SIX-BLADES-ECOMMERCE-SIX-BLADES-SPEC-40B4F9577FA6 | 2 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 60 | KB-65-ECOMMERCE-SIX-BLADES-SOURCE-ATTRIBUTION-AB50F3ADFBE1 | 2 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 62 | KB-71-ECOMMERCE-PLATFORM-MATRIX-00-PLATFORM-MATRIX-8C30F2DCC120 | 3 | 2026-10-21 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 64 | KB-71-ECOMMERCE-PLATFORM-MATRIX-02-PLATFORM-ROLE-SCORECARD-3CDEAAB232ED | 3 | 2026-10-21 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 66 | KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-01-TREND-MAP-B1BF3C531F67 | 3 | 2026-12-21 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 68 | KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-00-METHODOLOGY-MAP-5BCBEA376373 | 2 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 70 | KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-02-CODE-WORKFLOW-SOP-52758F7CE847 | 2 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 72 | KB-72-ZK-SKILLS-METHODS-20260809-06-TOOLS-INTEGRATION-BOUNDARIES-0FA6C4B0147D | 4 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 74 | KB-72-ZK-SKILLS-METHODS-20260809-09-SAFETY-BOUNDARIES-BF08A1C91491 | 4 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 76 | KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-COMPLIANCE-BOUNDARY-F16F22D2DDAE | 2 | 2026-10-21 | null | MD / 四索引 / SOURCE / manifest 一致 |
| 78 | KB-83-ZK-SKILLS-INTAKE-20260809-LICENSE-AND-RIGHTS-MATRIX-2EB533286B68 | 4 | 2027-03-23 | null | MD / 四索引 / SOURCE / manifest 一致 |

## 例外与使用限制

- 精确不一致 ID：无。
- SOURCE 缺失、无法计算哈希或访问级别差异：无（仅本 40 项、按已登记来源路径核对）。
- `review_due_at` 是下次约定复核日；即便未来超过，也只提示待复核，不直接判已失效。`effective_until` 或正式撤销才可支持明确失效结论。
- 日期检查仅比较元数据与本机业务日期；来源与当前适用性没有在本报告重新做语义审查。已存在的 active 状态并非由本报告重新授予。
- 报告不修改正式 MD、SOURCE、四索引、数据库、向量、集合、Provider、Portable、Live 或 Current。


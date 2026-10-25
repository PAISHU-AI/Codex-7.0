# 13 项 confidential active 本机维护核验

- 任务身份：`A93-C13`；审计日期：2026-09-29（Asia/Shanghai）；Owner：PAISHU；执行边界：只读核验、本文件新增，`mutation_authority=false`。
- 冻结前态：`FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` 的真实 SHA-256 为 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`。取其中 `status=active` 且 `access_tier=confidential` 的完整 `knowledge_id`，升序共 13 个。本文件没有读取 confidential 正文；只读取正式 MD YAML 前言、索引和登记 SOURCE 的文件字节以计算哈希，未解析 SOURCE 内容。
- 正式 internal 发布清单：`knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json`，真实 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`，80 个 internal ID。下列 13 个 ID 与清单交集为 **0**；这只证明清单排除，不替代数据库在线对账。
- 四大全局索引本机真实 SHA-256：`KNOWLEDGE_INDEX.md`=`77e96aa9ae70510363a38c0beff2d5460ae2b32e89ae7ff79f7f1792f42a2176`；`SOURCE_INDEX.md`=`f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e`；`VERSION_INDEX.md`=`e7c9f166ac4a066787151d14060e25a9da4a7042339fb125c9a2763133e5d5be`；`TAG_INDEX.md`=`11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f`。

## 逐 ID 结果

以下“通过”是结构和登记字节一致，不是整文事实、权利或当前适用性复核。每个 ID 的正式路径和完整 MD 指纹由所绑定 r22 同名记录给出；本批逐一重算，与 r22 相等。`S` 是该 ID 所引用登记 SOURCE 数；每条均在全局与资产局部 `SOURCE_INDEX` 精确定位，原文件真实 SHA-256 与索引一致且访问级别为 confidential。`K/V/T` 表示全局与局部知识、当前版本、标签映射均有对应记录，其中全局标签逐个对照前言集合。

| # | 完整 knowledge_id | MD/r22 | S 真哈希及密级 | K/V/T | internal 清单 | review_due_at |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `KB-21-AIGC-TRAINING-PROMOTION-WRITING-CASE-AIGC-TRAINING-PROMOTION-CASE-33F5D85D6ED7` | 通过 | 2/2 | 通过 | 排除 | 2027-03-23 |
| 2 | `KB-51-AI-PROJECT-PROPOSAL-REVIEW-SOP` | 通过 | 2/2 | 通过 | 排除 | 2027-03-23 |
| 3 | `KB-53-ONLINE-COURSE-ENROLLMENT-ASSISTANT-OPS-SOP-ONLINE-COURSE-ENROLLMENT-ASSISTANT-OPS-SOP-9A3CFBC8D1FA` | 通过 | 2/2 | 通过 | 排除 | 2027-03-23 |
| 4 | `KB-61-VIDEO-GENERATION-PROMPT-DIRECTOR-FRAMEWORK-RAG-CARDS-DF1013F5232F` | 通过 | 2/2 | 通过 | 排除 | 2027-03-23 |
| 5 | `KB-65-AGENT-PROMPT-INTAKE-SOP` | 通过 | 1/1 | 通过 | 排除 | 2027-03-23 |
| 6 | `KB-65-CONTENT-PROMPT-FRAMEWORK-GENERALIZATION-SOP-CONTENT-PROMPT-FRAMEWORK-GENERALIZATION-E2C9C037F948` | 通过 | 1/1 | 通过 | 排除 | 2027-03-23 |
| 7 | `KB-82-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-REVIEW-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-7707DD890117` | 通过 | 1/1 | 通过 | 排除 | 2027-03-23 |
| 8 | `KB-82-LEGAL-TENDER-AND-CONTRACT-PROMPT-BOUNDARY-REVIEW-LEGAL-TENDER-CONTRACT-PROMPT-BOUNDARY-B4A8B87DD563` | 通过 | 1/1 | 通过 | 排除 | 2027-03-23 |
| 9 | `KB-84-AI-SKILLS-PUBLIC-NARRATIVE-REVIEW-AI-SKILLS-PUBLIC-NARRATIVE-REVIEW-76E945017705` | 通过 | 1/1 | 通过 | 排除 | 2027-03-23 |
| 10 | `KB-93-AGENT-AND-SKILL-PROMPT-GOVERNANCE-REVIEW-AGENT-AND-SKILL-PROMPT-GOVERNANCE-REVIEW-E4CBE12313D1` | 通过 | 1/1 | 通过 | 排除 | 2027-03-23 |
| 11 | `KB-93-AUDIO-MUSIC-PERFORMANCE-PROMPT-REVIEW-AUDIO-MUSIC-PERFORMANCE-PROMPT-REVIEW-3CD5E8B2884F` | 通过 | 1/1 | 通过 | 排除 | 2027-03-24 |
| 12 | `KB-93-PROMPT-OPTIMIZATION-METHODOLOGY-REVIEW-PROMPT-OPTIMIZATION-METHODOLOGY-REVIEW-895DAB1E14BC` | 通过 | 1/1 | 通过 | 排除 | 2027-03-23 |
| 13 | `KB-93-SKILL-FACTORY-LIFECYCLE-REVIEW-SKILL-FACTORY-LIFECYCLE-F66A73208A3D` | 通过 | 2/2 | 通过 | 排除 | 2027-03-23 |

## 日期与行动边界

- 13/13 前言均为 `owner=PAISHU`、`status=active`、`access_tier=confidential`，`source_ids` 与 r22 同序一致；`generated_at=2026-09-17`。12 项 `updated_at=last_verified_at=2026-09-23`，1 项（#11）为 2026-09-24。`source_date` 2 项有日期（#4 为 2026-02-10，#9 为 2026-02-22），其余 11 项为 null；不补造原件日期。
- 按 2026-09-29，本批 `review_due_at` 已过 **0**、到期当日 **0**；`effective_until` 有值 **0**、明确已过 **0**。即使复核日将来超过，也只能先标待复核，不能自动宣布失效。
- 来源路径缺失、真实哈希冲突、登记访问级别冲突、索引当前项缺失、internal 清单误收均为 **0**。这些结论只针对本次可见现行文件/清单，不能证明未来同样如此。
- 动态高风险主张的今天适用性、整文隐私、权利与负责人实质性复核未在本批评估；需要针对具体 ID 与主张另立一方来源核验，不能因为前言日期齐全便刷新 `last_verified_at` 或重新发布。
- 本批未修改正式知识、SOURCE、四索引、status、last_verified_at、访问级别、向量、数据库、集合、Provider、Portable、Live、Current；未删除或外送 confidential 内容。

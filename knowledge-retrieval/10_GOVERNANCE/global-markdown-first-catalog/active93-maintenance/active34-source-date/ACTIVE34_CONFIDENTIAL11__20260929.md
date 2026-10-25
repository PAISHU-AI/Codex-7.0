# ACTIVE34：11 项 confidential 现行知识的来源日期本机核验

- 审核日：2026-09-29（Asia/Shanghai）；负责人：PAISHU；执行者：CIO 知识治理；`mutation_authority=false`。
- 本批只核 `FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` 中 `active/confidential` 且现行 MD 前言 `source_date: null` 的 11 个完整 ID。r22 真 SHA-256：`1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；11 ID 升序、逐行加换行符的集合 SHA-256：`74aaf167bbb843ae81c8544c770e984d2ab7b82768d962972016269605a9f8dd`。
- 检查了现行 MD 前言、资产局部与全局 `SOURCE_INDEX`、登记 SOURCE 引用页/提取包引用页、原始导出 ZIP 的顶层会话元数据。未读、复制、联网发送会话消息正文、附件、工具输出或 confidential 正式知识正文。下文仅保留非正文的 ID、路径、指纹和日期类型。
- `source_date` 在此指来源自身明示、可归于被整理知识对应文献/版本的成文或出版日期。会话 `created_at`/`updated_at` 是平台事件时间；SOURCE 批次的 `registered_at=2026-09-17`、正式 MD 的 `generated_at=2026-09-17`、导出批次名 `20260727` 也不是文献日期。不得从其中任取一日填入 `source_date`。

## 源头与对账范围

11 份现行 MD 真 SHA-256 全部等于 r22 同 ID 指纹；其 `status=active`、`access_tier=confidential`、`owner=PAISHU`、`source_date=null` 与前态一致。11 项共 15 条来源引用，局部与全局 `SOURCE_INDEX` 均精确一行，登记路径存在，真实 SHA-256 与两级登记一致且 tier 为 `confidential`。没有更改任一 MD 或 SOURCE 字节。

这些登记 SOURCE 是每个资产 `00_知识源文件_SOURCE/SRC-20260917-001/` 中的 `source-reference.md` 或 `extraction-pack-reference.md`，并非原始聊天 ZIP 本身。引用页所指的原包 `knowledge-retrieval/00_INBOX/ai-export-20260727/source/original-export.zip` 存在，真 SHA-256 为 `d4934e221d26659b82dbfb7bec52f75b1a3533a4cab30f10504531eba29401d7`，与 11 份引用页列出的包指纹一致。仅枚举 ZIP 成员并读取 `conversations.json` 的顶层元数据；引用页涉及的 31 个一基 `record_index` 均落在该包 262 条会话内。这个间接链条不等于 31 条正文或附件的同版/权利/现时适用性审结。

## 逐 ID 结论

以下 `asset` 是相对 `knowledge-retrieval/` 的目录；该资产的当前正式路径为 `asset/10_知识文档_KB/<r22 current_document_path 的文件名>`。SOURCE 精确相对路径及真指纹列于下一节；来源编号只在同一 asset 内解释，不能跨资产直接合并。

| # | 完整 knowledge_id | asset | 现行 MD SHA-256 | 原始会话顶层时间（UTC；非 source_date） | 日期结论 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `KB-21-AIGC-TRAINING-PROMOTION-WRITING-CASE-AIGC-TRAINING-PROMOTION-CASE-33F5D85D6ED7` | `20-资产层/21-内容表达资产/aigc-training-promotion-writing-case` | `fb52e4d52281a147b413d9e16a0a05c6c6ac2986f69b48a5c48e48188d7db95d` | 1 条；创建 2025-11-24，更新 2026-01-19 | `retain_null`：会话事件日不是该脱敏案例的成文/出版日 |
| 2 | `KB-51-AI-PROJECT-PROPOSAL-REVIEW-SOP` | `50-方法论与交付层/51-方法论与已验证规律/ai-project-proposal-review-sop` | `6b031ac40d015f3665459ba67403a6fe93a0fde842744a4f4dd7c25fd55d65df` | 1 条；创建/更新 2026-03-03 | `retain_null`：会话与附件生成过程不等于 SOP 文献日期 |
| 3 | `KB-53-ONLINE-COURSE-ENROLLMENT-ASSISTANT-OPS-SOP-ONLINE-COURSE-ENROLLMENT-ASSISTANT-OPS-SOP-9A3CFBC8D1FA` | `50-方法论与交付层/53-服务FAQ与学员支持/online-course-enrollment-assistant-ops-sop` | `227853b617e87fe177342b0c0c177be8dcf816a0b37e87206824ad44162a96d3` | 1 条；创建/更新 2025-11-25 | `retain_null`：课程资料/附件日期未在所查来源登记层明示 |
| 4 | `KB-65-AGENT-PROMPT-INTAKE-SOP` | `60-AI能力层/65-AI工作流与智能体协作/agent-system-prompt-intake-sop` | `1075c7db87177281314607c783896f0072f9c0ec64baf8034fe34a81483eca8e` | 1 条；创建/更新 2026-02-23 | `retain_null`：引用页未标成文日；ZIP 只有会话事件日 |
| 5 | `KB-65-CONTENT-PROMPT-FRAMEWORK-GENERALIZATION-SOP-CONTENT-PROMPT-FRAMEWORK-GENERALIZATION-E2C9C037F948` | `60-AI能力层/65-AI工作流与智能体协作/content-prompt-framework-generalization-sop` | `7e10d5703f4a031a1755599620d61d69489ca75efd8cb52771403fbbded9cbdf` | 4 条；创建跨度 2025-11-18—2026-02-05 | `retain_null`：多会话综合，不能选最早或最晚事件日 |
| 6 | `KB-82-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-REVIEW-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-7707DD890117` | `80-政策风险权利与敏感边界/82-合规安全与高风险边界/high-stakes-anti-hallucination-prompt-review` | `1249b2d52d515deca8bed432a0379621c51db2e1d85d935067bfccd360cb5768` | 1 条；创建/更新 2026-01-09 | `retain_null`：引用页未标成文日；ZIP 只有会话事件日 |
| 7 | `KB-82-LEGAL-TENDER-AND-CONTRACT-PROMPT-BOUNDARY-REVIEW-LEGAL-TENDER-CONTRACT-PROMPT-BOUNDARY-B4A8B87DD563` | `80-政策风险权利与敏感边界/82-合规安全与高风险边界/legal-tender-and-contract-prompt-boundary-review` | `380212666cb0ba344107835bde3daa0a5680c4f445f064a83216ae888ca8d2fc` | 2 条；创建跨度 2025-12-04—2026-02-28 | `retain_null`：两类材料不能合成一个出版日 |
| 8 | `KB-93-AGENT-AND-SKILL-PROMPT-GOVERNANCE-REVIEW-AGENT-AND-SKILL-PROMPT-GOVERNANCE-REVIEW-E4CBE12313D1` | `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/agent-and-skill-prompt-governance-review` | `06d8f8f558a5e4106a784bd052ea3bf329cde8d40b71f45d9ef665fc99ae98e7` | 5 条；创建跨度 2025-10-29—2026-03-03 | `retain_null`：多会话综合，不能以一条会话日期代表全件 |
| 9 | `KB-93-AUDIO-MUSIC-PERFORMANCE-PROMPT-REVIEW-AUDIO-MUSIC-PERFORMANCE-PROMPT-REVIEW-3CD5E8B2884F` | `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/audio-music-performance-prompt-review` | `39c57c5a5a596a91426e5a22a3a0d716cbcfd2bf213dcdea6908a735dd5d8d60` | 3 条；创建跨度 2025-10-22—2025-12-28 | `retain_null`：多来源且没有共通成文/出版日 |
| 10 | `KB-93-PROMPT-OPTIMIZATION-METHODOLOGY-REVIEW-PROMPT-OPTIMIZATION-METHODOLOGY-REVIEW-895DAB1E14BC` | `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/prompt-optimization-methodology-review` | `62646f5607a140b91499cbe2d3bbd69267a5cf28a3fa0bf647995aa5ea9d067b` | 11 条；创建跨度 2025-08-09—2026-02-28 | `retain_null`：11 条跨度很大，单日回填尤其误导 |
| 11 | `KB-93-SKILL-FACTORY-LIFECYCLE-REVIEW-SKILL-FACTORY-LIFECYCLE-F66A73208A3D` | `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/skill-factory-lifecycle-review` | `789adde7138d815b10795afa3b474d9f3e35c51cae7cf78ff461f941a94beb53` | 1 条；创建 2026-01-22，更新 2026-03-03 | `retain_null`：历史治理会话日期不是当前 Skill 规则生效日 |

结果：`explicit_source_date_candidate=0`，`retain_null=11`。原包的会话时间可作为**事件时间**另行引用，不能自动替代 `source_date`。若将来确需变更，先取得同版原始文献或有权威的成文/发布日期证据，再按精确 ID、真指纹、敏感级别、四索引和投影影响另行冻结计划。没有本次扫描之外的正文/附件日期结论。

## 登记 SOURCE 真指纹与定位

下表路径均为相对上一节同编号 `asset/` 的路径；因每项同名 batch，不可脱离 `asset` 使用。`S01`、`S02` 分别指该 asset 内 `SRC-20260917-001-01`、`SRC-20260917-001-02`。

| 项 | source_id | 精确相对路径 | 实算 SHA-256 |
| ---: | --- | --- | --- |
| 1 | S01 | `00_知识源文件_SOURCE/SRC-20260917-001/extraction-pack-reference.md` | `76055172b4636d046196817eb72bb1b98d5cc5208fe09a3bb164e4341b58bbd0` |
| 1 | S02 | `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md` | `1b0864fb51c6e1814b3317ce59f34325f33f2f60c2091e16d8f25ca48e334622` |
| 2 | S01 | `00_知识源文件_SOURCE/SRC-20260917-001/extraction-pack-reference.md` | `c244f80bc4ca69b9e1242681ae105ca21124a553e7264a16ebd511b155c46f87` |
| 2 | S02 | `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md` | `31ffae87c3778f20540a9a75a3a4a339169f2b9e3d9a8c6b973e7df9a17d3c22` |
| 3 | S01 | `00_知识源文件_SOURCE/SRC-20260917-001/extraction-pack-reference.md` | `664a39b42fcc38637f46d9eab12043d0d732ddbba832f03d8ce57cd46b530057` |
| 3 | S02 | `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md` | `c6dec98099a78b0f62a335a630765a68877cdfeee04c3b6dd77b94631945cd5c` |
| 4 | S01 | `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md` | `1ecc1ae6534681fb3f54c373108b641fa0659b313cb10cc930fb9b35ea965482` |
| 5 | S01 | `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md` | `e1274749184ae0ef1557c602857b95dd3efe93ccea3e2797a2a995a7cf1f0f62` |
| 6 | S01 | `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md` | `9bf78982ea60148d519d5ab26b0a02c5390988ef8972f1b508547d3b0b6ba409` |
| 7 | S01 | `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md` | `ed17b21005fa61ef66a0402626259d49898c864ff94af2b37e8331a14fbd9467` |
| 8 | S01 | `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md` | `a02ff75c1383ac583cf05c4495f05bae296326da716c5b5273b21ec4990b1376` |
| 9 | S01 | `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md` | `889b1b058e73a3746ce9d640427a9cea8577c7cc96ab6faf2a4f3365a266a7e5` |
| 10 | S01 | `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md` | `8fe2621873ec0eb8afff267f54b9fba38c4d85ea10c078e61efddace28ba94b4` |
| 11 | S01 | `00_知识源文件_SOURCE/SRC-20260917-001/extraction-pack-reference.md` | `719433be4306ddd41a4175d96a0f29d1d8d920d0e3acf828837d950b51b34e3b` |
| 11 | S02 | `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md` | `18af6578b15203ae751e368e9f7c95b933704d8d4f451df87c28dd7710c489e3` |

## 判读边界与建议

- 登记页的 `status: review` 是来源引用页状态，不覆盖现行 KB `active`；该来源链有间接性，不能以 SOURCE 层真指纹证明会话正文、附件或所提炼方法今天都适用。
- 四份引用页显式列出 `Conversation created/updated`，其值与原包同索引顶层元数据一致；另外两份单会话引用页及五份多会话引用页没有出版/成文日字段。多会话的时间跨度只用于指出不能选择单一日期。
- 本机审查只覆盖 SOURCE 引用页和 ZIP 顶层元数据；**未核原聊天消息、附件或外部网页是否另有日期**。因此 `retain_null` 是当前证据不支持回填，不是断言原件任何位置永远不存在日期。
- 本报告是新治理证据，不是正式知识修订、权限批准或投影指令。`last_verified_at`、正式状态、四索引、数据库和向量均保持不变。

<!-- PAISHU_META created_at=2026-09-29T14:26:45+08:00 updated_at=2026-09-29T14:26:45+08:00 last_verified_at=2026-09-29T14:26:45+08:00 authority_scope=project-knowledge-governance source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->

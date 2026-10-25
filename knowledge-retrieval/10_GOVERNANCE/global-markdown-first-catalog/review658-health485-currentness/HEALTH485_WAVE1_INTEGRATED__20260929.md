# HEALTH485 第一波：风险停读、特殊来源与安全166证据集成

- 核验日：2026-09-29（Asia/Shanghai）；唯一知识负责人：PAISHU；`mutation_authority=false`。本件是治理证据，不是正式知识换版、有效性确认或向量发布凭据。
- 冻结输入：r22 `FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` 真 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；r07 `REVIEW658_SINGLE_PASS_TASK_QUEUE__r07__20260929.json` 真 SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`；写前控制页 `FULL_LIBRARY_CLOSURE_CONTROL__20260929.md` 真 SHA-256 `3f16cb311e3c34661b268acfac490908bab942b9f951772e835c083c84476578`（只读状态检查点，不构成授权）。Root 若后续更新控制页，不能把新哈希倒写为本批写前状态。
- 精确母集：r22 `review_health_pdf_missing` **533**，排除此前 HEALTH48 的已审 **48**，余 **485**。其中 `prior_local_only_stop=true` 27、`current_third_party_insert_flagged=true` 40、交集 2，并集风险停读 **65**，安全 **420**；安全动作分为 `whole_document_current_applicability_and_rights_review` **166**、`whole_document_current_applicability_rights_privacy_owner_review` **247**、来源身份/可读性先行 **6**、既有第一方 PDF 复用并待权利接受 **1**。四集合相加 420，不把被排除的 65 重复计入。
- 独立证据：[65 项安全元数据停读](HEALTH485_SAFETY65_METADATA_HOLD__20260929.md) SHA-256 `2c12731fbf4eb4569def1a2b82c2bb6c5f951fca2a07925acf26d75b09d57966`；[7 项特殊来源](HEALTH485_SPECIAL7_IDENTITY_AND_RIGHTS__20260929.md) SHA-256 `3002721c5725e4ddd4f136807fd093370ccc9bbddefcc09bf2f94a19ef175b80`；[安全166偶数83](HEALTH166_PART0__20260929.md) SHA-256 `5e8a75304d3fd9df76e1d72724e87d47bbfa83c3b16839accff077af6aa8c75e`；[安全166奇数83](HEALTH166_PART1__20260929.md) SHA-256 `213e454762a8ac911119b151ad66ed17fabb90ba46a7ba040d4827c9bc8e4675`。完整 ID、当前 MD/登记 SOURCE 真 SHA、有限行位或停读理由、第一方实际访问/失败状态逐项在所属证据中。

## 本波确切覆盖

| 互斥集合 | 项数 | 本轮事实层成果 | 当前处置 |
| --- | ---: | --- | --- |
| 风险停读 | 65 | 65 MD +65 SOURCE 仅本机字节哈希；没有读正文或把私题外搜。 | 65/65 `review/hold`；不表示实际 PII 已证。 |
| 来源特殊 | 7 | 6 项封面/发行身份或日期字段仍不清，停止事实判定；1 项友邦第一方 PDF 本机仍为 42 页，现有 v1.1 历史摘要仍是 review。 | 7/7 `review/hold`，不重复计旧友邦专项为本轮新验收。 |
| 安全166 偶数 | 83 | 70 项自动模式命中后停正文；13 项仅有题名级历史线索；1 个不同期企业现时自述 opened、1 个官方相关页 access_failed，不能支持旧版事实。 | 83/83 `review/hold`；无新增可用命题。 |
| 安全166 奇数 | 83 | 63 项有自动联系方式模式提示（非 PII 定论）；6 项经实际打开的发行方/联合发布方页面，仅支持狭义“曾发布/题名/时间”命题，77 项实质证据不足。 | 6 条短命题 `qualified`，但 83/83 整文仍 `review/hold`。 |
| 本波合计 | **238** | **6 条仅狭义书目/历史发布命题**；不把 166 的指纹检查冒充 166 篇现时有效性复核。 | **238/238 activation_ready=false**。 |

我独立重建并验证四个子集合：65 + 7 + 83 + 83 = **238** 个互斥完整 ID，与 r22/r07 推导结果无重无漏；另外 **247 个安全 ID 尚未进入本波正文审查**。重新从本机真实字节核对本波 238 份当前 MD 和 238 份登记 SOURCE 的 SHA-256，均与 r07 一致。对安全166，两子报告记录 166 个历史 PDF 的登记路径均未找到；这不是全机/世界范围的不存在证明，也不将转写 frontmatter 的历史 PDF 指纹冒称为今日实算原件。风险65仅字节与元数据，绝不借安全项的外部来源越过隐私/插页门。

我独立打开 [CBNData 功能营养代餐报告原发页](https://www.cbndata.com/report/2341/detail)，见 2020-07-08 站点发布信息、25 页在线展示与未许可不得转载/商业使用的限制；并打开 [中国平安 2025 年自述页](https://www.pingan.cn/zh/common/cn_news/1766731108110.shtml)。两者只支持其自身材料的限定书目/陈述，不能证明任何旧 PDF 字节同版、旧数字或 2026 年效果。网页抓取时间不等于原始发表日；没有远端文件字节就不编造远端 SHA。

## 未闭环门槛与下一安全动作

1. 本波 238 项全部保持原 `review`，不刷新 `last_verified_at`；商业再发布和外部 Provider 处理权、完整隐私、旧 PDF 版本与图表、2026 当前适用、PAISHU 对当前知识版本的接受均未齐。六条 `qualified` 仅用于下一份 hash-bound **review** 候选，不是六篇激活或公开使用许可。
2. 65 风险项先做本机有权隐私/第三方插页专项，不读正文或外送；6 项来源身份不清先取原封面/原版，再核命题。友邦当前 42 页 PDF 的已有 review 摘要只需补权利、现时使用范围与负责人接受，不重跑 OCR 或旧同版猜测。
3. 余下 247 项需独立互斥波次审查；可按安全读区找会改变结论的代表命题，引用已有书目关系，不重复已处理 238 个完整 ID。自动联系方式模式不是个人信息已证，也不能单独为它们授予隐私放行。若没有可安全定位的事实主张，明列 `claim_not_reviewed/hold`，不得写成整文核验通过。

本波仅新建四份子证据和本集成 MD；正式 KB、SOURCE、四索引、控制页、状态、密级、数据库、向量、集合、Provider、Portable、Live、Current 均未修改。

<!-- PAISHU_META updated_at=2026-09-29 last_verified_at=null authority_scope=local-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=partial supersedes=none superseded_by=none -->

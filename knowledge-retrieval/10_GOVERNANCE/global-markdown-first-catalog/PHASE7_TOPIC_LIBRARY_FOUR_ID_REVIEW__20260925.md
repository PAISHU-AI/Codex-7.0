# Phase 7：PAISHU 2026 AI 选题库四份知识只读复核与下一批计划

核查日：2026-09-25（Asia/Shanghai）。负责人：PAISHU；执行复核：CIO 知识治理 Owner。范围仅 `30-内容生产层/31-选题池/paishu-2026-ai-content-topic-library` 的下列四个 ID。**本文件是证据与冻结候选计划，`mutation_authority=false`；没有激活、修订知识、改索引或发布向量。**

## 本批判定

四份均保持 `review / pending_review / internal`、`last_verified_at=null`；不进入活动向量发布清单。机械迁移保真已核：每份正式 Markdown 的 `## Core knowledge` 内容与对应旧版 `09_RAG_MATERIALS/paishu-2026-ai-content-topic-library/kb/` 文档一致。已登记的唯一 SOURCE `SRC-20260917-001-01` 是 13 行《来源关系说明》，并非承载这四份正文或官方演讲的原件；该说明与旧版 `source/source-note.md` 字节一致，实算 SHA-256 与本地和全局 SOURCE_INDEX 均一致。故“迁移保真”不能升格为“事实和当前适用性已核验”。

| ID 后缀 / 当前文件 | 当前文件实算 SHA-256（下一批前态） | 拟决策与主要门禁 |
|---|---|---|
| `01-TOPIC-MATRIX-422AFF4544CE` / `10_知识文档_KB/01-topic-matrix-422aff4544ce__20260917.md` | `e189f92797c9d092cbd0175442b0eb2467f45c83f00f16b33db19babcc967d16` | **keep_review**。矩阵含 Agent、具身智能、世界模型、医疗 AI、企业 ROI 等趋势判断；`confidence: high` 是旧条目自标，不是现时外部事实核验。逐条追到 WAIC 官方/企业原始材料后才能改变使用边界。 |
| `02-SERIES-PLANS-E65F51CF5E18` / `10_知识文档_KB/02-series-plans-e65f51cf5e18__20260917.md` | `aad1e245beb0a112cec0106865f13ed80871d5b0df94ef0e423240d865b79de9` | **keep_review**。系列结构可作为内部选题草案；“企业 AI ROI”、医疗/法律/财务及 PAISHU 方法/产品表述尚缺逐项证据和适用性确认。 |
| `03-PAISHU-POSITIONING-ANGLES-3A2DBAE8258A` / `10_知识文档_KB/03-paishu-positioning-angles-3a2dbae8258a__20260917.md` | `06c210342aab2a1ede9dc5db3e894ebce31a9332642262c0359e9745703ff83d` | **keep_review；可优先做 PAISHU 品牌口径确认**。六条是拟表达角度，不是已获批准的公开自我介绍、产品能力或效果承诺；例如“能落地、能变现”需避免被误写为已验证结果。 |
| `04-PUBLISHABLE-TOPIC-BACKLOG-1737A328C813` / `10_知识文档_KB/04-publishable-topic-backlog-1737a328c813__20260917.md` | `01f4557527bf088b1e48140a3be9edc8a69314ae48199218747526a673ef8906` | **keep_review**。“可发布”是历史标题，不等于发布许可；正文设有发布前核验门禁且多处明示需补官方来源、数据和案例。医疗、政策、安全、成本下降倍数等不得跳过核验。 |

四个稳定 ID 的完整前缀均为 `KB-31-PAISHU-2026-AI-CONTENT-TOPIC-LIBRARY-`。本地 `KNOWLEDGE_INDEX` 各有 1 行 `review`，`VERSION_INDEX` 各有 1 条 v1.0 当前**版本**；`TAG_INDEX` 将四份关联至选题标签。全局四索引也存在对应记录。`VERSION_INDEX.is_current=true` 指版本链中的当前文件，不抵消资产 `README/GOVERNANCE` 的 `review_only / current_selection:not_authorized`、当前知识的 `review` 和向量排除条件。

## 来源、权利与正文对应

- SOURCE：`SRC-20260917-001-01`，相对路径 `00_知识源文件_SOURCE/SRC-20260917-001/source-note.md`，实算 `sha256:bf6789cabce52a6f0e7e58131573dc1c96e602f1560e71f8668aa32c47a3a21a`。索引标记 `review; proposed_asset_level_mapping`，`source_date=null`。它指向旧上游 `06_RESEARCH/waic-2026-ai-industry-trends`，但没有对四份选题逐段提供 PDF 页码/演讲者/官方链接；正式知识的 Evidence 段也只指向旧 `kb/*.md` 与本 SOURCE。这个链能证实“从内部旧库迁移”，不能独立证实观点。
- 上游 PDF `06_RESEARCH/waic-2026-ai-industry-trends/source/2026世界人工智能大会暨人工智能全球治理高级别会议全量演讲稿汇总.pdf` 实存；`file` 识别 PDF 1.7，`pdfinfo` 为 230 页，实算 SHA-256 `7018b08c3db01ddfa39173844e4c43650b584caa6a971c40e26b03ddde906025`。此指纹目前是**本次实算的上游旁证**，不是四份 SOURCE_INDEX 已登记的来源 ID；PDF 创建时间也不能充当正式资料日期。
- 上游 `source/source-note.md` 明示该 PDF 是**第三方整理稿，不等于 WAIC 官方完整实录**；其旧元数据为 `review / internal`。用户提供材料支持内部研究使用，但本批未找到转载、商业发行或引用演讲原文的额外权利凭据。官网 [世界人工智能大会](https://www.worldaic.com.cn/)与 [论坛目录](https://www.worldaic.com.cn/events/forum)可证明官方渠道存在，**不能自动证明这份第三方汇总 PDF 或四份选题逐条准确**。
- 内容段机械一致性：对四个文件，从 `## Core knowledge` 到 `## Evidence and source mapping` 提取后，与各自旧版 `kb/*.md` 的 `diff -q` 均为退出码 0。故正文来源是 PAISHU 旧选题库二次创作；不存在“这四份知识全文直接由 13 行 SOURCE note 萃取”的证据。

## 风险分流

| 门禁 | 本批证据与限制 |
|---|---|
| 隐私 | 对四份当前 Markdown 进行邮箱、手机号、客户案例/学员等关键词的定向文本筛查，未检出明显个人联系方式或客户实绩原值；这只是文本筛查，不涵盖上游 230 页 PDF 的完整隐私审查。 |
| 第三方与权利 | WAIC 汇总 PDF 由第三方整理；演讲者、企业、会议内容和图表如用于公开内容，须回到官方原始稿/视频或权利可用的第一方材料，不能转发第三方 PDF 当官方报告。 |
| 效果/能力声明 | 四份主要是判断、标题和 CTA，而非经测量的效果证据。`01` 的 ROI/行业技术判断、`02` 的企业落地与高风险场景、`03` 的品牌能力/变现表述、`04` 的成本倍数/医学评测/合规边界需要分别核实；不得包装为 PAISHU 实绩、客户结果或保证收益。 |
| 当前适用性 | 上游旧库 `last_reviewed=2026-07-24`，本四份 `last_verified_at=null`、`review_due_at=2026-09-17`；逾期仅待复核，不等于失效。快速变化的 AI 产品、成本、政策及医学应用须按使用日期重核。 |
| 发布状态 | `04` 标题“30 个可发布选题”与当前 `review` 并存，应以治理状态和正文发布前清单为准。正文中虽有“方法论可直接表达”的局部建议，也不能覆盖上游事实核验和品牌确认。 |

## 后续精确实施计划（本批不执行）

1. 先由内容/品牌负责人核定四份各自用途：仅内部灵感、已批准的 PAISHU 观点口径、还是拟公开的具体文章/课程/销售页。尤其先确认 `03` 的六条品牌说法，不把本次 CIO 审查当品牌批准。
2. 对实际抽中的条目建立逐条证据卡：`PAISHU26-TOPIC-*` / `PAISHU26-S*` / `PAISHU26-P*` / 04 的序号 → 对应 `WAIC26-*` → PDF 页码 → 官方演讲/企业/监管来源 URL、读取日期、资料日期、适用范围、权利与反证。只核具体拟用主张，不批量宣称整库已核。
3. 若确有内容修订，另行冻结每份要改的正文段落、稳定 ID、版本号、目标路径、四索引及全局目录的当时 SHA；用新 `.md` 版本和显式替代链落盘，保留旧版和原 SOURCE，`last_verified_at` 仅由 PAISHU 核对来源及适用性后刷新。若仅确认适合作内部选题，则可继续保持 `review`，不必为追求 active 而升级。
4. 每次实施后运行 Markdown-first 全库校验、四索引对账、SOURCE 实算哈希与 G10 只读；任何向量发布均须另列精确 external_id/访问级别并获得独立授权。本次四个 ID、旧版重复文件、上游第三方 PDF及 `review` 内容均排除在向量新增/改写目标之外。

下一批计划的前态固定为上表四份正式知识 SHA、唯一 SOURCE SHA，以及本地四索引 SHA：KNOWLEDGE `a09568d86950bb3926bcca5e88832c7f38bf87b12c1ef98fdf1d27be1a6e086f`、SOURCE `71881841f7a81fcacc7d6c8f339677ed310ab7cc3a2500cd2e771881b76c593d`、VERSION `4278f53daba784857ea835d40308322b445b84489aea1e2f48f7357464ebc6f2`、TAG `970ac1a7a30e3a306854a4fefd8f03323d1126b43ceafd1f6fdf5d935a8aa874`。全局四索引 SHA：KNOWLEDGE `dc925f144f0d000e11fa4e1a7d92142cbeba70d954dec5d999d25e0d3bd4b242`、SOURCE `4bbb5cf961f860ef60a453407227c299c85cfcc659a40d7ddd977c3421b75067`、VERSION `c7e6b198cd8138c7d17809c2fdd90fe35cf9c943032bcd39c216f5a49f85bb2c`、TAG `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f`。任何前态漂移都需要重算并重新冻结；本报告不是变更授权。

核查依据：资产本地/全局四索引、四份当前正式 Markdown、唯一登记 SOURCE note、四份旧 `kb/*.md`、WAIC 上游 metadata/governance/source note/核验清单、`KREV-20260917-027-KR3-REVIEW-RECEIPT.json`。该旧 receipt 对四份均为 `keep_review`、`source_verified=false`、`applicability_verified=false`；本批没有将其改成通过。

验收（只读）：`python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json` 退出码 0、`errors=[]`、853 个来源/767 份正式 Markdown；74 个待复核第三方插页命中及 1 个访问冲突仍如实报告。`env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required` 退出码 0、Finding 0、`mutations=0`，线上 80 份活动发布清单 `missing_documents=0`、`enabled_extras=0`。这只验证结构与投影对账，不使本四份知识成为事实已核或可发布内容。

<!-- PAISHU_META created_at=2026-09-25T12:45:00+08:00 updated_at=2026-09-25T12:45:00+08:00 last_verified_at=2026-09-25T12:45:00+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->

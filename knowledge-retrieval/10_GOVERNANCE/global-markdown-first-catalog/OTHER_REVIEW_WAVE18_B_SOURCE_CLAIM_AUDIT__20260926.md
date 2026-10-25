# Other Review Wave18 B1–B6 来源与主张审计

- 核验日：2026-09-26（Asia/Shanghai）；模式：`audit`；负责人范围：CIO 信息与知识治理，六个冻结 ID。
- 冻结依据：`OTHER_REVIEW_WAVE18_COORDINATION_BRIEF__20260926.md`，实算 SHA-256 `db036ca2dda7124a212800e7bbf5d624a0f3de9f2943f6c72bccc814375e84e2`。
- 本件是新的治理证据，`mutation_authority=false`。只核对指定 MD、已登记 SOURCE、四索引相关行、r08、当前本地规则与实际读到的 Forte Labs 原页；没有批准任何正式知识状态、索引或检索投影变更。
- 六项在 r08 均为 `review/pending_review/internal`；正式 MD 均为 `last_verified_at: null`。下表的 `use_policy` 仅约束本次被拆解的主张，不更改这些资产的访问级别和全局可用状态。`insufficient` 使用 `confidence=not_assessed`；`partial` 仅 `qualified/hold`；`misleading` 为 `exclude`。C-B2b、C-B3b、C-B4a、C-B5b、C-B5c 和 C-B6c 检验的是把旧材料当成当前事实或扩张归因时的**下游误用命题**，不表示正式 MD 原文逐字作出了这些断言；其判定只约束该误用命题。

## 对账及证据定位

以下路径相对于 `knowledge-retrieval/`。实算 SHA 与冻结简报、各资产 `SOURCE_INDEX.md` 及全局索引中对应 `asset_path#source_id` 一致；SOURCE ID 跨资产不可裸名合并。MD 均为完整读取，表中行号表示本次实际用于判定的关键范围，不表示只读了该片段。

| 组 | 完整 knowledge_id | 正式 MD / 实算 SHA-256 | 关键读取定位 |
| --- | --- | --- | --- |
| B1 | `KB-71-DAHHEALTH-BUSINESS-FORMAT-AI-CAPABILITY-MAP-20260809-DOC-2B50021173FE` | `70-外部知识与研究/71-行业与市场研究/dahhealth-business-format-ai-capability-map-20260809/10_知识文档_KB/投资人版_大健康业态投资地图-2b50021173fe__20260917.md` / `fbcd00decdafa21879929edf575bbc5065d7717432df20d31f212df06de73d3a` | L37–60、L76–99、L170–196、L199–247 |
| B2 | `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-03-PARA-PAISHU-ADAPTATION-605A3AF39BAC` | `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology/10_知识文档_KB/03-para-paishu-adaptation-605a3af39bac__20260917.md` / `3b9510786a390de87a41c5acae073b9f88dcfd709c68f21dc3aa348185cfd3b5` | L54–83、L88–123 |
| B3 | `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-04-PROGRESSIVE-SUMMARIZATION-AND-RAG-605FD4383776` | `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology/10_知识文档_KB/04-progressive-summarization-and-rag-605fd4383776__20260924.md` / `0a4bee678e5f9a77491d2f17d18c4fde11c1811bb374fb7927c10ba03674a535` | L29–70 |
| B4 | `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-QUALITY-REPORT-EEBA7F0FE7FF` | `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology/10_知识文档_KB/quality-report-eeba7f0fe7ff__20260917.md` / `62b6544da13ae2e6653402c362c92464859631324b81f3bd3e70af16ccd07019` | L54–76、L87–102 |
| B5 | `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-RAG-CARDS-097B87BD49AD` | `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology/10_知识文档_KB/rag-cards-097b87bd49ad__20260917.md` / `c5b52337b7436bcb37a4c9340e0d01e9e9a683b52a3ad6271d683be72af7b6f8` | L55–60、L63–87、L91–105、L109–141 |
| B6 | `KB-74-AI-JOB-EFFICIENCY-SUITE-INTAKE-ABSORPTION-MATRIX-40032C4FC2FB` | `70-外部知识与研究/74-技术与产业趋势/ai-job-efficiency-suite-intake/10_知识文档_KB/absorption-matrix-40032c4fc2fb__20260917.md` / `f2795fef7c7528264b522b23aa5efc31317fd16e9432751b170d50022c822d1e` | L43–87、L89–122、L140–170 |

| S 编号 | 已登记 SOURCE；相对路径 / 实算 SHA-256 | 身份、读取范围与限制 |
| --- | --- | --- |
| S-B1 | `70-外部知识与研究/71-行业与市场研究/dahhealth-business-format-ai-capability-map-20260809/00_知识源文件_SOURCE/SRC-20260917-001/claim-ledger.jsonl` / `f28fb9658fb2295bdb3ecb142815b8e210921fc2b238bca3b10a0760ddf8bbc7` | 全部 L1–5；PAISHU 派生主张台账。L4–5 指向外部本机 HTML，不是上游报告或 HTML 原件。本轮按所列绝对路径核查，三份均不存在，未读其正文。 |
| S-B2a | `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology/00_知识源文件_SOURCE/SRC-20260917-001/public-source-index.md` / `b4fa5ddf0246e8972063fdbe1f6a06ef2ef757909e2a0efe0105d93addacb300` | 全部 L1–40；公开链接索引与历史摘述，不是网页正文、原书或转载原件。 |
| S-B2b | `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology/00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml` / `728edc993b5d63ce691b5784ebe75447ac34de5deddae3cdbd5d9009ea036c12` | 全部 L1–65；来源清单自述无原书全文、长引和书页级记录；各外链 `source_hash: unknown`。 |
| S-B3a | `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology/00_知识源文件_SOURCE/SRC-20260921-002/forte-labs-concept-verification.md` / `6dcd5eb2ba47b603722e0b85180e4fc88fa4ec1f3b44e742d234d65758acb860` | 全部 L1–34；2026-09-21 内部概念核验稿，含第一方 URL 与旧判定，仍是二次整理。 |
| S-B3b | `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology/00_知识源文件_SOURCE/SRC-20260924-001/markdown-first-knowledge-ingestion-standard.md` / `ba93246b8ab1c24b8ffc1f4b3d1a84f61729a16f5aa08e63811a10d645b15551` | 全文检查；与 `docs/knowledge/markdown-first-knowledge-ingestion-standard.md` 当前本地文件实算同 SHA。它是项目规则原文快照，只证明 PAISHU 当前治理合同，不证明 Forte 原版方法。 |
| S-B6 | `70-外部知识与研究/74-技术与产业趋势/ai-job-efficiency-suite-intake/00_知识源文件_SOURCE/SRC-20260917-001/AI岗位提效套件.md` / `6dd71574359bde375087e16e33b424a0c7fe1fd5e16c3f89e9096d295fd30cd3` | 全文检查；用户提供的方案文案，L1–21 自列 13 岗，L55–61、L169–173、L220–226、L440–450 等写效率与效果数字；未附样本、时间、基线、测量或署名原发。来源文案本身不能证明效果。 |

本次实际打开的第一方网页（不是只读搜索摘要）：F1 [Forte Labs PARA](https://fortelabs.com/blog/para/) L45–53、L65–85、L105–127，网页标注作者 Tiago Forte，2023-02-24 发布、2026-04-15 更新；F2 [Forte Labs CODE 概览](https://fortelabs.com/blog/basboverview/) L81–90；F3 [Forte Labs 渐进式总结原文](https://fortelabs.com/blog/progressive-summarization-a-practical-technique-for-designing-discoverable-notes/) L61–85、L169–205；F4 [Forte Labs 操作原则](https://fortelabs.com/blog/progressive-summarization-iii-guidelines-and-principles/) L60–100。它们对作者公开方法术语是第一方，对 PAISHU 的本地映射、系统现况和绩效结果没有证明力。网页版权属于原站；本件仅作短摘要和链接，不授予复制原书、课程或长篇网页正文的权利。

## 逐主张判定

| C / ID | 可复核主张与证据 E | 判定；confidence；use_policy | 适用限制与下一动作 |
| --- | --- | --- | --- |
| C-B1a / B1 | 这是一张待验证的投资逻辑图，正文 L50–60、L228–230 明说收入、成本、增长及回报须尽调；E-B1a=MD L50–60、L228–230 + S-B1 L4–5。 | `supported`; `high`; `qualified` | 可归因为 PAISHU 内部方案假设；不能作既有投资回报、业务部署或医疗效果证据。 |
| C-B1b / B1 | “九领域、九项资产、两类优先样板”已由上游行业报告和方案原件实证；E-B1b=MD L56–60、L76–99、L201–215；S-B1 L1–5。 | `insufficient`; `not_assessed`; `hold` | ledger L1 只指向另一资产的 manifest，L4–5 指向本机缺失 HTML；未读行业报告正文/页码或样板业务证据。逐条补原件、来源权利、试点及财务数据，不能把 ledger 当原始报告。 |
| C-B2a / B2 | PARA 四类及行动导向原则；E-B2a=MD L54–63 + F1 L65–85、L105–127。 | `supported`; `high`; `qualified` | 可归因 Tiago Forte 的公开方法；不可扩张为作者认可 PAISHU 文件结构或完整书籍内容。 |
| C-B2b / B2 | PARA 与 Codex、Obsidian、旧 `source/kb/metadata.yml`、`paishu-global-v2` 的对应是当前运行态；E-B2b=MD L65–103；F1 只给方法原版；`knowledge-retrieval/README.md` L12 与 S-B3b L51–84 为本地当前合同。 | `misleading`; `high`; `exclude` | 映射属于 PAISHU 2026-07 历史设计，非 Forte 原版；v2 与旧布局不能写为 2026-09-26 当前事实。按当前三层/四索引与 v4 投影重新出版本，复核 Obsidian/输出路径。 |
| C-B3a / B3 | Forte 的渐进式总结是逐层、机会式压缩，非每条都做到最高层；E-B3a=MD L35–37、S-B3a L13–16、F3 L169–205、F4 L64–95。 | `supported`; `high`; `qualified` | 仅可按作者公开文章的概念引用，不声称读过原书全文。 |
| C-B3b / B3 | 若把 L1–L4 SOURCE→重点→KB→输出称为 Forte 原版四层；E-B3b=MD L35–48 + F3 L179–205。 | `refuted`; `high`; `exclude` | MD 自己明确为 PAISHU 综合；Forte 文中从 Layer 0 原文到 Layer 5 remix，层数及含义不同。安全表述：PAISHU 借用渐进式总结理念设计本地四阶段。 |
| C-B3c / B3 | 本地三层存储和四索引的规则来源匹配；E-B3c=MD L39–58 + S-B3b L51–84、L209–229，且当前 `docs/knowledge/markdown-first-knowledge-ingestion-standard.md` 真 SHA 相同。 | `supported`; `high`; `qualified` | 可作本地规则对照；实施有效性、具体资产可发布性未由规则文件证明。MD 的 `review_due_at: 2026-09-17` 早于本版 `generated_at: 2026-09-24`，待修元数据。 |
| C-B4a / B4 | “正式资产结构、元数据、RAG 友好通过”证明本项当前正式布局和检索可用；E-B4a=MD L54–65，外层 L1–24、L87–102；当前 S-B3b L51–84。 | `misleading`; `high`; `exclude` | 内层是旧 `source/kb/metadata.yml` 的历史自检，不是当前 `00_SOURCE/10_KB/20_GOVERNANCE` 验收；外层仍 `review/pending_review`。重做以当前标准和实际检索测试为证据的独立质量报告。 |
| C-B4b / B4 | 旧报告记录“未保存原书长文本”“当时未做向量同步”；E-B4b=MD L58–65、L67–76；S-B2b L7–11、L62–65。 | `partial`; `medium`; `qualified` | 可归因为当时自检与来源清单的声明；没有全原书比对或当前数据库核查，不能宣称版权许可/全库零侵权/当前向量状态。 |
| C-B5a / B5 | 第二大脑、CODE、PARA、渐进式总结的公开术语；E-B5a=MD L55–87 + F2 L81–90、F1 L72–127、F3 L169–205。 | `partial`; `medium`; `qualified` | 术语核心可分卡引用；答案里的 PAISHU 生产、决策、RAG 用法是本地综合，须逐句区分；没有原书页码。 |
| C-B5b / B5 | Q5–Q6 中的旧 `source/kb/metadata.yml` 与 `paishu-global-v2` 是当前知识库方案；E-B5b=MD L91–105；S-B3b L51–84；`knowledge-retrieval/README.md` L12。 | `misleading`; `high`; `exclude` | 2026-09-26 当前规则为三层 Markdown-first、活动投影 v4；两卡需重写并维持 `review`，不能直接检索使用。 |
| C-B5c / B5 | 若据十张卡宣称已全面覆盖原书并取得复制/公开使用权；E-B5c=MD L136–141 + S-B2b L7–11、L62–65。 | `refuted`; `high`; `exclude` | 文档明确缺原书完整笔记/章节级来源；仅可内部评估，公开逐章讲解需另补原始材料及权利复核。 |
| C-B6a / B6 | 来源文案列 13 个岗位及若干岗位工作链；E-B6a=S-B6 L1–21、各岗位章节；MD L43–51、L71–87。 | `supported`; `high`; `qualified` | 只可说“这份用户提供的方案列举了 13 岗”；不代表 13 套已安装、账号已连通或链路已部署。来源作者、发行与再用权未见登记。 |
| C-B6b / B6 | `48×`、`5×`、`0 遗漏`、`续订率 +50%` 是实测效果；E-B6b=S-B6 L55–61、L169–173、L220–226、L440–450；MD L58–69。 | `insufficient`; `not_assessed`; `hold` | 仅为来源营销数字，缺分母、基线、样本、观测窗口、方法与独立记录；不得用于销售承诺或投资决策。若保留示例，明确“未验证目标/来源话术”。 |
| C-B6c / B6 | 2026-09-26 矩阵所列所有 Skill 名、Owner、GPT-Image-2 和投影均代表现行运行态；E-B6c=MD L73–87、L140–154；本地 `docs/governance/gpt-image-skill-system.md` L27–53、`knowledge-retrieval/README.md` L12。 | `partial`; `medium`; `hold` | 方案层“先 owner 后 Skill/高风险人工审查”仍可讨论，但矩阵含旧 `gpt-image-2-*` 名称及多项未经逐一核实的能力映射；当前图像系统已用 `gpt-image-*`，且来源文案不是 runtime 证明。需从当前注册表逐行重算技能/Agent 与权限。 |

## 权利、敏感性与未核范围

- B1 是内部投资与健康业态策略，涉及医疗、食品功效、金融回报等高影响主张；现无试点财务和医学证据。其上游本机 HTML 三条路径不存在，未验证来源主体、权利和完整正文。外部 `health-industry-reports-2026` manifest 本轮未逐报告/逐页审计。
- B2–B5 的 Forte Labs 原页是一方公开网页，许可范围没有自动扩展至复制书籍或课程。已登记 S-B2a/S-B2b 是内部摘要与清单，S-B3a 是内部二次核验稿，均不可冒充书籍原文；用户截图未在本轮取得。版权结论限于本批已读文件的短语义转述，未做全字节相似度或完整版权清查。
- B6 来源具体署名/许可不明，列有邮箱、企业 IM、CRM、合同、简历、薪酬、客户记录等敏感工作流。矩阵是内部评估，不能据此执行 provider/账号/自动化。未逐一测试其 13 岗全部命名 Skill 的当前安装状态，也未核任何真实企业绩效记录。
- 本批没有更改正式 MD、SOURCE、索引、r08、DB、向量、Provider、Portable、Live、Current、状态或访问级别。下一步是按上述 C 的缺口补上游原件与权利/业务证据，先完成负责人逐项审阅和修订计划，再另行处理正式知识文档及检索状态。

<!-- PAISHU_META created_at=2026-09-26 updated_at=2026-09-26 last_verified_at=2026-09-26 authority_scope=project-governance-evidence source_hash=sha256:db036ca2dda7124a212800e7bbf5d624a0f3de9f2943f6c72bccc814375e84e2 freshness_status=current supersedes=none superseded_by=none -->

# ACTIVE46 原始创作链与四用途权利证据｜集成验收

- 核验时间：2026-09-29T15:43:13+08:00；知识库负责人：PAISHU；执行 Owner：CCO；模式：`REVIEW`；`mutation_authority=false`。
- 本报告只审现行 80 份 active/internal 中此前标为 `owner_asserted_only` 的 **46 份**。它不是版权清权、法律意见、历史 SiliconFlow 传送追认或新增外部分发批准。
- 冻结 r22：`FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json`，真 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；正式 manifest 真 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`；前轮 [80 份权利集成报告](../active80-rights/ACTIVE80_RIGHTS_INTEGRATED__20260929.md) 真 SHA-256 `0e7bd92afcf3463bf4c827666ac2e87259bbe757137f503cf086f1d30f53dc9b`；34 份混合/第三方作品级报告真 SHA-256 `84af9b5535387ec2d39035427e39b899a7a056be2438d5abf892305afcb36d93`。

## 覆盖与独立验收

| 报告 | 资产 / 完整 ID / 登记 SOURCE | 报告真实 SHA-256 | ID 集合 SHA-256（升序逐行 LF，含末尾 LF） |
| --- | ---: | --- | --- |
| [Part 0](ACTIVE46_AUTHORSHIP_PART0__20260929.md) | 8 / 23 / 19 | `212ad8f2777391c1b9c2839fa0d6905b37ee39d1d5182e4af01be01948e922b2` | `af0b7a9c836aa5c0444db530cecfcbf70e3d621c9dfbac598b9f1ce393b4ab53` |
| [Part 1](ACTIVE46_AUTHORSHIP_PART1__20260929.md) | 7 / 23 / 9 | `e62df300453d1e09cc9bb251274e669d6da08af1a4eb68d7efe9972b73996b8c` | `9aa37e7668bcff64e521592a3d18df11ec65c6dd0c38a4870f3a69f412e282a6` |
| **并集** | **15 / 46 / 28** | 分区各自逐 ID 表是本报告组成部分，不另抄 46 行形成第二真值 | `a944a99571e892e2f6cc57257bdeed6bad8099f9ef677699c454cefbbd2b5019` |

主审从两份逐 ID 表独立提取并集，46/46 唯一、与前轮 `owner_asserted_only` 的 46-ID 集合完全相等，无漏、重、额外。主审另从 r22/manifest 读取 46 个精确路径并重算 46/46 现行 MD 真 SHA：两处登记 SHA、路径与 `active_internal_published` 均一致，错误 0。两个分区分别核实际引用的 19/19 与 9/9 个 `(资产, source_id)`；主审再从 r22 的逐 ID `source_ids` 出发，独立复算 **28/28** 个登记 SOURCE 实物 SHA 与各局部 SOURCE_INDEX 相等，0 缺、0 漂移。同一资产复用的来源没有按知识篇数重复算成新原作。SOURCE 真字节一致证明来源固定，不证明作者或许可。

## 仅由新证据支持的分类细化

| 证据级别 | 精确范围 | 可定位新增证据 | 本轮判断及仍未知项 |
| --- | --- | --- | --- |
| 较强混合来源候选 | `KB-52-PERSONAL-OPERATING-GROWTH-COURSE-KNOWLEDGE-MAP-97437483D02C` | `输出/内容文档/personal-operating-growth-course-20260810/content-design-receipts.md:9-11,20-24,39-45`，真 SHA-256 `9dee2d1967218c9e1cc08802ac89e8ba3d8091226e73fd510cfd546659349a9f`：五份用户提供 PDF、175 页，经抽取/整合，源名涉及讲者及机构；参见 Part 1 A5。 | 建议把前轮粗分类在**本证据层**细化为 `mixed_unknown`。仍无五原件逐件权利链、提交者权限、实际片段/改写映射或四用途许可。 |
| 较强混合来源候选 | `KB-51-PAISHU-BUSINESS-METHODOLOGY-01-PHILOSOPHY-OPERATION-9E005BDB5DC9`；`KB-51-PAISHU-BUSINESS-METHODOLOGY-05-APPLICATION-PLAYBOOK-60262F8160E2` | Part 0 A07：登记 `paragraph-evidence-manifest.yml:14-24` 明示 29 个旧 PDF/HTML 等来源、940 段；现行 MD 仍回指旧来源码。Root 与主审均独立抽核该 manifest；9 个当前登记 SOURCE 是提取证据代理，不等于 29 个旧原件。 | 两项在**本证据层**建议细化为 `mixed_unknown`。这只证明复合来源/加工链，不证明复制了受保护表达，不是侵权判断；原件权利、逐段表达和四用途仍未知。 |
| 弱候选，先核登记 | `KB-61-UNIFIED-MULTIMODAL-ARCHITECTURE-PROMPT-TECHNICAL-JUDGMENT-RULES-44E102393CBB` | 正式 MD 第 43 行写 `source/original-prompt.md + primary papers`，局部 SOURCE_INDEX 只登记原 Prompt（Part 1 A6）。 | 仅能确认论文来源登记缺口；须先确定论文题名、版本及实际用法。**不得仅凭“primary papers”推定复制论文表达或立刻改类。** |
| 无足以改类的新证据 | 余下 **42** 个完整 ID，逐项见两个分区表 | 有用户提供、PAISHU 编撰或旧库整理线索，但大多缺首稿、贡献链或逐组件映射。 | 保留前轮 `owner_asserted_only` 证据标签；这不等于已证明自有原作，也不反证无第三方表达。 |

本轮 46 份中，**0 份**因新证据升级为整篇 `explicit_self_authored` 或覆盖四用途的 `explicit_license_scope`。上述 3 个较强候选与 1 个弱候选均未改前轮报告、正式知识元数据、状态或现行向量。前轮 34 份作品级审计另有自己的适用范围，不把本批 46 项与其重复累计为正式状态变化。

## 四用途边界与最小后续证据

| 用途 | 现时可证的操作事实 | 尚需的权利证据 |
| --- | --- | --- |
| 内部检索 | 46/46 是 r22 与 manifest 所列 `active/internal`；其中个人 IP 三项另有用户内部适用确认。 | 底层作品作者、提交者权限及所引用第三方表达的内部处理范围。现行状态不能代替作品许可。 |
| 向 SiliconFlow 传送与处理 | 前轮历史授权审计及本机 DB 内部 revision/event 是另一个操作证据链；本批未追认逐件第三方许可或 SiliconFlow 独立接收回执。 | 如需形成完整历史权利链，逐作品处理范围、当时提交字节与独立外部回执分别补证；不重发向量来制造回执。 |
| 改编 | 多篇有用户原文、项目衍生或旧库重写线索。 | 自作首稿/编辑贡献、底层第三方片段与新稿逐段对照，以及适用改编许可。 |
| 外部分发 | **46/46 整篇新增对外分发判断 `hold`**；个人 IP 内部确认并未提升为 public。 | 按作品/组件与具体渠道取得明示权利范围和必要的肖像、合作案例、图像或课程素材许可；未知不等于违规。 |

最小可执行补证对象：先索取上述 **3 个较强混合候选**对应的五 PDF 权利/提交记录、29 旧来源的可核原件及与现行篇章的表达映射；核实弱候选所称论文是否只是事实/思想引用还是表达使用；余下 42 项按分区表各自所列首稿、委托/编撰记录和上游关系补齐。若未来要改正式知识、索引、访问级别、Provider/向量或对外发布，须另走精确目标、前态、权利、备份及 A1/A2/平台权限门。本批不提出自动禁用、删除或重发既有 80 份内部投影。

## 验证与未触及范围

- `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json`：`ok=true`，80 资产、853 SOURCE、1148 正式 MD 版本、320 索引、0 error；原有 58 项第三方插页 review 风险信号与 1 项 SOURCE access mismatch 信号仍在，不在此批改动。
- `python3 -B scripts/validate_knowledge_skill_closed_loop.py --root knowledge-retrieval --format json`：`ok=true`、`errors=[]`。这些检查不是版权许可证明。
- 在线 G10 只读审计（仅该命令取消本机终端 `HTTP_PROXY`/`HTTPS_PROXY`）：`ok=true`、Finding 0、Repair Plan 0、mutation 0、正式发布记录 80，证据摘要 `sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`；此结果仅说明现时本地治理与向量投影一致，不证明作品许可。
- 本批只新增 `active46-authorship/` 中三份治理证据。未读 confidential/review 正文；未外送本地正文或附件；未修改正式 KB、SOURCE、四索引、status/access tier、数据库、向量、集合、Provider、Portable、Live、Current 或旧权利报告。

<!-- PAISHU_META created_at=2026-09-29T15:43:13+08:00 updated_at=2026-09-29T15:45:00+08:00 last_verified_at=2026-09-29T15:45:00+08:00 authority_scope=project-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->

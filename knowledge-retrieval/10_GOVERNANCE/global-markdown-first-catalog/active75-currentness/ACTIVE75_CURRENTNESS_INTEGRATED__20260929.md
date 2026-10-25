# 75 项 active/internal 知识现时性差异筛查 · 集成验收

- 负责人：PAISHU；执行 Owner：CQO；核验时点：2026-09-29（Asia/Shanghai）；`mutation_authority=false`。
- `created_at=2026-09-29T16:12:00+08:00`；`updated_at=2026-09-29T16:12:00+08:00`；`last_verified_at=2026-09-29T16:12:00+08:00`（仅本报告证据核对，不是正式知识的 `last_verified_at`）；`authority_scope=project_governance_evidence`；`freshness_status=current`；`supersedes=none`；`superseded_by=none`。
- 冻结输入：r22 `FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` 真 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；向量 manifest 真 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。`source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`。
- 精确范围：r22 的 80 项 `active_internal_published` 减去已在 `NEXT5_CURRENTNESS_INTEGRATED__20260929.md` 表中单项审查的 5 项。剩余 75 个完整 `knowledge_id` 按 ID 升序、逐行 LF、末尾 LF 的集合 SHA-256 为 `5e3edb41007da66d718d1a93dbacc9e44fb754118c3415aca11953abf7d78e02`。不含 658 `review`、13 confidential、12 deprecated，不重做既有 80 项权利审计。

## 三份互斥报告与接受检查

| 证据 | 资产分区 | ID | 逐 ID 核对 | 报告真 SHA-256 |
| --- | --- | ---: | --- | --- |
| [Part0](ACTIVE75_CURRENTNESS_PART0__20260929.md) | 排序位置 0:26 | 26 | 正式 MD 26/26；SOURCE 158 次引用、52 去重文件 | `8710f34b81dbba2a392120e57155d036142d101f38d66f766e811ee1b79d2edc` |
| [Part1](ACTIVE75_CURRENTNESS_PART1__20260929.md) | 排序位置 26:52 | 26 | 正式 MD 26/26；SOURCE 22 去重文件 | `fbff7e501eb98531cc9b003f7da3c43f662e5af258fd636b6bd8711b9ea6b496` |
| [Part2](ACTIVE75_CURRENTNESS_PART2__20260929.md) | 排序位置 52:75 | 23 | 正式 MD 23/23；SOURCE 49 次引用、24 去重文件 | `d58980d378c75896b78478d515acfe0d9c219b7bea85317b97f6ca7bd2efdcd2` |

CQO 独立按同一 r22 选择式重算三报告中的完整 ID：26+26+23=75，三集合两两无交、无漏、无额外项，总集合 SHA 与冻结目标完全一致；重算三报告真实文件 SHA 与上表一致。三个分区的逐 ID 表分别绑定正式 MD 真实 SHA、登记 `source_ids` 与 `last_verified_at/review_due_at`。指纹通过仅证明当下文件与登记身份相同，不证明整篇内容现时有效。正式 `SOURCE_INDEX`、`KNOWLEDGE_INDEX` 和登记原件保持原字节。

## 具体差异与下游使用门

| 窄命题/受影响 ID | 新增的决策信息 | 证据强度与下一精确门 |
| --- | --- | --- |
| 个人 IP 三项：`KB-11-PAISHU-PERSONAL-IP-IP-COMMERCIAL-LOOP-9D1DEC2714F3`、`KB-11-PAISHU-PERSONAL-IP-PROFILE-CARD-AFCC04C932AD`、`KB-11-PAISHU-PERSONAL-IP-RETRIEVAL-CARDS-34D06A94A82F` | 2026-09-21 的 PAISHU internal 确认不自动成为 2026-09-29 的当前任职、第三方合作背书或公开发布许可；未定展会年份仍未知，三份卡片不是三个独立来源。 | 保留 internal 有界自述；公开/最新身份需本人重新确认具体事项、日期及可公开范围，机构背书另取相应主体一方证明。公开短语有界搜索未检得可读且主体匹配的一方文件，未检得不构成反证。 |
| 销售话术 `KB-51-AI-MONETIZATION-MINIMUM-LOOP-04-CONTENT-SALES-DIALOGUE-C37140100349` | “复盘几个真实案例后发现”在登记文本里确实存在，但没有案例 ID、样本、期间、原始对话；从措辞的现实观察跳成通用销售因果属于证据跨越。 | 可作为假设性文案示例，不能作实证/客户案例；真实案例声明需逐案材料与授权。 |
| 电商经营总图 `KB-51-ECOMMERCE-OPERATING-SYSTEM-00-KNOWLEDGE-MAP-61F51670BCD1` | 其登记来源链接仍指市场监管总局 2021 版页面；[总局 2025-04-03 可读正文](https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2025/art_4b47c79b8d994a42bba4835997688faa.html)页头明示 2025-03-18 第 101 号令修正。此事实在 NEXT5 已核过，本批识别其对另一个 ID 的影响，**不是第二条独立新增法规证据**。 | 合规门作为方法可保留；2021 链接不足以证明现行修正版条文。具体中国境内交易适用性需登记新来源候选、按主体/行为/地区/日期比对修正条款；不能由指针差异自动判整文失效。 |
| AI 内容工程课程的 6 项本批 `active` ID（Part1 逐 ID 列出） | 登记 `ACE-CLAIM-004/005/006` 将平台经验、阈值、工具版本/价格/权限标为 `needs-refresh`，其中动态项写“每 30 天复审”；六份正式 MD 的整篇 `review_due_at=2027-03-23`。较长整篇日期不能覆盖内容级短周期门。 | 教学框架可以限内部使用；具体平台机制、账号规则、工具能力、阈值不得据 `active` 直接作现时保证。取得当期平台/工具一方正文及适用账号/地区，逐命题再审。桌面 PPTX 先前已知漂移不是本批新发现，登记 SOURCE 不覆盖。 |
| 经营总图与运营 SOP 的 2 项（Part1 逐 ID 列出） | “当前没有真实业务输入/待补充”由 2026-07-29 源登记支持的是当时库内状态，不是 2026-09-29 客观零业绩事实。 | 内部使用须标明快照日；有实际决策前取现时 ProductFact、账户和运营台账，不凭空生成经营数据。与上表经营总图重合 1 ID，不能把风险计数相加。 |
| 平台协同模型 `KB-71-ECOMMERCE-PLATFORM-MATRIX-03-CROSS-PLATFORM-OPERATING-MODEL-15BCDB3FA28E` | 共享/隔离和冲突矩阵是 PAISHU 的谨慎经营控制，不是各平台所有账号/类目/地区当前规则的逐条证明。该项未在 NEXT5 精确五篇内。 | 保留条件化模型；具体外链、身份/数据合并、履约或导流动作须绑定目标平台现行规则正文和账户条件，未知时 `hold`。 |
| WAIC 趋势图、FDE 研究摘要，以及 ZK 88 包权利/风险两卡（Part2 逐 ID 列出） | 分别是 2026 大会议题快照、报告中 2026 年前后岗位线索、2026-08-09 固定包矩阵；`active` 不把它们变成今日已实现产业事实、当前岗位薪资或新版本许可。 | 归因于历史来源可 `qualified`；当前市场/医疗效果/招聘数字或新包授权必须回到相应可读一方现时材料，缺时 `hold`。 |

其余 57 项的主要内容是方法、模板、流程或条件化内部判断，本轮只完成语义风险分流，统一记 `not_independently_reverified`，**不是 57 篇整文重新通过**。按三报告主要分类：Part0 21 静态 + 5 条需限定；Part1 18 静态/条件 + 8 条窄命题需限定；Part2 18 静态/内生 + 5 条条件性时点误用门。这里的 18 条需限定 ID 是本批使用路由提示，不等于 18 篇失效，也不改变正式状态。

本批未获得新的独立第一方材料足以刷新任何正式 `last_verified_at`。E1 是已知修正版的**跨 ID 影响发现**；课程 30 天门、个人 IP 时间边界、案例样本缺口和报告/许可证快照边界来自现存已登记证据的逐命题比较。只有身份/权利/规则/业务事实的新实物证据出现时才进入精确文档改版和四索引事务；不要再把同一旧证据反复当作“新核验”。

## 变更边界和验收

- 本批只新增三份分报告与这份集成治理证据。未修改正式 `10_知识文档_KB`、已登记 `00_知识源文件_SOURCE`、四索引、状态、访问级别、`review_due_at`/`last_verified_at`、r22、manifest、数据库、向量、集合、Provider、Portable、Live 或 Current；没有删除旧证据。
- 风险保持：旧法规 SOURCE 指针不足、课程动态条款复核记录缺失、内部身份/业务快照的现时确认缺口、真实案例样本缺口、第三方研究/许可的时点限制。缺证据不等于已反证；`review_due_at` 未到期不等于全部命题已独立核验。
- 最小下一门：优先处理影响真实下游使用的**具体**规则/工具/权益/身份或经营场景，绑定当前前态、原作/许可、权限、来源和日期后形成单一计划；不得自动改知识状态、向量或对外发布。其余静态方法不再仅为再跑 SHA/日期而循环审查。

<!-- PAISHU_META created_at=2026-09-29T16:12:00+08:00 updated_at=2026-09-29T16:12:00+08:00 last_verified_at=2026-09-29T16:12:00+08:00 authority_scope=project_governance_evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->

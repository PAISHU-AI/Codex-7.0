# ACTIVE75 现行知识时效性差分审查｜Part 0（26 个完整 ID）

## 范围、前态与判读门槛

- 审查时点：2026-09-29（Asia/Shanghai）；质量 Owner：CQO；`mutation_authority=false`。这次检查的是现行正文中**可能随时间变化的具体命题**，并非重复做已完成的身份、格式、权利或向量发布审计。
- 冻结输入：`../FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` 真实 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；`knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json` 真实 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。
- 选择法：r22 中 `disposition=active_internal_published` 的 80 项，减去已单项审查的 NEXT5 精确 ID；按 `/10_知识文档_KB/` 前的资产路径升序，再按资产内完整 ID 升序，取 0-based `0:26`。本分区完整 ID 排序、每行一个 ID、末尾 LF 的 SHA-256 为 `8e9d4b28fca00746e051f102e4abe654eb9954b9e03d28cfa75e7bb8eef4ed84`。覆盖首项 `KB-11-PAISHU-PERSONAL-IP-IP-COMMERCIAL-LOOP-9D1DEC2714F3` 至末项 `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-10-REVIEW-CADENCE-AND-DECISION-GATES-A94CA7FE3D17`，与 NEXT5 无交集。
- 本轮重算 26/26 当前正式 MD 真 SHA，均与 r22 和 manifest 相同，路径、`active/internal`、完整 ID 一致。按每份 MD 的 `source_ids` 在资产 `SOURCE_INDEX.md` 定位，**158 次引用／52 个去重 `(资产, source_id)`** 的相对路径、登记 SHA 与现存 SOURCE 真字节、反向 ID 关联均一致；0 缺失、0 指纹漂移。这只是来源**身份与字节**对账，不是 52 个来源对正文每一事实的支持证明。SHA 全值可按下表 MD 行及各资产 `SOURCE_INDEX.md` 实物路径复算。
- 判读：`静态方法` 不受一次在线检索自动批准，仅记 `not_independently_reverified`；`内部动态自述` 可保留 PAISHU 已确认的 internal 范围，却不把第三方合作或现任身份写成公开可证事实；`示例中暗含现实观察` 缺逐案例证据时只能当写作示例；平台/法律条件必须在实际业务地区、平台和日期另取一方规则。`review_due_at` 尚未到期不等于现时事实已核实；本轮不刷新 `last_verified_at`。

## 26 项逐 ID 差分结果

下表 `MD SHA` 为本轮实算完整十六进制值；路径由 r22 同一完整 ID 的 `current_document_path` 精确定位。`S`=静态概念、模板或方法，未独立重验其普遍有效性；`I`=PAISHU 内部动态自述；`E`=示例含现实观察暗示；`P`=平台／法务依赖入口。四类是本批**主要当前性风险**，不是正式 KB 状态。

| # | 完整 knowledge_id | MD SHA-256 | 类 | 当前性差分／使用边界 |
| ---: | --- | --- | :---: | --- |
| 00 | `KB-11-PAISHU-PERSONAL-IP-IP-COMMERCIAL-LOOP-9D1DEC2714F3` | `3318b2179cd9d2e8f298df49b393905a27c0abd7426f4838771c42aad972d218` | I | 方法框架相对稳定；服务切口、能力和业务方向是 2026-07-22 自述与 2026-09-21 internal 确认，不证明今日具体服务包或成交结果。 |
| 01 | `KB-11-PAISHU-PERSONAL-IP-PROFILE-CARD-AFCC04C932AD` | `a5c5a5c1054cbdde372afb571cd36416afac3820c2eebce7550c994f7ff6c7a4` | I | 创始人／合资伙伴／设计师头衔、合作名单和业务重心可变；“今年 3 月 12 号”年份在来源及正文均明示待补，不能擅改或对外证明。 |
| 02 | `KB-11-PAISHU-PERSONAL-IP-RETRIEVAL-CARDS-34D06A94A82F` | `bf4fa09586568c95f153e8d080f1e390b63b0b257f4fe2e92491d1e920dc3bb5` | I | 检索卡重述同一身份、机构和展会信息；当前性承袭 00/01 的 internal 与公开缺口，不能把卡片命中当第二独立来源。 |
| 03 | `KB-12-ECOMMERCE-PRODUCT-INTAKE-TEMPLATE-PRODUCT-INTAKE-TEMPLATE-80E33933466E` | `753f14d9321fc0006ef048ddf22b182aeb0a3cc8945250ae81ec2ac0e2cf8008` | S | 字段为空的产品事实模板；明确【待补充】，不含可复核的现时价格、库存或具体平台规则。 |
| 04 | `KB-21-ACQUISITION-COPY-SCRIPT-COMPLETE-DOC-C102A68DC9B6` | `8f42e9d40c2e961cdd89a02a19c36376e42e888dc56331a0f91d135a4700ad2d` | S | 获客脚本的处方性模型，正文要求“待核实主张”降级；本轮不把“可持续获客”公式当实测效果。 |
| 05 | `KB-21-SHU-COPYWRITING-METHOD-METHOD-MAP-130245364084` | `9cce5c096c806c2bc5634e0328d473aa746e6249eaa501add9ce84e99b616258` | S | 对 2025-10-29 方法文档的抽象；没有当前市场绩效数字。原作者／许可由权利审查另管，非本轮时效结论。 |
| 06 | `KB-25-CLIENT-MATERIALS-INTAKE-CHECKLIST-SCHEMA-DE9060083FBF` | `aa1c5f2e4fb011e7af0233cfb33d70425001fef976f8f40d9e797bb0b789b7b9` | S | 客户输入清单，平台尺寸、发布规则及功效均要求客户或账号方确认；未填字段不作为当期事实。 |
| 07 | `KB-51-AI-MONETIZATION-MINIMUM-LOOP-00-METHODOLOGY-MAP-B8A61F79E146` | `24d4523f5df15c8ae2bf7c7de1a47346fdf656549c378a0a2b53b51a486ba5b9` | S | “7 天测试”与商业闭环是方法提议，不是经验证的收益概率或今日客户需求。 |
| 08 | `KB-51-AI-MONETIZATION-MINIMUM-LOOP-01-CORE-CONCEPTS-FC4DDF6A0266` | `0377080cce014caeb317e918c47d1c555a3378090a7a14478d829a604adf7f7b` | S | 概念与练习节奏属于方法性判断；“high”是旧卡内部置信标记，不是可独立证成的现实成功率。 |
| 09 | `KB-51-AI-MONETIZATION-MINIMUM-LOOP-03-TOOLS-RESOURCE-CARD-SERVICE-SHEET-64B6B3186F22` | `5f009198a86344bc769a1eb180251b3565e008a5ab8e563828fdd0cc0b2722ea` | S | 资源卡／服务单模板和深圳餐饮例子是演示逻辑；不代表存在该真实客户或已完成合作。 |
| 10 | `KB-51-AI-MONETIZATION-MINIMUM-LOOP-04-CONTENT-SALES-DIALOGUE-C37140100349` | `e6f87779826b13f49ce9953ec41954cd14614e5450482996604e43d783e3d731` | E | “强表达”示例含“复盘几个真实案例后发现”，源 PDF 提取第 21/35 页及分享稿有同语；未给案例 ID、样本、日期，不能当已核现实门店结论。 |
| 11 | `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-01-DEFINITION-AND-BOUNDARIES-0B03103FC7F1` | `3c5cbc5421c6440b2d6fb967f0e396093b5694a98fdd94b13e33078d9e7d6b21` | S | 用户提供的业态／产业链概念定义，不是某企业今日业态判定。 |
| 12 | `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-02-ELEMENTS-AND-INDUSTRY-EXAMPLES-8A40283E3448` | `45396c707b9f63bff40f7c0dea29821b96ad9beef2e6fddfec2ff64b0fad86f3` | S | 零售、餐饮、旅游例子用于概念说明；不指称某公司当期模式或指标。 |
| 13 | `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-03-EVOLUTION-AND-NEW-FORMATS-B020F289412C` | `3ec160fe375ec08d2caeae0b9bf44ebf0ffbf6d4b1bc12dfc5af2ad62ff8d9b9` | S | 正文已说明现实企业、市场规模与最新趋势须另核实时来源；本批不授现实适用性。 |
| 14 | `KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-01-WORKBENCH-METHOD-25C7F0690F68` | `159f163aff7e507b75cff47b34b18c4207a7936c7ab843ff149232ee483d564c` | S | `PUBLIC_RESEARCH/INTERNAL_DECISION` 是证据门设计；没有给任何具体企业当期 E4 指标或结论。 |
| 15 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-00-SYSTEM-MAP-AND-CANONICAL-VOCABULARY-776A22063036` | `f1232ba4fdd1d1a9b35e0f2d38e321d89aff3a159bb4bd0abced39a7640f2289` | S | 生命周期总图与对象词汇，不声称具体产业今日阶段。 |
| 16 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-01-NESTED-LIFECYCLE-MODEL-D39D8DEF5A0B` | `6424c2cfe9df5d7aa181f60947ea35d766138faeeab1995f3323c802ab6c523a` | S | 异步嵌套模型的假设／方法；举例中的平台角色非某品牌实测状态。 |
| 17 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-02-DEMAND-AND-CATEGORY-LIFECYCLE-27F71DB1C42C` | `7a96c6f1065d099233127d7954a26459b3f2e3ca0b1fe78638ef048caaf7f861` | S | 品类阶段判读准则，不给当期市场规模、增速或品类阶段结论。 |
| 18 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-03-INDUSTRY-AND-VALUE-CHAIN-LIFECYCLE-54481D91FB5D` | `251c8db009542a5c7d451c8b3dc927d5ad1b5eee8dfe9c79ee420048f0263b2b` | S | 产业链模型及候选信号；“上游扩产可能先于需求”是条件性风险，不是现时产业统计。 |
| 19 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-04-PRODUCT-AND-SKU-LIFECYCLE-E4F58C1DFC7A` | `9d65634080fbd9e268c1aed1387f427c41dfd3e5237508b66daadf8bd8c326e5` | S | 产品/SKU 决策树；售后、权益须按真实规则再核，不是此卡提供的现行法规。 |
| 20 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-05-CHANNEL-BRAND-AND-CUSTOMER-LIFECYCLE-8ACA216F15E0` | `95dd82538739fe0837c6a1bec786e6a390093f34fb2dd3aa43c279c1ef5f0cb2` | P | 渠道/品牌模型多为方法；“不得跨平台私自合并身份／触达客户”是安全边界，不是对某司法辖区、平台 2026 规则的独立核验。具体使用需按现行一方法规与平台条款复核。 |
| 21 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-06-INNOVATION-ITERATION-ELIMINATION-41206929446E` | `2eff06ca3e6c0db58f4c5ff30cf525faec5c4507c894a8e5929170a607f3f3d8` | S | 创新／迭代／退出的决策启发，非当期技术替代速度或产品退市认定。 |
| 22 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-07-INDUSTRIAL-CONVERGENCE-39C8DF8D9BE7` | `79b8f90f6f38c4b5c575ada1e383e25f332c6d8cc07f7bbcf22925934a47790e` | S | 六类融合机制是分类提案，未判定任何具体产业已完成融合。 |
| 23 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-08-PORTFOLIO-AND-RESOURCE-ALLOCATION-C0A01DF5DBE2` | `9526f5bba93b7e73b05e31ebdc4af6a4584c205dfee7fef8a8ac8cf2df3d010a` | S | 资源组合桶属于经营方法；不等于 PAISHU 实际经营组合或收益证据。 |
| 24 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-09-SIGNALS-METRICS-AND-EVIDENCE-E069EC5F4CBF` | `7cd0fbb80a08932c1e4e3aeeff1fdb95ce4ba9c8ed3b59cbf2b3dc92974962bd` | S | 证据等级与指标字典，正文明确无真实产品不填“真实市场阶段”和经营结果。 |
| 25 | `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-10-REVIEW-CADENCE-AND-DECISION-GATES-A94CA7FE3D17` | `02d2ad0fff62d9a60f56b56cd59ea766e3c86ffa7d0a66e04abb975b6b4ef290` | S | 周／月／季复核是建议节奏，不证明 2026-09-29 已执行实际业务复核或 G0-G10 决策。 |

### 逐 ID 来源与维护日期映射

`#` 与上表同一行一一对应；`source_ids` 为该份现行正式 MD frontmatter 的**原字段**，并非报告推定。为防 4 行各重复 30 个、1 行重复 12 个编号造成难读，仅对连续集合使用 `{01..30}`、`{0001..0012}` 记法：大括号内含首尾及中间全部整数，零填充位数保持不变，前缀不变；例如 `SRC-20260917-001-{01..30}` 精确展开为该资产 `SRC-20260917-001-01` 至 `SRC-20260917-001-30` 共 30 个不同 ID。其它逗号为明确列举。相同文本 source_id 在不同资产**不合并身份**，须结合上表完整知识路径所属资产及其 `SOURCE_INDEX.md` 定位。这里的两日期只抄当前字段，不因本轮核查刷新。

| # | `source_ids`（资产内） | `last_verified_at` | `review_due_at` |
| ---: | --- | --- | --- |
| 00 | `SRC-20260917-001-01`, `SRC-20260921-002` | 2026-09-21 | 2026-12-21 |
| 01 | `SRC-20260917-001-01`, `SRC-20260921-002` | 2026-09-21 | 2026-12-21 |
| 02 | `SRC-20260917-001-01`, `SRC-20260921-002` | 2026-09-21 | 2026-12-21 |
| 03 | `SRC-20260917-001-01` | 2026-09-21 | 2026-12-21 |
| 04 | `SRC-20260917-001-01` | 2026-09-23 | 2027-03-23 |
| 05 | `SRC-20260917-001-01` | 2026-09-20 | 2026-12-20 |
| 06 | `SRC-20260917-001-01`, `SRC-20260917-001-02`, `SRC-20260917-001-03` | 2026-09-23 | 2027-03-23 |
| 07 | `SRC-20260917-001-{01..30}` | 2026-09-23 | 2027-03-23 |
| 08 | `SRC-20260917-001-{01..30}` | 2026-09-23 | 2027-03-23 |
| 09 | `SRC-20260917-001-{01..30}` | 2026-09-23 | 2027-03-23 |
| 10 | `SRC-20260917-001-{01..30}` | 2026-09-23 | 2027-03-23 |
| 11 | `SRC-20260917-001-01` | 2026-09-23 | 2027-03-23 |
| 12 | `SRC-20260917-001-01` | 2026-09-24 | 2027-03-24 |
| 13 | `SRC-20260917-001-01` | 2026-09-23 | 2027-03-23 |
| 14 | `SRC-20260917-001-{0001..0012}` | 2026-09-23 | 2027-03-23 |
| 15 | `SRC-20260917-001-01` | 2026-09-20 | 2026-12-20 |
| 16 | `SRC-20260917-001-01` | 2026-09-20 | 2026-12-20 |
| 17 | `SRC-20260917-001-01` | 2026-09-20 | 2026-12-20 |
| 18 | `SRC-20260917-001-01` | 2026-09-20 | 2026-12-20 |
| 19 | `SRC-20260917-001-01` | 2026-09-21 | 2026-12-21 |
| 20 | `SRC-20260917-001-01` | 2026-09-21 | 2026-12-21 |
| 21 | `SRC-20260917-001-01` | 2026-09-20 | 2026-12-20 |
| 22 | `SRC-20260917-001-01` | 2026-09-20 | 2026-12-20 |
| 23 | `SRC-20260917-001-01` | 2026-09-20 | 2026-12-20 |
| 24 | `SRC-20260917-001-01` | 2026-09-20 | 2026-12-20 |
| 25 | `SRC-20260917-001-01` | 2026-09-20 | 2026-12-20 |

## 新增实质风险与证据定位

1. **同一用户内证不能变成多份独立现实佐证（#00–02）**。`paishu-personal-ip/00_知识源文件_SOURCE/SRC-20260917-001/user-corrected-profile.md:17-18,28-39,67-98` 保存 2026-07-22 用户校正稿、头衔、机构名单和明确未定的展会年份；实算 SHA `2263633eaf76b39fd46bc30232dff9a1639a2c55a1f9c282b958bcd1244b487a`。`SRC-20260921-002/user-confirmation.md:1-21` 实算 SHA `9fedabe298a5468c3fc5e55ebf8cada58a0055733b7a88ff07d311b4456a7905`，允许三篇按当时内部范围适用，同时明确不把机构名单解释为公开案例/背书，不填未知年份。现行档案 `profile-card...md:60-69,102-139` 与卡片 `retrieval-cards...md:75-91` 延续上述信息。因此判定是 `internal_confirmed_with_known_gaps`，不是对当前任职、合作、公开授权的全项 `supported`。本轮用四组精确姓名＋机构短语做有界公开检索，未取得可读、主体匹配的一方角色或合作文件；相似机构名称的检索结果不采信，未检出不作反证。
2. **真实案例示例缺可定位观察记录（#10）**。正式 `04-content-sales-dialogue...md:69-87` 将“复盘几个真实案例后发现”放在“弱/强表达”的强表达示例内；登记 `pdf-extracted-pages.md:89`（印刷页标记 `21 / 35`）和 `sharing-script-from-zip.md:443` 有同类句子，但没有案例编号、门店、期间、样本与可核原始对话。源文本确实存在，不等于案例观察真实或“问题通常不在折扣”的因果已证。作为**假设性表达模板**可以带说明使用；作为真实案例、普遍因果或销售证明应 `insufficient/hold`。PDF 当前实物 SHA 可从该资产 SOURCE_INDEX 的 `SRC-20260917-001-24` 核对，本文只凭已读提取页标记，不据提取页声称人工逐页核过 PDF 图像。
3. **平台／隐私条件入口不是法规核验（#20）**。正式 `05-channel-brand-and-customer-lifecycle...md:53-60,74-85` 告诫跨平台身份合并和未经许可触达，但其登记来源 `source-register.md:1-20` 是用户构思与本地方法资产列表，没有列具体地区法律条款或平台规则版本。此处可当内部谨慎边界；若下游要说“某平台/地区当前允许或禁止 X”，须明确主体、地区、数据行为、日期，并读相应官方规则正文。本轮无此具体命题，不进行无目标的法规搜索，也不把条件提示改为 `last_verified_at` 更新依据。
4. **其余 21 项**主要是定义、模板、方法和条件判断，未检出要靠今天平台价格、政策版本、真实销售指标才能成立的明确现时数值结论；这仅是本轮阅读范围内的*差分风险分类*。不代表方法普遍有效、原作/许可通过、事实全文核验或可以对外发布。具体业务套用时，仍要取对应时间窗的一手业务数据和适用规则。

## 结果和下一动作

- 26/26 精确记录、21 `S` + 3 `I` + 1 `E` + 1 `P`；无新的一方证据支持把 26 篇整文升为“截至今日已独立复核”，故 26 项 `last_verified_at` 和正式状态不变。`#00–02` 依既有 2026-09-21 internal 确认使用，并保留已知缺口；`#10` 的真实案例说法不得当验证结论；`#20` 的具体平台/地区判断须另核官方规则。
- 最小补证不是新一轮形式审计：由 PAISHU 提供现行头衔/合作事项和展会年份的具体签认及可公开范围；如要把 #10 用作业绩案例，给对应案例原始记录；若要据 #20 作法律或平台操作判断，给确切场景并核当期官方条款。取得前仅作 internal 有界方法/自述，不据此修改 KB、SOURCE、四索引、状态、密级或派生向量。
- 本报告只新增治理证据；未改注册原件、正式知识文件、四索引、r22、manifest、数据库、向量、Provider、Portable、Live 或 Current。`not_independently_reverified` 不是“已失效”，也不构成整文可发布的资格。

<!-- PAISHU_META created_at=2026-09-29T16:08:34+08:00 updated_at=2026-09-29T16:11:24+08:00 last_verified_at=2026-09-29T16:11:24+08:00 authority_scope=project-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->

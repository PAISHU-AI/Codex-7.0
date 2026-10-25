# ACTIVE46 原始创作与授权证据｜Part 0（23 个完整 ID）

- 核验时间：2026-09-29T15:39:19+08:00（Asia/Shanghai）；执行 Owner：CCO；模式：`REVIEW`；本报告仅是本机只读证据审计，`mutation_authority=false`。
- 冻结输入：`../FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` 真实 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；`knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json` 真实 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`；`../active80-rights/ACTIVE80_RIGHTS_INTEGRATED__20260929.md` 真实 SHA-256 `0e7bd92afcf3463bf4c827666ac2e87259bbe757137f503cf086f1d30f53dc9b`。
- 只取下表 8 个资产在现行 manifest 的完整 ID：3+1+1+1+3+11+2+1=**23**。完整 ID 升序、逐行 UTF-8 LF、末尾 LF 的集合 SHA-256 为 `af0b7a9c836aa5c0444db530cecfcbf70e3d621c9dfbac598b9f1ce393b4ab53`。23/23 当前正式 MD 的真实字节 SHA 同时等于 r22 与 manifest；23/23 为 `active/internal`，路径一致，0 漂移。只读取这 23 份正式 MD、其登记 SOURCE 和有界本地作者线索；未读 confidential/review 正文，未外搜、上传或调用 Provider。
- 判断对象是具体作品的**证据状态**。`owner: PAISHU`、PAISHU 对内容的复核、版权页自述、用户提供或已发布内部向量都不独立证明完整作者链、第三方许可或下述四项用途。未见第三方线索也不能反证其不存在；`unknown` 不等于侵权认定。

## 用途分栏及判读

| 用途 | 本 23 ID 的当前证据界限 |
| --- | --- |
| 内部检索 | r22 与 manifest 证明 23 项现行 `active/internal` 及投影登记；A01 有用户明确确认三项内部适用。其余资料多见用户需求、旧库整理或 PAISHU 复核，不能由状态推导底层作品所有者许可。 |
| 向 SiliconFlow 处理 | ACTIVE80 已记录历史分阶段外送操作授权，但本批未把每一项当时发送字节、用户批准、Provider 目标和回执重连；底层第三方作品的此项许可均 `unknown`。现行 manifest 只证明登记状态，不追认历史处理。 |
| 改编 | 对明确自作部分与第三方底层表达须逐组件区分；所查来源没有足以覆盖整篇的可转授或改编链，23 项整篇均 `unknown`。 |
| 外部分发 | A01 的内部确认明示不自动提升 public；其余 22 项亦无整篇对外分发范围证明。本报告对新增外部用途统一 `hold / unknown`，不改变既有内部状态。 |

## 资产与登记 SOURCE 真字节

资产路径均相对 `knowledge-retrieval/`；`SI` 指同资产 `20_治理索引_GOVERNANCE/SOURCE_INDEX.md`，其中逐项登记 `source_id`、原文件相对路径和完整 SHA。`source_id` 只在本资产内定位，不跨资产合并。下表列本 23 ID 实际引用的 **19** 个 `(资产, source_id)`，逐个从实物字节重算后与 SI 对照为 19/19 一致，0 缺失、0 漂移；同一源被多个 ID 引用只算一次。A07 的额外 `SRC-20260924-001-01` 只关联另一 review ID，不在本 23 项来源集合内，未读其正文。

| 码 | 资产路径末段 | 登记 SOURCE：source_id → 实算 SHA-256（均加 `sha256:` 前缀） | 来源性质及可定位证据 |
| --- | --- | --- | --- |
| A01 | `10-战略层/11-身份定位与品牌边界/paishu-personal-ip` | `SRC-20260917-001-01` → `2263633eaf76b39fd46bc30232dff9a1639a2c55a1f9c282b958bcd1244b487a`；`SRC-20260921-002` → `9fedabe298a5468c3fc5e55ebf8cada58a0055733b7a88ff07d311b4456a7905` | 用户提供校正稿与后续内部适用确认；`user-corrected-profile.md:17-18` 写明来自 2026-07-22 对话，`user-confirmation.md:5-20` 明确 internal 和公开案例缺口。是用户提供/整理链，非第三方合作方授权。 |
| A02 | `10-战略层/12-产品与商业化体系/ecommerce-product-intake-template` | `SRC-20260917-001-01` → `0768ae69841bbc25df9347fd3ad53ab4e53ff5a99aee7253e25ce9ad37d6a838` | `schema-basis.md:3-9` 记用户允许案例替代并列本地经营系统、六板斧、生命周期参考；属项目内派生模板，非 PAISHU 对每个上游表达的作者声明。 |
| A03 | `20-资产层/21-内容表达资产/acquisition-copy-script-complete` | `SRC-20260917-001-01` → `ab1090146b0a963c21c086733e48f74ddfa719061732c0db56865fe4d55170c5` | 登记的是完整本地方法 Markdown；该源 `:5` 链接“原图复刻版”PNG，但图片不在本资产 SOURCE_INDEX，作者与原图链 `unknown`。正文自身也未见可定位的 PAISHU 原创/编撰声明。 |
| A04 | `20-资产层/25-模板与组件/client-materials-intake` | `SRC-20260917-001-01` → `ee9ee7e6877bbfb9f2906035f3abe58924629c2ef6d462c9c2af0f8dcb7a4ebf`；`...-02` → `43261cdcc350f365c3250b984f910701594e978bba8e4c5795a67c04f73f1192`；`...-03` → `5fe77a3286302c86608caf7316bd41b3cc85b7594268000f3bece6df1ffb68d7` | 原始 DOCX、修订 DOCX、由修订版转换的 MD；转换说明见修订 MD `:1`。原始 DOCX 的 `docProps/core.xml` 为 `creator=Un-named`、`lastModifiedBy=hinchamtsang`；修订 DOCX 为 `creator=python-docx`。这些元数据不能证明作者。模板要求未来客户提供肖像、图片等授权，不是对现有模板的授权凭据。 |
| A05 | `50-方法论与交付层/51-方法论与已验证规律/business-format-and-value-chain-boundary` | `SRC-20260917-001-01` → `c07978cb4186526bce69738b771e0e402cd7cd80c6df1a405334c8a9cf6400ad` | `user-definition-2026-08-05.md:1-7` 明示 `source_type: user-provided`，`:9` 说明保留用户表述、仅统一 Markdown 标点和层级；这是具体用户表达的来源链，但 `owner: PAISHU` 仍非独立作者证明。 |
| A06 | `50-方法论与交付层/51-方法论与已验证规律/ecommerce-lifecycle-and-industrial-evolution-system` | `SRC-20260917-001-01` → `b67cf774422037b19f7ac0bca769487506a1964536eb134bbf85b5a73f708a85` | `source-register.md:3-20` 记录用户补全生命周期需求及多个本地参考资产；属于用户构思加本地知识的派生体系。其上游含 A07 方法论，须排查是否继承第三方原表达，不能只凭本地路径断言自作。 |
| A07 | `50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology` | `SRC-20260917-001-01` → `5aad76c34f100ae45a64630fd878c096bfbd9d030c0039fb83de5224a7fc9c98`；`...-02` → `68b23fc26df6bc140ac3700819a710432872c10bd3bc5c80dab2ffb07a433967`；`...-03` → `f805375eb6c73033241a03364be19127c6f9ec72516673941e8fdc3ef4247f58`；`...-04` → `886413f6d1d25a1e31edfe230a50552639850c111daea0618e6bd0d2c18720d7`；`...-05` → `7ae4bde242bb79b8deee115a9c8a8e9a12ed888cb4214d2fcc6b68831a7e05ad`；`...-06` → `7cf48acafc4e1910dd21a13454ef628f4e4987e950f139658e65593d7a0c3de5`；`...-07` → `821837bd0034ac1b4ba799b4605a2ec4d3f446232a2af9ce49ffef4fb2d21c22`；`...-08` → `6c3fc174fc55ecb960d35711fe917f8a558c27bee65e5337d1cb0e179ca3809d`；`...-09` → `70834aa62fb4144c377fed1de5da3452f47e38e41a96b2a20cca3ba1faaabb28` | 旧库提取/脱敏派生。`extraction-summary.md:1-13` 称原课程文字和可识别参与者资料未复制；`paragraph-evidence-manifest.yml:14-24` 记 29 个来源、940 段；`:113-193` 含 PDF/HTML 的哲学来源；`source-manifest.yml:1` 有底层 PDF/HTML 源指纹及标题而无整篇作者/用途许可。正式 MD `01-philosophy-operation...:40-92` 的 PBM-101 至 108 回指 `SRC-PHIL-*`，并写入来源概念；这构成混合来源线索，不直接证明有受保护表达被复制。 |
| A08 | `50-方法论与交付层/52-课程与交付资料/ecommerce-simulation-case-library` | `SRC-20260917-001-01` → `94c63bda1e0207a1171a1ced436f45e0355cc775a2d939eb71c5a6a596fac86c` | `scenario-method.md:1-10` 记录用户允许没有产品时教学案例替代并列本地方法参考。正式 MD `case-library...:41-43` 标明模拟、非真实结果；这是合成案例形成线索，非 PAISHU 对所有底层模型/表达的独立作者声明。 |

## 逐 ID：新增证据、分类影响与最小补证

`MD SHA` 为本轮实算十六进制 SHA-256；每行对应的正式 MD 路径由冻结 manifest 的同一完整 `knowledge_id` 精确定位，来源用 A 码回连上表 SI。原 ACTIVE80 粗分类中这 23 项均为 `owner_asserted_only`。`—` 表示本轮没有足以改变粗分类的新证据，**并非**已确认为自有原作。`M` 表示本轮建议将证据标签细化为 `mixed_unknown`，仅作为报告判断，不改 r22、正式 MD 或任何状态。每行的“最小补证”是所需对象，不表示已经取得。

| 完整 knowledge_id | A | MD SHA-256 | 相对粗分类的新增证据／结论 | 最小补证对象 |
| --- | --- | --- | --- | --- |
| `KB-11-PAISHU-PERSONAL-IP-IP-COMMERCIAL-LOOP-9D1DEC2714F3` | A01 | `3318b2179cd9d2e8f298df49b393905a27c0abd7426f4838771c42aad972d218` | 用户校正稿和 2026-09-21 internal 确认；—，原作与对外授权仍 `unknown`。 | 该篇 PAISHU 文字形成/确认记录；涉及机构或合作例证的逐项公开许可。 |
| `KB-11-PAISHU-PERSONAL-IP-PROFILE-CARD-AFCC04C932AD` | A01 | `a5c5a5c1054cbdde372afb571cd36416afac3820c2eebce7550c994f7ff6c7a4` | 同一用户来源；—，身份陈述不等于合作方背书许可。 | 档案卡原始撰写记录；逐机构名称、项目及引述公开确认。 |
| `KB-11-PAISHU-PERSONAL-IP-RETRIEVAL-CARDS-34D06A94A82F` | A01 | `bf4fa09586568c95f153e8d080f1e390b63b0b257f4fe2e92491d1e920dc3bb5` | 同一用户来源的检索卡派生；—。 | 逐卡对应用户原始文字与改写贡献映射；公开场景另取许可。 |
| `KB-12-ECOMMERCE-PRODUCT-INTAKE-TEMPLATE-PRODUCT-INTAKE-TEMPLATE-80E33933466E` | A02 | `753f14d9321fc0006ef048ddf22b182aeb0a3cc8945250ae81ec2ac0e2cf8008` | 源登记为用户需求加三项本地方法派生；—，上游表达继承范围 `unknown`。 | 模板字段/措辞的 PAISHU 创作记录及三项上游逐段来源、权利边界。 |
| `KB-21-ACQUISITION-COPY-SCRIPT-COMPLETE-DOC-C102A68DC9B6` | A03 | `8f42e9d40c2e961cdd89a02a19c36376e42e888dc56331a0f91d135a4700ad2d` | 源文字未见作者声明，并提“原图复刻版”非登记图片；—，图像线索不证明正文混入第三方表达。 | 原始脚本/框架图的创作文件、复刻所依原图及图片单独授权。 |
| `KB-25-CLIENT-MATERIALS-INTAKE-CHECKLIST-SCHEMA-DE9060083FBF` | A04 | `aa1c5f2e4fb011e7af0233cfb33d70425001fef976f8f40d9e797bb0b789b7b9` | 原/修订 DOCX 和转换 MD 有版本链；DOCX 创建者元数据不足以识别作者；—。 | 原始版起草/委托文件及修订贡献记录；若复用客户模板再核其权利。 |
| `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-01-DEFINITION-AND-BOUNDARIES-0B03103FC7F1` | A05 | `3c5cbc5421c6440b2d6fb967f0e396093b5694a98fdd94b13e33078d9e7d6b21` | 明确 `user-provided` 原表达；—，用户提供不自动证明作者身份。 | 2026-08-05 原始提交与 PAISHU 作者/可用范围确认。 |
| `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-02-ELEMENTS-AND-INDUSTRY-EXAMPLES-8A40283E3448` | A05 | `45396c707b9f63bff40f7c0dea29821b96ad9beef2e6fddfec2ff64b0fad86f3` | 用户原文含行业举例；—，具体例子的第三方表达线索未被独立定位。 | 该篇例子与原文逐段映射、作者及外用范围确认。 |
| `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-03-EVOLUTION-AND-NEW-FORMATS-B020F289412C` | A05 | `3ec160fe375ec08d2caeae0b9bf44ebf0ffbf6d4b1bc12dfc5af2ad62ff8d9b9` | 用户原文含新业态解释；—。 | 该篇派生段落的 PAISHU 创作/许可范围及原文映射。 |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-00-SYSTEM-MAP-AND-CANONICAL-VOCABULARY-776A22063036` | A06 | `f1232ba4fdd1d1a9b35e0f2d38e321d89aff3a159bb4bd0abced39a7640f2289` | 用户构思加旧库多源综合；A07 为间接上游风险，—，复制表达与否 `unknown`。 | 系统总图逐节原创形成记录及 A07 上游表达映射。 |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-01-NESTED-LIFECYCLE-MODEL-D39D8DEF5A0B` | A06 | `6424c2cfe9df5d7aa181f60947ea35d766138faeeab1995f3323c802ab6c523a` | 同一综合来源；—。 | 嵌套生命周期模型文字/图示与上游逐段映射、作者记录。 |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-02-DEMAND-AND-CATEGORY-LIFECYCLE-27F71DB1C42C` | A06 | `7a96c6f1065d099233127d7954a26459b3f2e3ca0b1fe78638ef048caaf7f861` | 同一综合来源；—。 | 需求/品类段落原创贡献与引用底稿。 |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-03-INDUSTRY-AND-VALUE-CHAIN-LIFECYCLE-54481D91FB5D` | A06 | `251c8db009542a5c7d451c8b3dc927d5ad1b5eee8dfe9c79ee420048f0263b2b` | 同一综合来源；—。 | 产业/价值链段落原始草稿及引用对照。 |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-04-PRODUCT-AND-SKU-LIFECYCLE-E4F58C1DFC7A` | A06 | `9d65634080fbd9e268c1aed1387f427c41dfd3e5237508b66daadf8bd8c326e5` | 同一综合来源；—。 | 产品/SKU 规则的原创稿、上游段落对照。 |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-05-CHANNEL-BRAND-AND-CUSTOMER-LIFECYCLE-8ACA216F15E0` | A06 | `95dd82538739fe0837c6a1bec786e6a390093f34fb2dd3aa43c279c1ef5f0cb2` | 同一综合来源；—。 | 渠道/品牌/客户内容逐段原创与上游权利核对。 |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-06-INNOVATION-ITERATION-ELIMINATION-41206929446E` | A06 | `2eff06ca3e6c0db58f4c5ff30cf525faec5c4507c894a8e5929170a607f3f3d8` | 同一综合来源；—。 | 迭代/淘汰机制的形成记录与上游表达对照。 |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-07-INDUSTRIAL-CONVERGENCE-39C8DF8D9BE7` | A06 | `79b8f90f6f38c4b5c575ada1e383e25f332c6d8cc07f7bbcf22925934a47790e` | 同一综合来源；—。 | 产业融合文字/图示原始稿与上游表达对照。 |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-08-PORTFOLIO-AND-RESOURCE-ALLOCATION-C0A01DF5DBE2` | A06 | `9526f5bba93b7e73b05e31ebdc4af6a4584c205dfee7fef8a8ac8cf2df3d010a` | 同一综合来源；—。 | 组合/资源分配模型原始稿与参考资产贡献映射。 |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-09-SIGNALS-METRICS-AND-EVIDENCE-E069EC5F4CBF` | A06 | `7cd0fbb80a08932c1e4e3aeeff1fdb95ce4ba9c8ed3b59cbf2b3dc92974962bd` | 同一综合来源；—。 | 指标/证据字典来源及 PAISHU 改写记录。 |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-10-REVIEW-CADENCE-AND-DECISION-GATES-A94CA7FE3D17` | A06 | `02d2ad0fff62d9a60f56b56cd59ea766e3c86ffa7d0a66e04abb975b6b4ef290` | 同一综合来源；—。 | 复盘/决策门原始稿及上游表达映射。 |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-01-PHILOSOPHY-OPERATION-9E005BDB5DC9` | A07 | `039e2215446b650674c09a9a0c82fa70f01889d5ad0a0b3420e49635a51f4b0a` | **M**：PBM-101 至 108 逐条回指旧 PDF/HTML 提取源；PAISHU 知识复核不是对 29 件底层材料的作者/许可证明。 | 原 PDF/HTML 的权利人、版本、逐段原文与本 MD 的表达对照；四项用途逐项授权或独立原创重述证据。 |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-05-APPLICATION-PLAYBOOK-60262F8160E2` | A07 | `d85e6a15010c4efeb63a801bd2ade652ec1501f50b2e2031778434e840b69736` | **M**：该 MD 的来源映射仍连同 9 个旧提取源；PBM-502 提示“不输出原机构、原课程”，不能把脱敏等同权利许可。 | 十步法及内容再创作规则的形成底稿、逐段来源对照；若有第三方表达，取得覆盖四用途的权利文件。 |
| `KB-52-ECOMMERCE-SIMULATION-CASE-LIBRARY-CASE-LIBRARY-5335061A6696` | A08 | `6367c9fa2a235f0fb1ed4767d0d607e2924014fd9c8800efd382a77aa2b8ffa6` | 用户准许教学推演、正文明确模拟；—，生成/编撰者及上游方法表达许可仍 `unknown`。 | 逐案例生成/编辑记录、素材来源；若对外用，确认模拟标识与四用途范围。 |

## 对粗分类的最小修正与边界

- 本 Part0 的 23 项中，**2 项 A07 建议由 `owner_asserted_only` 细化为 `mixed_unknown`**；另外 21 项保留粗标签，但作者链及四用途许可不因保留而变为已证。A06 11 项有 A07 间接上游线索，需逐段映射后再决定是否调整，不能仅因引用旧库就认定混用受保护表达。
- A03 框架图引用与 A04 DOCX 元数据分别是图片/作者线索，不是完整作品权利结论。A01 涉及第三方机构名称、合作关系的对外表述需另验，但机构名称本身不是本报告认定的第三方作品复制证据。
- A07 的 29 个底层来源由 9 个当前登记 SOURCE 代理或摘要指向；本批 9/9 真 SHA 校验不等于 29/29 原 PDF/HTML 真字节或许可已查。旧来源文本脱敏、段落抽取及 PAISHU 署名只说明加工链。未作外部相似性、完整文本清权或法律意见。
- 下一步安全动作是请 PAISHU 提供 A07 原材料权利/创作档案与对应段落对照，另为其他资产补原作、委托或授权凭据；如拟改变正式 KB、索引、权限、投影或外部用途，先另立精确目标和授权。本报告没有执行这些动作。

<!-- PAISHU_META created_at=2026-09-29T15:39:19+08:00 updated_at=2026-09-29T15:41:19+08:00 last_verified_at=2026-09-29T15:41:19+08:00 authority_scope=project-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->

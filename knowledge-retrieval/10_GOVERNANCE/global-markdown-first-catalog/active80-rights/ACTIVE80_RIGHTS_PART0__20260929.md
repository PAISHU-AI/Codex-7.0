# 现行 internal 向量知识权利边界审计：分区 0

- 审计日期：2026-09-29（Asia/Shanghai）
- Owner：PAISHU；审计角色：CCO；模式：REVIEW；`mutation_authority=false`
- 范围：现行向量清单 `canonical_document` 前三个路径分量形成资产路径，字典序前 13 个资产，含 `paishu-personal-ip` 至 `ecommerce-practice-pattern-library`。实际 42 个完整知识 ID。最初派工预估 41，已由 Primary 确认修订为 42，未剔除第 42 项。
- 排除：其余 38 个 internal 活动 ID、全部 confidential/review 正文、数据库与向量写入、权限/状态改动、外部发布。没有向任何外部服务发送本地正文或附件。
- 冻结输入：`FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；`knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json` SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。
- 覆盖完整 ID 集合（按完整 ID 排序、每行一个、末尾换行）SHA-256：`072ba67af7892c6b351109597499ce7144ff6a52b2c770ed6e8946580e1e71c6`。

## 判读契约

四个问题不能互相代替：`file_ownership` 是底层作品/源文件权属；`provider_processing` 是 PAISHU 对系统发送到 SiliconFlow 的操作授权及底层作品可由 Provider 处理的许可；`adaptation` 是第三方作品改编/整理许可；`external_redistribution` 是对外再使用/分发许可。后两项本批均未找到足以逐作品清权的许可文本，均为 `unknown`，不等于已判侵权。已登记 SOURCE、PAISHU 作为知识负责人、`internal`、实际向量发布及无 LICENSE 文件，都不是底层作品许可的替代物。历史用户指令确有分阶段精确向量写入授权；本批未逐项重演完整 A1/A2 授权链，只把现有 manifest/回执作为“已发布状态”证据，**不追认既有 Provider 处理**，也不推定底层第三方作品向 Provider 传送获许。

以下类别是保守的证据分类，不是法律结论：

- `owner_asserted_only`：本地用户需求/PAISHU 经营知识链或自有整理主张可追溯，但没有独立权属/对外许可证明；文件权属为 `PAISHU asserted, not independently cleared`。
- `third_party_permission_unknown`：源件明示第三方方法/作者称谓，未找到匹配的改编、Provider 处理或再分发授权；权属及许可均待核。
- `mixed_unknown`：源链混合课程分享材料、图像/PDF/ZIP，或公开案例/合成材料，不能把其中所有底层作品视为同一权属；需逐组件权利与贡献映射。
- `explicit_self_authored` / `explicit_license_scope`：本分区 **0 项**达门槛。用户提供、用户确认适用性和本地登记都不足以升为这两类。

`provider_processing` 对 42 项统一写作 `historical_PAISHU_action_authorization_recorded; underlying_work_permission_unknown`；这是两个独立状态的并列，不是单一“已获许”。`adaptation=unknown`、`external_redistribution=unknown` 对 42 项一律成立。现有 internal 可检索状态保持事实记录，不由本次审计倒推新授权。

逐 ID 权利字段以末表 `权利证据类别` 连接下表；`file_ownership` 随类别变化，其他三列为当前证据状态，不是未来用途许可：

| 权利证据类别 | `file_ownership` | `provider_processing` | `adaptation` | `external_redistribution` |
| --- | --- | --- | --- | --- |
| `owner_asserted_only` | PAISHU/用户形成链主张，独立权属证明未见 | PAISHU 历史操作授权另记；底层作品处理许可未证 | 未证 | 未证 |
| `third_party_permission_unknown` | 第三方方法称谓与 PAISHU 编撰并存；权属边界未证 | PAISHU 历史操作授权另记；第三方 Provider 处理许可未证 | 未证 | 未证 |
| `mixed_unknown` | 多组件/公开案例与自生成材料混合；逐组件权属未证 | PAISHU 历史操作授权另记；逐组件 Provider 处理许可未证 | 未证 | 未证 |

## 资产与 SOURCE 去重映射

下列 SOURCE_ID 只在各自 A 编号资产内唯一；相同字面 ID 跨资产不是同一来源。每个 A 的相对路径定位为 `knowledge-retrieval/<资产路径>/20_治理索引_GOVERNANCE/SOURCE_INDEX.md`，该索引逐行给出来源相对路径及**完整真实 SHA-256**；本批逐个从 SOURCE 实际字节重算，共 56 个 `(资产路径, source_id)` 唯一来源，56/56 与索引相符，缺失/哈希漂移 0。表内的索引 SHA 是额外的定位/防漂移哨兵，并非拿索引 SHA 冒充 SOURCE SHA。若需逐源许可复核，必须打开对应真实来源与原权利文本，而不是只看哈希。

| 资产 | 资产路径末段 | 本分区 ID 数 | 去重 SOURCE_ID | SOURCE_INDEX 真实 SHA-256 |
| --- | --- | ---: | --- | --- |
| A01 | `paishu-personal-ip` | 3 | `SRC-20260917-001-01`, `SRC-20260921-002` | `9969ce30670bb34d52ab97ea9b105599a4ba8c31d71f0783384d22103543b465` |
| A02 | `ecommerce-product-intake-template` | 1 | `SRC-20260917-001-01` | `bc3151a05f1a7dc108535dd100523e27ad8a2b31d702b4354e8a860653470ea1` |
| A03 | `acquisition-copy-script-complete` | 1 | `SRC-20260917-001-01` | `9e0dd7ee2c191555b323277a4b64b0edab3e6f5958b17e109d78149f89596010` |
| A04 | `shu-copywriting-method` | 1 | `SRC-20260917-001-01` | `c57ada3d04cf6a568c084e277f2c6d50aa3bf4dec3f8c6dc707fb3e0a99e427d` |
| A05 | `client-materials-intake` | 1 | `SRC-20260917-001-01..03` | `9f003c0ff2cbae19c86f0fb4bd522e871625caa611bfac22dd7d4094d53a07af` |
| A06 | `ai-monetization-minimum-loop` | 4 | `SRC-20260917-001-01..30` | `83de738982d3fffef60f82d16d974ac1a3c473e35e3134d6b6fff693d090ca45` |
| A07 | `business-format-and-value-chain-boundary` | 3 | `SRC-20260917-001-01` | `5744306c2565d4ab385744f2bb60038174d9fef94e3da336010039ec16a14e2d` |
| A08 | `business-format-strategy-workbench` | 1 | `SRC-20260917-001-0001..0012` | `d5960c66a6bfa414069e5b46eed5556e17377e304eb8b2f0f125145b4128e596` |
| A09 | `ecommerce-lifecycle-and-industrial-evolution-system` | 11 | `SRC-20260917-001-01` | `de6936f0c5f8f3a13be6168d637344e1e349e84c7fd14c7bb4875365c05c9517` |
| A10 | `ecommerce-operating-methodology` | 7 | `SRC-20260917-001-01` | `ec3acc56ccf0a30dae193c5d7fecf55d0ae876b0a98bd699608c7aaca006ebf8` |
| A11 | `ecommerce-operating-system` | 2 | `SRC-20260917-001-01` | `815182be16d15a478a42c7bdf34d07ca13faad25319b98bfe91665a8698d278a` |
| A12 | `ecommerce-operations-playbook` | 1 | `SRC-20260917-001-01` | `9dbfecf6ee5e8dbdb7a2fc8e901fb2f3c5d495b657a40949a8c89c352ea5caa4` |
| A13 | `ecommerce-practice-pattern-library` | 6 | `SRC-20260917-001-01` | `33cc000776eebbeb3567c08ca0f0fe6794d42a691d466fe6edba7c9cfedcd9b2` |

逐 SOURCE 真实 SHA-256（相对路径由同组 `SOURCE_INDEX.md` 的对应 source_id 行精确绑定；本表不复写长路径，避免把跨资产同名 ID 合并）：

| 来源键 | 真实 SOURCE SHA-256 |
| --- | --- |
| A01/`SRC-20260917-001-01` | `2263633eaf76b39fd46bc30232dff9a1639a2c55a1f9c282b958bcd1244b487a` |
| A01/`SRC-20260921-002` | `9fedabe298a5468c3fc5e55ebf8cada58a0055733b7a88ff07d311b4456a7905` |
| A02/`SRC-20260917-001-01` | `0768ae69841bbc25df9347fd3ad53ab4e53ff5a99aee7253e25ce9ad37d6a838` |
| A03/`SRC-20260917-001-01` | `ab1090146b0a963c21c086733e48f74ddfa719061732c0db56865fe4d55170c5` |
| A04/`SRC-20260917-001-01` | `52253423858e74ce9548cc659bcb3110e07c91e01301a7e0e8b1688f9d63eeed` |
| A05/`SRC-20260917-001-01` | `ee9ee7e6877bbfb9f2906035f3abe58924629c2ef6d462c9c2af0f8dcb7a4ebf` |
| A05/`SRC-20260917-001-02` | `43261cdcc350f365c3250b984f910701594e978bba8e4c5795a67c04f73f1192` |
| A05/`SRC-20260917-001-03` | `5fe77a3286302c86608caf7316bd41b3cc85b7594268000f3bece6df1ffb68d7` |
| A06/`SRC-20260917-001-01` | `cfdd2d84d53da58958525f9cf90187ddce49dc3bb19e03feba8da022f167917c` |
| A06/`SRC-20260917-001-02` | `73eddacfd501b413980bd4dedf0a3186858e5c2a39602e29b2ba736192a6254b` |
| A06/`SRC-20260917-001-03` | `d4f1fd06190ff450d0d1a95e1daee38aea1629d067f22575d5572bf87dcb9229` |
| A06/`SRC-20260917-001-04` | `843ca6875c0f676621ed0688f98a7babfc6dcfb8b680a68874f1f54120f5b45b` |
| A06/`SRC-20260917-001-05` | `5d0658ab46919bdb399f98d839a4c9b47cec21e8b8f628b08eaddd43d13df25c` |
| A06/`SRC-20260917-001-06` | `9a8e10e0e4297ac129241cfdfc9eb1f2f56dc2cb44cec859928255ec2d7f9833` |
| A06/`SRC-20260917-001-07` | `e5cdcfdd4171729a655f3069a5da87ffc9b1ceb935d787996ff14aec11f5fd93` |
| A06/`SRC-20260917-001-08` | `90ccb4ff06e323767d485c176925708a46ee46e0dde190d17c568d5ea23e877b` |
| A06/`SRC-20260917-001-09` | `2ad11f509bbaa34750dbb3dabcefaf865d1b21dca236de66ca0b8f210f054053` |
| A06/`SRC-20260917-001-10` | `f68c733aff1a24736b603fb62a6cfe806c0e2a27a35d66b49a160144e08ac012` |
| A06/`SRC-20260917-001-11` | `a0294cd504c0d480fe1352270701a47013524d519b449308c8fe82c36eee3a46` |
| A06/`SRC-20260917-001-12` | `bae5b08c0a3679e55a8400b0d1ef837f0da80997b7d4974de9005958a173150e` |
| A06/`SRC-20260917-001-13` | `ca7bff09b86e3056c1d45477f54a1bf5d7bed3ba507fd3671381debdc6f82369` |
| A06/`SRC-20260917-001-14` | `4f9e666f4e714d35f6be5af06bb539de383537e65b21236789b51b5d9b8f523f` |
| A06/`SRC-20260917-001-15` | `d4d08265b28e6a260f3dfec7e34c6189c49dd9c0fa5e2ac51d67777497bc9e38` |
| A06/`SRC-20260917-001-16` | `833b822b92e1973e66312775dc84c000ae971bb54628193aa5a5983bb12cb988` |
| A06/`SRC-20260917-001-17` | `ff011644ec93ac0f2c8948ed39f20d510dbf5d33ac9ae07d390d63c4097bbaee` |
| A06/`SRC-20260917-001-18` | `1311722775903d861dee13d31abf7c73930bf0f7de9f89420c24408f36b442c2` |
| A06/`SRC-20260917-001-19` | `16741762bbfbb4e211ee69be12ca62b3fa179344592e474286dd77566b407c16` |
| A06/`SRC-20260917-001-20` | `f1e541feaddf77a37a622d5071b930351a154253afb0920bb3f6cbd3d62da8d8` |
| A06/`SRC-20260917-001-21` | `e5922005b6e83a9feeedb226035c76188ca02251ff21c7d2157787a582b276eb` |
| A06/`SRC-20260917-001-22` | `a5ac45bc1f480b898f49b3c3a6570860e226a7e0c9a36d17e1aa012336ac7140` |
| A06/`SRC-20260917-001-23` | `02cafb0adf19821cd07e12144d1fa8cf4e9d296177454375b96e809b9a1b808d` |
| A06/`SRC-20260917-001-24` | `a493d8867f66f6836732314f428f0044d54ed839cb069fb5e4b7e9fac74898bb` |
| A06/`SRC-20260917-001-25` | `93e4582bd45dd7bea1beda3c1e4a8cc7ba91efad4dc69b076b7866efde982f28` |
| A06/`SRC-20260917-001-26` | `5adc587845d2693011778e433b572c666ece104264536d40858b1f31811528e0` |
| A06/`SRC-20260917-001-27` | `8202dc880329ec6062b443064056dac46c1afc909f7f0835bbb6ccd8e3c091b5` |
| A06/`SRC-20260917-001-28` | `ca48fe9bdd29a30b192546a1fbfae959065b255189f802cf567e0922694cfb84` |
| A06/`SRC-20260917-001-29` | `ad26c8fb778a0bb32ae7452908623ad73f5154bb636a7c6edaef436784f50b7c` |
| A06/`SRC-20260917-001-30` | `655429d9ff0f209e7c0006be42d5803c9d8b514e698fcbbe3d257a3f1234af55` |
| A07/`SRC-20260917-001-01` | `c07978cb4186526bce69738b771e0e402cd7cd80c6df1a405334c8a9cf6400ad` |
| A08/`SRC-20260917-001-0001` | `bd35c7b7899320c2112eb441136826bd45b504b13d0de6b2bd2907dd7fc0a0a6` |
| A08/`SRC-20260917-001-0002` | `f455e1e2eb5113e91fcb27d125d08f49d26a510125d7b5dfe04c5ad9a718c4b6` |
| A08/`SRC-20260917-001-0003` | `8c7576042d715082baeb97db2acbc82d4018f5f7637ea3f4f8a70c7bc795044f` |
| A08/`SRC-20260917-001-0004` | `56494dfdb0bbef2ed02fce2a83ce794e8f0764fec234e81515ea32d71b009034` |
| A08/`SRC-20260917-001-0005` | `68e10a020ec10520b77de5480f6f75378f867c30a2e01cbf42f6374aab4173c8` |
| A08/`SRC-20260917-001-0006` | `098a2ea06c8f8f67fa84f1a8af13b8782f2fb487e44553938be1dcbecebd29a7` |
| A08/`SRC-20260917-001-0007` | `128e114b90a762511454f7d200a1a1abd41c70ac5d33d5ecbd75e91457e6fcef` |
| A08/`SRC-20260917-001-0008` | `11d180c9b0071bbf56b5330e6153f3058b2425dfab249d2b07191f662823eb0c` |
| A08/`SRC-20260917-001-0009` | `a3a85911afebcea9fd681d34a9a1f3c3dd66fddb4b1c533db6d90c9c01372835` |
| A08/`SRC-20260917-001-0010` | `0e02776261bc0a0408f4456d7b2e99abee0bb7b8504c0c1e7c20f4abec4b8784` |
| A08/`SRC-20260917-001-0011` | `7fb8f22c6cb67ddda563a05ccee153cec59d9533cc46f3142d68e4b4bff2898f` |
| A08/`SRC-20260917-001-0012` | `3d7f9495fd9af729cc1604ceab61dd7862527d3a95c0e99e997d46217accc891` |
| A09/`SRC-20260917-001-01` | `b67cf774422037b19f7ac0bca769487506a1964536eb134bbf85b5a73f708a85` |
| A10/`SRC-20260917-001-01` | `9fd86f3b0f22992a4830b8793d53b2d022c24f7391b1bc3c88379dccb3cd9f0f` |
| A11/`SRC-20260917-001-01` | `3d9a2d90de10a55ce9fd4fb077fe3a21afebe9ae745074c60f487919c759864b` |
| A12/`SRC-20260917-001-01` | `d22463ca09de08c756396d8704580b202a665b722383838a64b4107497b761e1` |
| A13/`SRC-20260917-001-01` | `cecc445665d3cfb716a4b5e86c38e725e96497379890a65b79cb703d9d48479f` |

高风险源直接指纹：A04 `舒老师文案方法论.MD`（`SRC-20260917-001-01`）=`52253423858e74ce9548cc659bcb3110e07c91e01301a7e0e8b1688f9d63eeed`；A06 原 PDF（`...-24`）=`a493d8867f66f6836732314f428f0044d54ed839cb069fb5e4b7e9fac74898bb`，原 ZIP（`...-25`）=`93e4582bd45dd7bea1beda3c1e4a8cc7ba91efad4dc69b076b7866efde982f28`；A08 `public-cases.json`（`...-0001`）=`bd35c7b7899320c2112eb441136826bd45b504b13d0de6b2bd2907dd7fc0a0a6`。A01 用户确认源（`SRC-20260921-002`）=`9fedabe298a5468c3fc5e55ebf8cada58a0055733b7a88ff07d311b4456a7905`，明确内部适用、未授公开案例；该用户确认不是第三方合作方授权。其余 51 个真实完整 SOURCE 哈希按本表绑定的 SOURCE_INDEX 精确行取用，不臆造独立权利结论。

## 逐 ID 核验与权利类别

每行的 MD SHA-256 为实际现行 MD 字节重算，且与 manifest 及 r22 相等；每行 `Axx` 同时绑定该资产 SOURCE_INDEX 中列出的全部 source_ids（r22 当前记录亦同）。全部行共 42/42 一致。下表类别仅表示权利证据强度；四项权利字段按上文统一契约与 Axx 专项说明判读。

| 完整 knowledge_id | SOURCE 组 | MD 真实 SHA-256 | 权利证据类别 |
| --- | --- | --- | --- |
| `KB-11-PAISHU-PERSONAL-IP-IP-COMMERCIAL-LOOP-9D1DEC2714F3` | A01 | `3318b2179cd9d2e8f298df49b393905a27c0abd7426f4838771c42aad972d218` | `owner_asserted_only` |
| `KB-11-PAISHU-PERSONAL-IP-PROFILE-CARD-AFCC04C932AD` | A01 | `a5c5a5c1054cbdde372afb571cd36416afac3820c2eebce7550c994f7ff6c7a4` | `owner_asserted_only` |
| `KB-11-PAISHU-PERSONAL-IP-RETRIEVAL-CARDS-34D06A94A82F` | A01 | `bf4fa09586568c95f153e8d080f1e390b63b0b257f4fe2e92491d1e920dc3bb5` | `owner_asserted_only` |
| `KB-12-ECOMMERCE-PRODUCT-INTAKE-TEMPLATE-PRODUCT-INTAKE-TEMPLATE-80E33933466E` | A02 | `753f14d9321fc0006ef048ddf22b182aeb0a3cc8945250ae81ec2ac0e2cf8008` | `owner_asserted_only` |
| `KB-21-ACQUISITION-COPY-SCRIPT-COMPLETE-DOC-C102A68DC9B6` | A03 | `8f42e9d40c2e961cdd89a02a19c36376e42e888dc56331a0f91d135a4700ad2d` | `owner_asserted_only` |
| `KB-21-SHU-COPYWRITING-METHOD-METHOD-MAP-130245364084` | A04 | `9cce5c096c806c2bc5634e0328d473aa746e6249eaa501add9ce84e99b616258` | `third_party_permission_unknown` |
| `KB-25-CLIENT-MATERIALS-INTAKE-CHECKLIST-SCHEMA-DE9060083FBF` | A05 | `aa1c5f2e4fb011e7af0233cfb33d70425001fef976f8f40d9e797bb0b789b7b9` | `owner_asserted_only` |
| `KB-51-AI-MONETIZATION-MINIMUM-LOOP-00-METHODOLOGY-MAP-B8A61F79E146` | A06 | `24d4523f5df15c8ae2bf7c7de1a47346fdf656549c378a0a2b53b51a486ba5b9` | `mixed_unknown` |
| `KB-51-AI-MONETIZATION-MINIMUM-LOOP-01-CORE-CONCEPTS-FC4DDF6A0266` | A06 | `0377080cce014caeb317e918c47d1c555a3378090a7a14478d829a604adf7f7b` | `mixed_unknown` |
| `KB-51-AI-MONETIZATION-MINIMUM-LOOP-03-TOOLS-RESOURCE-CARD-SERVICE-SHEET-64B6B3186F22` | A06 | `5f009198a86344bc769a1eb180251b3565e008a5ab8e563828fdd0cc0b2722ea` | `mixed_unknown` |
| `KB-51-AI-MONETIZATION-MINIMUM-LOOP-04-CONTENT-SALES-DIALOGUE-C37140100349` | A06 | `e6f87779826b13f49ce9953ec41954cd14614e5450482996604e43d783e3d731` | `mixed_unknown` |
| `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-01-DEFINITION-AND-BOUNDARIES-0B03103FC7F1` | A07 | `3c5cbc5421c6440b2d6fb967f0e396093b5694a98fdd94b13e33078d9e7d6b21` | `owner_asserted_only` |
| `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-02-ELEMENTS-AND-INDUSTRY-EXAMPLES-8A40283E3448` | A07 | `45396c707b9f63bff40f7c0dea29821b96ad9beef2e6fddfec2ff64b0fad86f3` | `owner_asserted_only` |
| `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-03-EVOLUTION-AND-NEW-FORMATS-B020F289412C` | A07 | `3ec160fe375ec08d2caeae0b9bf44ebf0ffbf6d4b1bc12dfc5af2ad62ff8d9b9` | `owner_asserted_only` |
| `KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-01-WORKBENCH-METHOD-25C7F0690F68` | A08 | `159f163aff7e507b75cff47b34b18c4207a7936c7ab843ff149232ee483d564c` | `mixed_unknown` |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-00-SYSTEM-MAP-AND-CANONICAL-VOCABULARY-776A22063036` | A09 | `f1232ba4fdd1d1a9b35e0f2d38e321d89aff3a159bb4bd0abced39a7640f2289` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-01-NESTED-LIFECYCLE-MODEL-D39D8DEF5A0B` | A09 | `6424c2cfe9df5d7aa181f60947ea35d766138faeeab1995f3323c802ab6c523a` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-02-DEMAND-AND-CATEGORY-LIFECYCLE-27F71DB1C42C` | A09 | `7a96c6f1065d099233127d7954a26459b3f2e3ca0b1fe78638ef048caaf7f861` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-03-INDUSTRY-AND-VALUE-CHAIN-LIFECYCLE-54481D91FB5D` | A09 | `251c8db009542a5c7d451c8b3dc927d5ad1b5eee8dfe9c79ee420048f0263b2b` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-04-PRODUCT-AND-SKU-LIFECYCLE-E4F58C1DFC7A` | A09 | `9d65634080fbd9e268c1aed1387f427c41dfd3e5237508b66daadf8bd8c326e5` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-05-CHANNEL-BRAND-AND-CUSTOMER-LIFECYCLE-8ACA216F15E0` | A09 | `95dd82538739fe0837c6a1bec786e6a390093f34fb2dd3aa43c279c1ef5f0cb2` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-06-INNOVATION-ITERATION-ELIMINATION-41206929446E` | A09 | `2eff06ca3e6c0db58f4c5ff30cf525faec5c4507c894a8e5929170a607f3f3d8` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-07-INDUSTRIAL-CONVERGENCE-39C8DF8D9BE7` | A09 | `79b8f90f6f38c4b5c575ada1e383e25f332c6d8cc07f7bbcf22925934a47790e` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-08-PORTFOLIO-AND-RESOURCE-ALLOCATION-C0A01DF5DBE2` | A09 | `9526f5bba93b7e73b05e31ebdc4af6a4584c205dfee7fef8a8ac8cf2df3d010a` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-09-SIGNALS-METRICS-AND-EVIDENCE-E069EC5F4CBF` | A09 | `7cd0fbb80a08932c1e4e3aeeff1fdb95ce4ba9c8ed3b59cbf2b3dc92974962bd` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-10-REVIEW-CADENCE-AND-DECISION-GATES-A94CA7FE3D17` | A09 | `02d2ad0fff62d9a60f56b56cd59ea766e3c86ffa7d0a66e04abb975b6b4ef290` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-00-FOUR-LAYER-TWELVE-LOOP-B2539B0CF40F` | A10 | `40063e08c5d578762532e52a6d9ae2b9950a09fe9c5395689e312b8987ff428e` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-01-MARKET-AND-PRODUCT-METHODS-2CFA903DE693` | A10 | `cce5d7aa02d783b22bb7ba748313c60f8c2985b557ce55ce6f7ca078329d3d02` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-02-GROWTH-CONVERSION-METHODS-290CFF1165B9` | A10 | `e35230b49c183bf5ddfa24dd014cbff9fbba23b61806db7dca52e3d6f741202d` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-03-DELIVERY-PROFIT-METHODS-D5813F196677` | A10 | `f5fe0c1b75b2cb4094468bcf5001999a78195f9c4864a1960f0d5794da3479fe` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-04-EXPERIMENT-REVIEW-SYSTEM-F7E88724E83D` | A10 | `6c3ba8045d6b0f74d5aadcf1e6833661e3060ba04cc90ac6bfab188d18b3727b` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-05-OPERATOR-CADENCE-4C5F1782CDB0` | A10 | `e372528d496b665acdbf130768442d11b55bcb9c45c527c97cf40f2ecca8ed78` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-06-LIFECYCLE-AND-PORTFOLIO-METHOD-0BBF2CC81654` | A10 | `f01fc1ae9b797de6a014cb436323f3bc1f52bff5841f5f41862ff1f0c68f777e` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-OPERATING-SYSTEM-00-KNOWLEDGE-MAP-61F51670BCD1` | A11 | `f9b36590c790be3222ce8d37b771368ea1a41de6a8c70fa61359fd6e368e266b` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-OPERATING-SYSTEM-01-METRICS-DICTIONARY-4939977E543C` | A11 | `a337d4fa7bdede28c46a4aa4744eeac34b6f2409f721c37eb81aacb48291a729` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-OPERATIONS-PLAYBOOK-ECOMMERCE-OPERATIONS-PLAYBOOK-3464DE448012` | A12 | `4b00320902ead08895552dd7b703227029e7921a97e081deb35d4f62883c1ae1` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-00-EXPERIENCE-CARD-SCHEMA-F64E6BFFADF4` | A13 | `bf3fcb976220ad2f58325b4f1126de5d6f9510d59f3dd6bf52dc28002f10e3bc` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-01-GROWTH-CONVERSION-PATTERNS-6064A5FC6517` | A13 | `60383bb1bbbde860ecc7617d256d4c4c1b16f03ca5ee65ca29a21c1989ba94d2` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-02-PRODUCT-FULFILLMENT-PATTERNS-8A7A6C26F746` | A13 | `3534bd884322b72d77afa0b192a9c8bdfe3cef1d0d5dddb69cb1a33bd90883c4` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-03-PROFIT-REPURCHASE-PATTERNS-38968C2D44EF` | A13 | `c157f43df5f28b95ce327da2ce194d08a582d2ac25bcbb062f63282205de4b33` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-04-FAILURE-POSTMORTEM-TEMPLATE-9EB67BEBC38D` | A13 | `8ddb8f6df3e5bc1f7554c65a973994e7539f1ab5e318ea04f012cd3d56880c90` | `owner_asserted_only` |
| `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-05-LIFECYCLE-CONVERGENCE-PATTERNS-71CECC244593` | A13 | `63d9ad55d96f3882c2d815cf5924d7ec70cd1b02000ed04d948167999cdc2214` | `owner_asserted_only` |

## 证据解释与缺口

1. A01 的 `user-confirmation.md` 明示 3 项 PAISHU 个人 IP 知识供 internal 使用，并保留合作证明/公开授权缺口；不能证明被提及媒体、政企、培训单位允许对外案例传播。A02、A03、A05、A07、A09–A13 的本地用户需求或方法源可以说明形成链和内部使用语境；没有可识别的权属转让、对 Provider 处理或对外再分发许可文本。A05 的内容要求未来客户分别确认人物、音乐、字体等素材授权，不能倒推当前源文件全权利已清。
2. A04 源件首页写“舒老师文案方法论”“编撰：PAISHU”，正文又将方法归于“舒老师”。编撰/整理不等于原方法、具体表达或引例权利。没有找到舒老师或其权利人的改编、向 SiliconFlow 处理、商业再使用授权。当前只定 `third_party_permission_unknown`，不是违法认定。
3. A06 的 30 个 source_id 含 23 个 WebP、原 PDF、原 ZIP、文本提取及 lineage 清单；它们属于一条分享材料链，不能当 30 个独立授权证据。该资产现有 review 文档 `rag-cards-1645c2198f61__20260925.md` 第 158、179 行明示引用仅证明材料出现，讲者、图像、社群语境及外部再使用权仍未核实；该提示可约束 4 项 active 的复核，但 review 正文不是本次“逐项 active 清权”完成证据。
4. A08 的 12 个来源含 `public-cases.json`、合成案例、规则/验证数据。本批没发现 public cases 所引用底层内容的逐案例使用许可证，`public` 案例标识不等于开放改编/Provider 处理。它与本地生成控制文件混用，因此 `mixed_unknown`。
5. 13 个资产中早期 `README.md` / `GOVERNANCE.md` 仍保留 `review_only`、`current_selection: not_authorized`、`projection_status: not_requested` 候选落盘记录；这些是历史候选阶段描述，与后期 r22 + 正式 80 项 manifest 的现行 active/published 状态不一致。不能用早期候选说明撤销后期发布，也不能用后期发布抹掉候选原始证据。若要修订文档，应另发绑定文件、前态 SHA、历史保留方式和用户授权的治理文字计划，本批不改。

## 精确候选行动（未执行）

- A04：取得权利人身份、原作品版本及明确覆盖“整理/改编、内部知识检索、第三方 Provider 处理、对外再使用”的许可证或授权；若无法取得，制定不含可保护原表达/案例的独立重写方案，逐段比对，不在本审计中自动禁用/删除。
- A06：逐组件列权利人/出处/许可、讲者/图像/社群材料处理边界，与已发布 4 个 ID 的实际引用片段精确映射；从 30 个登记源去重为同一材料链。未补证前不得把这 4 项作为“对外可分发”。
- A08：逐个 public case 取得原出处及可用范围；合成案例须显著保留 synthetic 标记；对 1 个 active ID 的案例引用逐命题核对。
- A01：涉及合作机构/客户的公开案例，逐单位确认可公开名称、项目、成果与引述权限；内部身份知识不因本条被自动判无效。
- 其余 10 个资产中的 36 个 `owner_asserted_only` ID（含前述 A01）：最小化收集来源作者/权利人声明、PAISHU 自创/委托/受让凭据或适用许可证；将“内部整理与检索”“第三方模型处理”“外部分发”做成三项可追溯授权范围。任何 Provider 改写、停用、重发、状态/权限变化须新的精确计划、当前前态、必要备份和平台权限。

## 验收界限

只读 SHA/ID 校验：42/42 现行 MD 与 manifest/r22 一致；13/13 SOURCE_INDEX SHA 真实；56/56 登记 SOURCE 真实 SHA 与索引一致；逐 ID 报告表 42 行唯一、完整 ID 集合 SHA 与冻结结果一致、MD 表格指纹 42/42 与 manifest 匹配。写后 `validate_markdown_first_knowledge_assets.py`：`ok=true`，80 个资产、853 SOURCE、1148 正式 MD 版本、320 索引、0 error；全库旧有风险信号仍是 58 个 third-party insert、1 个 SOURCE 权限差异，本审计没有消除它们。知识架构 Skill 的只读单元测试 20/20 通过。未进行法律意见、向量重新发送、数据库实况查询或 Provider 条款核验，不能把本报告标成 rights-cleared。

<!-- PAISHU_META updated_at=2026-09-29 last_verified_at=2026-09-29 authority_scope=project-governance-evidence source_hash=see-frozen-inputs freshness_status=current supersedes=none superseded_by=none -->

# ACTIVE75 现时性差异复核 · Part 1（26 项）

- `created_at`: `2026-09-29T16:09:31+08:00`
- `updated_at`: `2026-09-29T16:11:49+08:00`
- `last_verified_at`: `2026-09-29T16:09:31+08:00`（仅指**本报告证据**，不刷新正式知识）
- `authority_scope`: `project_governance_evidence`；负责人：PAISHU；执行 Owner：CQO；模式：`REVIEW`；`mutation_authority=false`。
- `source_hash`: `sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`（r22 台账）。
- `freshness_status`: `current_for_bounded_report`；`supersedes`: `none`；`superseded_by`: `none`。
- 冻结前态：`FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` 真 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；`vector-publish-current-manifest.json` 真 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。本报告未改这两个文件。

## 范围、核验法与总判断

从 r22 的 `active_internal_published` 记录中精确排除已在 `NEXT5_CURRENTNESS_INTEGRATED__20260929.md` 核过的 5 个 ID；余下按 `/10_知识文档_KB/` 之前的资产路径、再按完整 ID 升序排序，取位置 `26:52`。本批 26 个完整 ID 去重、升序、每行末尾 LF 的集合 SHA-256 为 `b9e397f78b378723e5f7c6e9d963ca45decc7a7148e12aab2348800cb8a67e64`。**26/26 正式 MD 当前字节 SHA 与 r22 相符；8 个资产中与这 26 项关联的 22 个去重 `(asset, source_id)` 登记源文件真实 SHA 与各自 `SOURCE_INDEX.md` 相符。**这是身份和来源字节核验，不是 26 篇整文的知识有效性或权利批准。

差异复核按命题粒度区分：（1）方法/模板/模拟场景本身静态，但没有本轮独立业务结果，不写“通过现时验证”；（2）平台、法律、工具、经验阈值、课件“当前版”是动态或版本性主张；（3）PAISHU 业务输入状态是内部操作快照，需新的业务台账才能断言仍为现时事实。结果：**1 项法律来源指针版本不足、6 项课程共享的细粒度复审节律风险、2 项内部经营状态快照需要限定日期**；前两类有交叉，不把它们相加为“9 篇失效”。没有正式 status、`last_verified_at`、`review_due_at`、access tier 或向量的改动。

## 实质性差异证据

### E1 · 经营知识总图的法规来源版本不足（1 个 ID 的窄命题）

`ecommerce-operating-system/00_知识源文件_SOURCE/SRC-20260917-001/source-register.md` 的“官方依据”仍把[市场监管总局旧页面](https://www.samr.gov.cn/wljys/gzzd/art/2023/art_09c394cce74f424a8d82dbc4811a11ec.html)作为《网络交易监督管理办法》入口。该页页头是 2021-09-15 发布、只注明 2021-03-15 第 37 号令。市场监管总局[2025-04-03 正式页面](https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2025/art_4b47c79b8d994a42bba4835997688faa.html)页头则明确“根据 2025-03-18 第 101 号令修正”。两页正文可读；这是当前法规**版本身份**上的一方证据差异，与既有 NEXT5 报告已发现的同一修正事实同源，**不是第二个独立新法规发现**。

影响 `KB-51-ECOMMERCE-OPERATING-SYSTEM-00-KNOWLEDGE-MAP-61F51670BCD1` 的“合规门须按使用日复核”（正式 MD 第 111 行）：该检查原则仍可作内部方法，但旧 SOURCE 中的 2021 链接**不能单独证明 2026 年适用的完整修正版条文**。知识地图未列修正前特定处罚数字，不能因来源指针不足推断整文已失效。具体中国境内网络交易合规结论须用修正版逐条核对主体、交易形态与日期；新网页尚未登记 SOURCE，不覆盖原件。

### E2 · AI 课程的内容级时效门短于正式整篇复审日（6 个 ID 共享一源）

`ai-content-engineering-course` 登记源 `SRC-20260917-001-0001`（`.../kb/evidence-register.yml`）的 `ACE-CLAIM-004` 将平台搜索/曝光/成交、SEO/GEO、养号和矩阵经验列为 `needs-refresh`，明写**每 30 天复审**，过期不作当前平台保证；`ACE-CLAIM-005` 将 500 条评论、3 倍均值、30% 完播、3 天养号、500 播放等列为经验讨论起点、非平台规则；`ACE-CLAIM-006` 将 Claude、豆包、飞书、Seedance 等工具的版本、可用性、价格、权限及数据条款列为 `needs-refresh`。这三条登记的最近源审日是 2026-07-29，没有本次可回溯的 30 天刷新记录。

本批 6 份正式 MD 的 `review_due_at` 均为 `2027-03-23`、`last_verified_at=2026-09-23`。**整篇较长复审节律不能覆盖其中需 30 天复核的动态断言。**`course-knowledge` 第 85 行已正确把几个阈值写成课程经验而非平台官方规则；`knowledge-map` 第 69、81 行和 `glossary` 第 59、63 行也保留了适用边界。这些护栏可保留教学结构，但不可据整篇 `active` 推断平台机制/工具能力/阈值仍获证。若制作当前平台操作指令，应取得当期平台/工具一方规则正文、版本/账号/地区条件；本次未发现正式 MD 中声称那些阈值为平台保证，因此未做泛化联网工具逐一搜索或凭摘要推断。

另 `current-source-manifest.yml` 的 2026-07-29 快照登记 PPTX `sha256:a30038766febbc7a9b19e3a69f60c4e39268e266c59ebda1bc028bfb80ccdb2f`、PDF `sha256:a906f6f20a80654392dd4517bdc63f6a3f358412265c677832ed28a37fe36356`，均称 227 页/张。本次只读重算桌面原路径：PDF 仍为登记 SHA；同路径 PPTX 现为 `sha256:785abff131861653fc937b7701173b28ea42f251878bb1b5f458f68d9f0ae9df`（2026-07-31 修改，大小 177743259 字节），ZIP 中 `ppt/slides/slideN.xml` 有 227 个。**页数相同不证明内容逐字同版**；先前权利核验已提示 PPTX 漂移，这里仅把已知漂移纳入课程“当前源”使用边界，不重复声称发现了新版本内容。登记在 `00_知识源文件_SOURCE` 的 6 个本地源字节仍全部匹配，不以桌面路径漂移改写已登记 SOURCE。

### E3 · “当前 PAISHU 无真实电商业务输入”只是内部快照（2 个 ID）

`ecommerce-operating-system` 正式知识地图第 133 行称 PAISHU 当前“真实业务待接入”；`ecommerce-operations-playbook` 第 51–52 行称产品事实、成本/价格、库存、资质、渠道、售后与数据权限均待补充。两者的 SOURCE 登记分别写明 2026-07-29 用户允许教学案例替代、尚无真实商品/业务输入。它支持**当日知识库状态**，但本批没有新经营台账或 PAISHU 重新确认来证明 2026-09-29 仍全部为空。内部使用应写“按 2026-07-29 源登记”，新真实业务决策前查现行 ProductFact、账户和运营台账；不能把缺证据当作 2026-09-29 的实证零业绩，也不能在模拟案例中编业绩。

## 26 项逐 ID 差异结论

`S` = 静态方法/定义/模板，本轮未独立重验业务效果；`C` = 条件化经验/场景，不是实测；`D` = 动态事实或源版本需要限定；`H` = 历史课程/来源快照。`qualified` 只许可按已写边界作内部参考，`hold` 限于标出的现时命题；这些不是正式知识状态。

| 完整 knowledge_id | 正式 MD SHA-256 | source_ids | `last_verified_at` / `review_due_at` | 类型 | 本次现时性差异 / 使用边界 |
| --- | --- | --- | --- | --- | --- |
| `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-00-FOUR-LAYER-TWELVE-LOOP-B2539B0CF40F` | `sha256:40063e08c5d578762532e52a6d9ae2b9950a09fe9c5395689e312b8987ff428e` | `SRC-20260917-001-01` | `2026-09-21` / `2026-12-21` | S | 四层十二环是分析框架；无真实经营结果，框架 `qualified`，效果 `not_independently_reverified`。 |
| `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-01-MARKET-AND-PRODUCT-METHODS-2CFA903DE693` | `sha256:cce5d7aa02d783b22bb7ba748313c60f8c2985b557ce55ce6f7ca078329d3d02` | `SRC-20260917-001-01` | `2026-09-21` / `2026-12-21` | S | 市场/商品诊断为条件方法；具体价格、需求与商品角色须实际源，方法 `qualified`。 |
| `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-02-GROWTH-CONVERSION-METHODS-290CFF1165B9` | `sha256:e35230b49c183bf5ddfa24dd014cbff9fbba23b61806db7dca52e3d6f741202d` | `SRC-20260917-001-01` | `2026-09-20` / `2026-12-20` | S | 漏斗诊断与小步扩量为方法；现行平台规则和实际转化数值另核，方法 `qualified`。 |
| `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-03-DELIVERY-PROFIT-METHODS-D5813F196677` | `sha256:f5fe0c1b75b2cb4094468bcf5001999a78195f9c4864a1960f0d5794da3479fe` | `SRC-20260917-001-01` | `2026-09-21` / `2026-12-21` | S | 履约/利润检查为方法；平台保证金、库存和成本不得从方法推出现时数值，方法 `qualified`。 |
| `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-04-EXPERIMENT-REVIEW-SYSTEM-F7E88724E83D` | `sha256:6c3ba8045d6b0f74d5aadcf1e6833661e3060ba04cc90ac6bfab188d18b3727b` | `SRC-20260917-001-01` | `2026-09-21` / `2026-12-21` | S | 实验、样本、停止门是决策过程；无新实验记录，效果 `not_independently_reverified`。 |
| `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-05-OPERATOR-CADENCE-4C5F1782CDB0` | `sha256:e372528d496b665acdbf130768442d11b55bcb9c45c527c97cf40f2ecca8ed78` | `SRC-20260917-001-01` | `2026-09-20` / `2026-12-20` | S | 运营节律清单保留；当天平台通知/价格/活动须实时查，不从清单推断其值。 |
| `KB-51-ECOMMERCE-OPERATING-METHODOLOGY-06-LIFECYCLE-AND-PORTFOLIO-METHOD-0BBF2CC81654` | `sha256:f01fc1ae9b797de6a014cb436323f3bc1f52bff5841f5f41862ff1f0c68f777e` | `SRC-20260917-001-01` | `2026-09-20` / `2026-12-20` | S | 阶段判断明写缺真实数据仅为 `assumption`；维持此条件，不升级为已观测。 |
| `KB-51-ECOMMERCE-OPERATING-SYSTEM-00-KNOWLEDGE-MAP-61F51670BCD1` | `sha256:f9b36590c790be3222ce8d37b771368ea1a41de6a8c70fa61359fd6e368e266b` | `SRC-20260917-001-01` | `2026-09-21` / `2026-12-21` | S+D | E1 旧法规入口不能代表现行修正版；E3 “真实业务待接入”只作为 2026-07-29 快照。整体方法 `qualified`，现行法规/业务状态 `hold`。 |
| `KB-51-ECOMMERCE-OPERATING-SYSTEM-01-METRICS-DICTIONARY-4939977E543C` | `sha256:a337d4fa7bdede28c46a4aa4744eeac34b6f2409f721c37eb81aacb48291a729` | `SRC-20260917-001-01` | `2026-09-20` / `2026-12-20` | S | 指标定义与目标/观测分离原则可参考；没有当前平台指标口径或真实数据，现时数值 `hold`。 |
| `KB-51-ECOMMERCE-OPERATIONS-PLAYBOOK-ECOMMERCE-OPERATIONS-PLAYBOOK-3464DE448012` | `sha256:4b00320902ead08895552dd7b703227029e7921a97e081deb35d4f62883c1ae1` | `SRC-20260917-001-01` | `2026-09-21` / `2026-12-21` | S+D | SOP 为条件流程；E3 “当前输入均待补充”是旧业务快照。真实平台、商品和账号操作 `hold` 到现时核对。 |
| `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-00-EXPERIENCE-CARD-SCHEMA-F64E6BFFADF4` | `sha256:bf3fcb976220ad2f58325b4f1126de5d6f9510d59f3dd6bf52dc28002f10e3bc` | `SRC-20260917-001-01` | `2026-09-20` / `2026-12-20` | C | 经验卡 schema 是模板；没有观测证据不得升级为 `verified_operational_evidence`。 |
| `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-01-GROWTH-CONVERSION-PATTERNS-6064A5FC6517` | `sha256:60383bb1bbbde860ecc7617d256d4c4c1b16f03ca5ee65ca29a21c1989ba94d2` | `SRC-20260917-001-01` | `2026-09-20` / `2026-12-20` | C | 增长转化卡仍为 `practitioner_heuristic`，无新增店铺观测；经验适用性 `not_independently_reverified`。 |
| `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-02-PRODUCT-FULFILLMENT-PATTERNS-8A7A6C26F746` | `sha256:3534bd884322b72d77afa0b192a9c8bdfe3cef1d0d5dddb69cb1a33bd90883c4` | `SRC-20260917-001-01` | `2026-09-21` / `2026-12-21` | C | 产品/履约模式条件化；真实库存、配送时效和费用需现时输入，结果 `hold`。 |
| `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-03-PROFIT-REPURCHASE-PATTERNS-38968C2D44EF` | `sha256:c157f43df5f28b95ce327da2ce194d08a582d2ac25bcbb062f63282205de4b33` | `SRC-20260917-001-01` | `2026-09-21` / `2026-12-21` | C | ROI/复购诊断为假设卡；没有当期成本、周期与数据，不构成业绩。 |
| `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-04-FAILURE-POSTMORTEM-TEMPLATE-9EB67BEBC38D` | `sha256:8ddb8f6df3e5bc1f7554c65a973994e7539f1ab5e318ea04f012cd3d56880c90` | `SRC-20260917-001-01` | `2026-09-21` / `2026-12-21` | C | 复盘模板静态；须填真实事件/时间窗，未填时不得称已验证规律。 |
| `KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-05-LIFECYCLE-CONVERGENCE-PATTERNS-71CECC244593` | `sha256:63d9ad55d96f3882c2d815cf5924d7ec70cd1b02000ed04d948167999cdc2214` | `SRC-20260917-001-01` | `2026-09-20` / `2026-12-20` | C | 生命周期/融合反例卡条件化；无品类、产业或平台当期数据，不能判真实阶段。 |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-01-PHILOSOPHY-OPERATION-9E005BDB5DC9` | `sha256:039e2215446b650674c09a9a0c82fa70f01889d5ad0a0b3420e49635a51f4b0a` | `SRC-20260917-001-01, SRC-20260917-001-02, SRC-20260917-001-03, SRC-20260917-001-04, SRC-20260917-001-05, SRC-20260917-001-06, SRC-20260917-001-07, SRC-20260917-001-08, SRC-20260917-001-09` | `2026-09-23` / `2027-03-23` | S+H | 经营理念与顾客价值方法为历史资料提炼；不含需更新的具体市场数值，本轮无独立效果验证。 |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-05-APPLICATION-PLAYBOOK-60262F8160E2` | `sha256:d85e6a15010c4efeb63a801bd2ade652ec1501f50b2e2031778434e840b69736` | `SRC-20260917-001-01, SRC-20260917-001-02, SRC-20260917-001-03, SRC-20260917-001-04, SRC-20260917-001-05, SRC-20260917-001-06, SRC-20260917-001-07, SRC-20260917-001-08, SRC-20260917-001-09` | `2026-09-23` / `2027-03-23` | S+H | 分析工作法可作内部模板；任何实例结论须绑定该企业新证据，不从方法推出现时结果。 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-ARCHITECTURE-470A359B9597` | `sha256:c3a5d59d8c9dc1191dcb8be93cd4a676f248d5cebd0d4172417029f8bbd24bb6` | `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004, SRC-20260917-001-0005, SRC-20260917-001-0006` | `2026-09-23` / `2027-03-23` | H+D | 227 页课程结构是 2026-07-29 快照；E2 桌面 PPTX 已漂移，不能称现时逐字同版；平台模块不能跳过短周期复核。 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-KNOWLEDGE-E93DA061578A` | `sha256:26836bdc890a5f124b0c34d32644fea774d770329b81ed4a94cb748b99b1ce3d` | `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004, SRC-20260917-001-0005, SRC-20260917-001-0006` | `2026-09-23` / `2027-03-23` | H+D | 第 85 行把阈值正确限定为课程经验；E2 的当期平台、工具和阈值证据仍 `hold`，课程架构 `qualified`。 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-EXECUTION-PLAYBOOK-D60FAEE4BC54` | `sha256:567754eaef4d8c9046cb13c4ae2da342a753f112f59b44cfa73f8d6dabf387a7` | `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004, SRC-20260917-001-0005, SRC-20260917-001-0006` | `2026-09-23` / `2027-03-23` | S+D | 流程要求平台口径当次复核；E2 不能靠整篇 2027-03-23 复审日替代动态口径。 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-GLOSSARY-D8389F43D982` | `sha256:68075c2459f8c5d1ea1535088708cbd45c52eb4beeafd7e8f83b5b5452598cc2` | `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004, SRC-20260917-001-0005, SRC-20260917-001-0006` | `2026-09-23` / `2027-03-23` | S+D | 术语可作内部定义；平台数据、经验阈值与课程版本条目须按 E2 限定日期。 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-KNOWLEDGE-MAP-278B745875F2` | `sha256:b91b224f8db8b934d4deed40027d4e1dbc425b3227e27e4f96d144208731ee6c` | `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004, SRC-20260917-001-0005, SRC-20260917-001-0006` | `2026-09-23` / `2027-03-23` | H+D | 课程地图及 227 页说明是旧快照；H 模块平台经验已标需复核，具体工具/规则 `hold`。 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-MODULE-C-AI-KNOWLEDGE-BASE-A20D204027D0` | `sha256:9d18d4e5d906f0b3cb2e235a113391749c2c2a10945d9f71f5b98a8079555176` | `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004, SRC-20260917-001-0005, SRC-20260917-001-0006` | `2026-09-23` / `2027-03-23` | S+H | 2026-07-29 PAISHU 自编扩展版，不是原 PPT/PDF 正文；框架可教学，平台/产品/数据应用需当次核验。 |
| `KB-52-ECOMMERCE-SIMULATION-CASE-LIBRARY-CASE-LIBRARY-5335061A6696` | `sha256:6367c9fa2a235f0fb1ed4767d0d607e2924014fd9c8800efd382a77aa2b8ffa6` | `SRC-20260917-001-01` | `2026-09-23` / `2027-03-23` | C | 第 41 行等明确“教学推演、非真实经营结果”；情景未见动态事实待核，结果继续【未观测】。 |
| `KB-52-PERSONAL-OPERATING-GROWTH-COURSE-KNOWLEDGE-MAP-97437483D02C` | `sha256:384f267b2aa0d53f0c7c67005932c192ba45ab50ebb5bb03921f8df763d3348a` | `SRC-20260917-001-01, SRC-20260917-001-02` | `2026-09-23` / `2027-03-23` | S+H | 2026-08-10 整合课件的知识地图；比例须测试、业绩保持待补，未发现可独立更新的当前平台事实。 |

## 验收与下一安全动作

- 本报告只增加治理证据；未改正式 `10_知识文档_KB`、已登记 `00_知识源文件_SOURCE`、四索引、状态、访问级别、数据库、向量、集合、Provider、Portable、Live 或 Current。
- 需要修正时先单独冻结精确目标与 B0：给经营总图登记可读的 2025 修正版来源候选并作条文/适用范围比对；为课程平台经验/工具/阈值设命题级复核门，不用整篇半年日期掩盖；让 PAISHU 的真实业务台账确认或更新“当前无业务”快照。桌面 PPTX 与 PDF 不覆盖已登记 SOURCE；新版本需新来源编号。
- 未证明任何整篇知识失效或获得新的对外使用权；`review_due_at` 不是 `effective_until`。官方网页验证只支持 E1 的版本身份差异，不支持平台账号权限、外部发布或全库有效性结论。

<!-- PAISHU_META created_at=2026-09-29T16:09:31+08:00 updated_at=2026-09-29T16:11:49+08:00 last_verified_at=2026-09-29T16:09:31+08:00 authority_scope=project_governance_evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current_for_bounded_report supersedes=none superseded_by=none -->

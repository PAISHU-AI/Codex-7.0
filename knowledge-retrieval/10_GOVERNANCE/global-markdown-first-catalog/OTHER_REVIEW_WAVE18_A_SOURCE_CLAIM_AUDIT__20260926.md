# `review_other` Wave18 A1–A6 来源与主张审计

- 审计日：2026-09-26（Asia/Shanghai）；模式：`audit`；Owner：`paishu-cio-agent`；`mutation_authority=false`。
- 输入冻结：`OTHER_REVIEW_WAVE18_COORDINATION_BRIEF__20260926.md` SHA-256 `db036ca2dda7124a212800e7bbf5d624a0f3de9f2943f6c72bccc814375e84e2`；r08 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。六个 ID 均为 `review/internal`、`last_verified_at=null`。本报告只判定指定短主张，不代表全文逐句或整库验收。
- 方法：读取六份正式 Markdown 的全部正文及四个资产的 `SOURCE_INDEX.md`；对 17 个关联 SOURCE 实算 SHA-256。对源正文按下文列出的行段核对；外部网页只对明确列出的页面和行段作当次读取。`confidence` 是判定把握，不是真实概率。`use_policy` 只评价主张证据，**不改变**正式 KB 的 `review` 检索禁用状态。

## 冻结对象和 SHA

下表路径均相对 `knowledge-retrieval/`，完整路径前缀与冻结简报一致。

| 号 | 完整 `knowledge_id` | 正式 Markdown 文件 | 实算 SHA-256 |
| --- | --- | --- | --- |
| A1 | `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-RAG-CARDS-A3AE97A6D779` | `50-方法论与交付层/51-方法论与已验证规律/business-format-and-value-chain-boundary/10_知识文档_KB/rag-cards-a3ae97a6d779__20260917.md` | `f37a48862b42d75a9c9cf899fa25f88929b51a927f5449bf2236d13cd4b3b64b` |
| A2 | `KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-02-CASE-SCHEMA-AND-EVIDENCE-3BDD5D5FA29C` | `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench/10_知识文档_KB/02-case-schema-and-evidence-3bdd5d5fa29c__20260917.md` | `6eb68d955cc5a2ce01c7cab835261caee1a240530cd2f2557c58d71e727d77df` |
| A3 | `KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-03-HEALTHCARE-BOUNDARY-C63B6A02B6C9` | `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench/10_知识文档_KB/03-healthcare-boundary-c63b6a02b6c9__20260917.md` | `9900ddbf5e50bb0e39f81ef6bc93e77e19d650b9ec0c8ebbf74c286d05de48b3` |
| A4 | `KB-52-PERSONAL-OPERATING-GROWTH-COURSE-GAPS-REGISTER-0DA0ECC27866` | `50-方法论与交付层/52-课程与交付资料/personal-operating-growth-course/10_知识文档_KB/gaps-register-0da0ecc27866__20260917.md` | `e819f60a33952a5ea88d0f4d3c7fb19c9328854a30c98f2033b565c61b1495fa` |
| A5 | `KB-52-PERSONAL-OPERATING-GROWTH-COURSE-RAG-CARDS-462A04BC743D` | `50-方法论与交付层/52-课程与交付资料/personal-operating-growth-course/10_知识文档_KB/rag-cards-462a04bc743d__20260917.md` | `1abdd43a53a73fb3d09d1c0c7c5d5af770fe9551b131ce9a405fb784ba4af5f2` |
| A6 | `KB-65-ECOMMERCE-SIX-BLADES-COMPLIANCE-REFERENCE-ED6C8CD904EE` | `60-AI能力层/65-AI工作流与智能体协作/ecommerce-six-blades/10_知识文档_KB/compliance-reference-ed6c8cd904ee__20260917.md` | `6465fed6e7ba879cc769ae14a5cdf65babc256f3c8c4f0bf2388bb09b43f2e80` |

## SOURCE 指纹和材料性质

各 SOURCE ID 仅在所属资产内解析；相同尾号不是全局同一对象。17/17 实算 SHA 与四份资产 `SOURCE_INDEX.md` 和冻结简报相符。路径前缀均为对应资产的 `00_知识源文件_SOURCE/SRC-20260917-001/`。

| 资产 | 登记 SOURCE ID、相对尾路径、实算 SHA-256 | 性质和读取范围 |
| --- | --- | --- |
| 业态边界 | `SRC-20260917-001-01` `user-definition-2026-08-05.md` `c07978cb4186526bce69738b771e0e402cd7cd80c6df1a405334c8a9cf6400ad` | 用户提供的受控定义；读 L1–23。可证用户方法的原意，非行业独立研究。 |
| 业态工作台 | `SRC-20260917-001-0001` `06_RESEARCH/business-format-strategy-workbench/cases/public-cases.json` `bd35c7b7899320c2112eb441136826bd45b504b13d0de6b2bd2907dd7fc0a0a6` | 12 个公开公司披露的结构化**整理卡**；读 L1–180 与健康记录 L300–末尾的定位字段。不是 12 份 SEC 原件。 |
| 同上 | `SRC-20260917-001-0002` `.../cases/synthetic-boundary-cases.json` `f455e1e2eb5113e91fcb27d125d08f49d26a510125d7b5dfe04c5ad9a718c4b6` | 12 个明确 `synthetic=true`、E0 的教学边界用例；读 L1–104。不可写成真实公司案例。 |
| 同上 | `SRC-20260917-001-0003` `.../governance/closure-matrix-20260806.md` `8c7576042d715082baeb97db2acbc82d4018f5f7637ea3f4f8a70c7bc795044f` | 内部收敛矩阵；核结构与风险字段，不当作上游业务事实。 |
| 同上 | `SRC-20260917-001-0004` `.../governance/closure-plan-20260806.json` `56494dfdb0bbef2ed02fce2a83ce794e8f0764fec234e81515ea32d71b009034` | 内部计划；核结构/类型，非外部原件。 |
| 同上 | `SRC-20260917-001-0005` `.../governance/direct-request.json` `68e10a020ec10520b77de5480f6f75378f867c30a2e01cbf42f6374aab4173c8` | 内部需求记录；核结构/类型，非外部原件。 |
| 同上 | `SRC-20260917-001-0006` `.../governance/evaluation-manifest.json` `098a2ea06c8f8f67fa84f1a8af13b8782f2fb487e44553938be1dcbecebd29a7` | 内部评测清单；核结构/类型。 |
| 同上 | `SRC-20260917-001-0007` `.../governance/evaluation-result.json` `128e114b90a762511454f7d200a1a1abd41c70ac5d33d5ecbd75e91457e6fcef` | 内部评测结果；核结构/类型，不能替代外部业务证据。 |
| 同上 | `SRC-20260917-001-0008` `.../governance/evaluation-rubric.json` `11d180c9b0071bbf56b5330e6153f3058b2425dfab249d2b07191f662823eb0c` | 内部评测规则；核结构/类型。 |
| 同上 | `SRC-20260917-001-0009` `.../governance/external-apply-plan-20260806.json` `a3a85911afebcea9fd681d34a9a1f3c3dd66fddb4b1c533db6d90c9c01372835` | 内部应用计划；核结构/类型。 |
| 同上 | `SRC-20260917-001-0010` `.../governance/source-to-skill-map.json` `0e02776261bc0a0408f4456d7b2e99abee0bb7b8504c0c1e7c20f4abec4b8784` | 内部映射；核结构/类型。 |
| 同上 | `SRC-20260917-001-0011` `.../source/source-registry.json` `7fb8f22c6cb67ddda563a05ccee153cec59d9533cc46f3142d68e4b4bff2898f` | 外部第一方 URL **登记表**；读 L1–170 及健康源条目。仅有 URL 与 `verified` 字段，不能证明页面正文当次已读。 |
| 同上 | `SRC-20260917-001-0012` `.../validation.md` `3d7f9495fd9af729cc1604ceab61dd7862527d3a95c0e99e997d46217accc891` | 历史本地验证收据；读 L48–59。可证当时记载的测试，不能证明 2026-09-26 当前状态。 |
| 增长课程 | `SRC-20260917-001-01` `source-manifest.yml` `7425228b4a9b92a084862c09688257077135cc7a841a00ca5179b22624748549` | 登记/QA 清单；读 L1–26。其 L14–16 明言旧收据正文哈希与现文件不一致。 |
| 同上 | `SRC-20260917-001-02` `从能力到增长系统-整合课件全文-v1.0.md` `67e46ebffdd776af33afc2b3f3a983149ffc62670a789bbe1988156dee5f0ca2` | 914 行清洗整合课件；按 A4/A5 列出的章节与行号读取。原始采访/客户指标和第三方效果研究未登记。 |
| 六刀 | `SRC-20260917-001-0001` `02_SOP/ecommerce-six-blades/kb/LICENSE` `5a3b9ec53543e3e2f7c3bb4606eb7b573e8dd0b4ce56bc46e785a532d2a0a06c` | PAISHU 自有材料许可声明 L1–6；明确第三方法律、平台规则和链接各守其权利。不是法规文本。 |
| 同上 | `SRC-20260917-001-0002` `02_SOP/ecommerce-six-blades/source/电商内容组合拳.md` `d69fda9513a05ac1266c2a36ada99b8a0edd0fc4044312839eb89475fbf6ac2b` | 内部方法原稿 676 行；读 L438–477、L493–555、L632–666。其静态“违规词”规则不是现行法规或平台规则。 |

## C/E 主张判定

| ID / C | 短可复核主张与定位 | E：实际读到的支持和边界 | 判定 / 置信度 / `use_policy` |
| --- | --- | --- | --- |
| A1 C1 | BF-Q001/002：业态是经营组合，不等于上下游（MD L38–55）。 | E1：用户原定义 L7–17 基本逐义支持；这是 PAISHU 的术语口径，不是外部标准核验。 | `supported / high / qualified`：可作“用户定义的分析口径”，不能升格为行业统一定义。 |
| A1 C2 | BF-Q003/004：服装门店/电商直播可同处销售环节；新业态需稳定重组（MD L58–75）。 | E2：用户原定义 L16–21 给同类例子；“稳定重组”是卡片增加的条件化判断，源文未给测量标准。 | `partial / medium / qualified`：仅作教学分类假设，真实企业需另证。 |
| A1 C3 | BF-Q005：陌生业务先查客户、供给、交易、渠道，缺资料不补造（MD L78–84）。 | E3：源文 L9–17 给组成要素；卡片加入的先后顺序是方法建议。 | `supported / medium / qualified`：限内部方法，不证明个案分类正确。 |
| A2 C1 | E0–E4 是用途边界，E2 公司自述不能证明效果或因果（MD L37–47）。 | E4：公开案例 JSON L12–15 规定 E2 禁止因果；合成 JSON L1–5 明示 E0；登记表 L4–8 否认公司披露是独立验证。E3/E4 的具体等级定义来自本地设计，非外部正式分级。 | `partial / medium / qualified`：可作内部证据分级设计，不能声称有统一权威等级。 |
| A2 C2 | 公开案例字段必须记录公司、业务线、地区、期间、来源和未知项（MD L49–64）。 | E5：公开案例 JSON L17–44 给 Walmart 一例的字段和禁止推断；12 例是内部整理卡。2025 年 Walmart SEC 10-K [原页](https://www.sec.gov/Archives/edgar/data/104169/000010416925000021/wmt-20250131.htm) 当次读到 L200–224、L252，支持门店、电商、当日取货/配送的窄事实；未逐一打开另外 11 份公司原始披露。 | `partial / medium / qualified`：字段协议可内部沿用；12/12 `verified` 不得据此视作本轮外部复核完成。 |
| A2 C3 | `synthetic-boundary-cases` 也可证明真实业态（潜在混用）。 | E6：合成 JSON L1–5 明写 `synthetic=true`、E0，L8–101 均是设定情境。 | `refuted / high / exclude`：只能用于边界测试/教学，任何真实公司、行业绩效或医疗事实都不能从中提取。 |
| A3 C1 | 大健康可按医疗服务、医药零售/履约、互联网医疗/健康管理拆分（MD L37–45）。 | E7：公开案例 JSON L300–末尾仅列 CVS、Teladoc 的公司整理画像；合成 JSON L80–101 给教学反例。未读取两家公司 SEC 原件正文、许可证或地区监管资料。 | `partial / medium / hold`：可留内部假设；具体公司经营与法律分类需第一方原文及医疗/合规责任人复核。 |
| A3 C2 | 不处理可识别健康信息、不提供诊断用药、E4 仅取授权聚合/去标识指标（MD L47–57）。 | E8：这是本地保守操作边界；合成 JSON L80–101 与公开案例全局禁项 L12–15 一致，但均非隐私法或临床指南。 | `supported / medium / qualified`：可作更严格的内部自限规则；不得用来判断医疗或隐私法已合规。 |
| A4 C1 | 课件有九个具体待补字段、总计十处方括号标记（MD L40–58）。 | E9：课程原文 L41、184、257、490、522、568、602、674、686、729，共十处；L41 为规则说明，余九处是具体待补。manifest L22–25 同口径。 | `supported / high / qualified`：只证明 2026-08-10 清洗课件该版本的文本计数，不代表今日业务缺口已关闭或仍适用。 |
| A4 C2 | 缺口需真实业务证据和责任人确认（MD L50–62）。 | E10：九项对应课程原文位置；关闭规则属本地治理建议。MD L62 仍指旧 `metadata.yml` 与源文/向量同步，而本候选现为 Markdown-first `review`，执行路径需另行重写。 | `partial / medium / qualified`：保留补证门槛；不得照 L62 直接执行旧布局或向量操作。 |
| A5 C1 | 两段乘法是增长诊断，非收入/ROI 公式（MD L45–50）。 | E11：课程原文 L74–86 将乘法明定为诊断表达；未附估计系数、实验或业务数据。 | `supported / high / qualified`：可讲“课程内的诊断框架”，不能预测量化收益。 |
| A5 C2 | 12 张问答覆盖人群、内容、AI、指标、30 天计划（MD L38–120）。 | E12：课件 L128–205、L305–396、L439–540、L547–607、L707–913 有对应章节；内容是内部课程方法和建议，没有独立结果验证。卡内嵌 `status: active`、`confidence: 高` 与正式前言 `review/pending_review` 冲突（MD L7–20、L43 等）。 | `partial / medium / hold`：仅可作为待审教学材料；不得让内嵌 active/高置信度覆盖正式治理状态或作为“已验证增长规律”。 |
| A6 C1 | 静态词表只做预筛，发布前逐地区、平台、品类和商业属性核当次规则（MD L37–46、L63–108）。 | E13：六刀原稿 L438–477 有静态词表且承认非 100%；PAISHU LICENSE L3–6 限自有材料权利。市场监管总局 [广告法原页](https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/fgs/art/2023/art_5474cf75173c45d6a0379730fb4e8d97.html) 本轮读 L45–61、L76–161；[互联网广告管理办法官方 PDF](https://www.samr.gov.cn/cms_files/filemanager/1647978232/attach/20234/W020230320579023662253.pdf?fileName=W020230320579023662253.pdf) 读第 1–3 页；[执法指南（一）](https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/ggjgs/art/2026/art_75bdff5f79d047d287f795c205c78d3b.html) 读 L0–55。它们支持“需核适用性”，不证明某脚本合规。 | `supported / medium / qualified`：只作内部升级/转审程序，高风险法律适用判断不可标 `usable`。 |
| A6 C2 | MD L48–60 七个链接都是当前可读且覆盖适用规则。 | E14：前三个 SAMR 法规/指南页当次可读，且指南页面写成文 2025-06-19、公布 2025-12-29；抖音电商学习首页可读，但只是入口，不是具体条款。小红书学习主页本轮返回 Internal Error，helper/detail/1291 与蒲公英 FAQ 返回零行动态页；未读到其规则正文。 | `partial / medium / hold`：七入口整体的“2026-07-17 已复核”无法由本次网页状态追认；不得表述为当前完整规则清单。 |

## 时效、权利与敏感边界

- 历史与当前：A1 源文本形成于 2026-08-05；A4/A5 课件及自检日期为 2026-08-10；A2/A3 工作台登记观察日为 2026-08-05；A6 链接清单声称 2026-07-17 复核。本轮只刷新了上述来源的**审计观察**，没有改变任何正式 `last_verified_at`。`review_due_at=2026-09-17` 使六卡待复核，不自动证明失效。
- 原件层级：A1 用户原文；A4/A5 内部清洗课件及 manifest；A2/A3 公司年报 URL 的内部登记与公开案例整理 JSON，加一份实读 Walmart 10-K；A6 自有方法/许可文本与本轮单独读取的官方法规网页。没有把内部登记 JSON、搜索摘要、转载或 LICENSE 充作法规/公司原件。
- 权利：四资产均 `internal`；A1 用户提供原文、A4/A5 PAISHU 内部课件、A6 LICENSE 声明 PAISHU 自有执行材料，A2/A3 的 SEC 公司披露和政府/平台页面仍各有原权利。未见授权把第三方全文、平台页面或公司披露大段复制入公开产品；公开短事实须保留归因与链接。A3 不含个体病历等原始敏感数据，但健康业务用途属于高风险；A4/A5 的客户和讲师案例仍需真实素材及公开许可。未作法定版权结论。
- 法规时效：本轮没有证明广告法/办法/指南之后不存在其他修订或适用规则；指南 L43–45 自称供执法参考，不能当发布批准。小红书动态入口的零行与错误仅是访问限制，不能推断网站无规则。

## 未核范围与下一动作

1. A2/A3：逐一读取 `public-cases.json` 其余 11 份对应第一方披露，核公司/业务线/地区/期间和更新状态；健康两例再由医疗、隐私、合规责任人判适用边界。合成 12 例始终保持 E0 教学标签。再审公开引用权利与长文复制限制。
2. A4/A5：由课程负责人确认九个缺口今天是否仍未关闭，并提供业务数据、讲师经历和案例授权。修正文内 `active`、`confidence: 高` 与正式 `review` 冲突的候选方案，L62 旧 `metadata.yml`/向量关闭规则须先设计 Markdown-first 事务；本报告不改卡。
3. A6：在具体发布任务中确定地区、平台、账号、商品和广告属性；由责任人进入平台可读的**具体条款**，记录日期、版本、审查人及适用结论。小红书三个动态/错误入口需通过官方交互界面另核，不能沿用零行结果。涉及医疗、药品、金融、教育、招商等交专业审查。
4. 六卡下一步均是独立接受报告、修订计划及权利/时效复核；`review`、`internal`、正式 KB/SOURCE/四索引、r08、数据库、向量和运行时均未变。A1–A6 的材料内审计完成，不声称知识库全局闭环。

<!-- PAISHU_META created_at=2026-09-26 updated_at=2026-09-26 last_verified_at=2026-09-26 authority_scope=project-governance-evidence source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->

# 健康 r09 Next23：CIO 有界审计集成验收（2026-09-26）

本报告仅验收 23 个 `review/internal` 代表主张的证据边界，`mutation_authority=false`。冻结选择 [`HEALTH_R09_NEXT23_SELECTION__20260926.md`](HEALTH_R09_NEXT23_SELECTION__20260926.md) SHA-256 `4fb218ea2383f7dddb6ee0656a936ece71609eb7a3898b873251dc11ca41194b`；前态健康 r09 JSON SHA-256 `5302fe82290c5e6201682a1e9cc5370866abcc400d61a9512ca4709fe1f8f30a`；全库 r08 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。A/B/C 分别独占 7/8/8 条，完整 ID 零交集；各报告已由 Primary 全文检查并实算 SHA-256：

| 子报告 | SHA-256 | 目标 |
| --- | --- | ---: |
| [`A`](HEALTH_R09_NEXT23_A_SOURCE_CLAIM_AUDIT__20260926.md) | `30eaf67e7e951723f91d72436bff3619efb9d8c6ddd6df8089230d700fb3f8d9` | 7 |
| [`B`](HEALTH_R09_NEXT23_B_SOURCE_CLAIM_AUDIT__20260926.md) | `102051b8e80f43ba94270fe734177d85c919b94e158a820675cc2b9e4d781cfe` | 8 |
| [`C`](HEALTH_R09_NEXT23_C_SOURCE_CLAIM_AUDIT__20260926.md) | `230c41144318f2eadf4e7336f3d7ab069e21c458bedf2c4b4f2d3133ce0f57f1` | 8 |

三报告均列当前 MD、登记 SOURCE 真 SHA、主张位置、实际读到的外部正文/不可读状态、版次、时点、权利风险和未核范围；23 份正式 MD 与 23 个登记 SOURCE 关联的现存字节与冻结表 46/46 相符。外部网页公开可读不改变正式 `access_tier=internal`；登记 SOURCE 转写完整不证明旧 PDF 同字节。一方后发政策可检验窄子命题，不能倒填旧研报的当时依据。券商、咨询、平台数据、IBM/艾媒商业报告的许可均未取得；`rights_checked=true` 只表示逐条审了风险，不是许可。三个报告没有 `usable` 高风险结论，也没有把原件缺失当全部目标的统一完成门。

## 逐 ID 验收与台账承接

`claim_evidence` 表示“有直接外部正文核了原代表主张的某个拆分子命题”，不表示原句整体成立；`same_version` 只在真正读到并比对一方同版原报告时为真。以下 23 项 `same_version` 均 `null`，整文现时适用、版权许可与 Owner 正式接受亦均未建立。表内短 ID 均加前缀 `KB-71-HEALTH-REPORT-`，报告定位按文件实际行号。

| 序/报告行 | ID 后缀 | 有界结论与使用边界 | `claim_evidence` | 最小未闭门 |
| --- | --- | --- | --- | --- |
| A01 L7–12 | `4E7A066F3B67` | 强免采购改革方向窄 `qualified`；300 亿规模/企业收益 `hold`；当现时投资事实 `exclude` | true | 各地执行、销售底表、方正原版与许可。 |
| A02 L14–19 | `635CB809EE22` | 监管宣称边界窄 `qualified`；该产品具体批号/功能/疗效 `hold`；治疗化改写 `exclude` | null | 官方产品注册档案与临床证据。 |
| A03 L21–26 | `8B450D5A3395` | 2020 瑞信前瞻为意见；量化结果 `hold`，作现时荐股 `exclude` | null | 瑞信同版、公司年报与收益口径。 |
| A04 L28–33 | `9D4B99965459` | 七普 18.7% 仅 2020 基准窄 `qualified`；错置为 2021 `exclude`；智能养老规模 `hold` | true | 咨询市场定义、2022 实绩与现时数据。 |
| A05 L35–40 | `B6723BCFD944` | VR 普遍疗效与缩短疗程 `hold`；当已证疗效 `exclude` | null | 指定产品/病种的原始试验与适应证。 |
| A06 L42–47 | `A4CE91C23584` | 2009–2011 8500 亿目标与财政后验 12471 亿新增投入可窄历史 `qualified`；当 2026 数字 `exclude` | true | 2009 原政策正文、商业收益证据。 |
| A07 L49–54 | `D8EB5C643BB9` | IBM 约 200 人调查出处窄 `qualified`；16% 原表 `hold`；把意向当实施率 `exclude` | true | IBM 原报告图表/问法和实施率。 |
| B08 L5–8 | `12615B4E43A0` | 养老金实际增配量 `hold`；旧券商利好观点非事实 | null | 原周报、人社/社保基金仓位底表。 |
| B09 L10–13 | `3152723209C7` | 千亿为 2018 预测；以 2020 已兑现表述 `exclude`，后发 4.3 亿仅限财政站所载分析 | true | 金融监管原始保费序列、原预测模型。 |
| B10 L15–19 | `3FD961ED377D` | 2019-03-29 政策晚于 03-11 研报；后续方向窄 `qualified`，不回填当时证据 | true | 当时政策原文及逐项落地/废改。 |
| B11 L21–25 | `58CB231C7174` | 2020 人口结构窄 `qualified`；人口必然推动商业需求 `hold` | true | 需求、支付、采用和盈利原表。 |
| B12 L27–30 | `75406676CAA5` | 2022 十万亿/15% 为混合机构旧预测，兑现 `hold` | null | 艾媒/前瞻原表与同口径实绩。 |
| B13 L32–36 | `4DBBCDC224A1` | 2050/2055 数字为模型预测，不作现值；原模型未读 `hold` | null | 基准年、年龄阈值、消费价格口径。 |
| B14 L38–42 | `88CBC0682FA1` | 交易所后发公告纠正“素和潍”OCR 为“亲和源”，错名原句 `exclude`；窄交易 `qualified` | true | 2016/2017 交割、年报收入原表与原研报。 |
| B15 L44–47 | `99B52B013697` | 民营养老缓解缺口的因果 `hold`；投资窗口仅观点 | null | 服务供需、效果对照与原研报。 |
| C16 L7–11 | `24F25DD9E353` | 2019 阿里样本销售/销量原底表不可读，`hold` | null | 券商同版、平台方法与样本。 |
| C17 L13–17 | `5BEC464980E2` | 艾媒 2020 原站曾发布 2019 2227 亿和 2021 3307 亿预测，归因窄 `qualified`；预测非实绩 | true | 旧 50 页版身份/方法、同口径后验值与许可。 |
| C18 L19–23 | `6E695963FF6A` | 欧睿 442→2376 亿元/全球第二原表未读，`hold` | null | 品类、汇率、销售层级与欧睿原表。 |
| C19 L25–29 | `6ECF40F23E67` | “介于食品药品之间”若作法律分类属 `misleading/exclude`；官方明确保健食品是食品 | true | 正式使用时以现行权威法规另审改写。 |
| C20 L31–35 | `710BFAFB3D1B` | PDF 镜像文本层有“亿元/亿美元”矛盾，原图未视觉核，`insufficient/hold` | null | 可视原图、信达勘误与欧睿原表。 |
| C21 L37–41 | `7386BB0A56D3` | 188 亿美元/1315 亿元原表未读 `hold`；“防御性”投资意见非事实 | null | 欧睿定义、汇率、信达同版。 |
| C22 L43–47 | `876D553F86DE` | 平台标题/属性标签不证助眠疗效或全市场，原方法/底表缺 `hold` | null | 魔镜 2022 同版方法、平台数据、临床门。 |
| C23 L49–53 | `41C44B34CF77` | 2018 1627 亿元/9.1% 增长预测原表未读 `hold` | null | 原统计类别、基期与 2023 实绩。 |

以上仅 10 项的某个拆分子命题有直接外部正文证据，13 项代表核心数字/疗效/因果没有达到外证字段门槛。`claim_evidence=null` 不是“未审”：23/23 已逐 ID 审阅来源身份、主张/时点和权利；其中 13 项是审后仍无足够直接主张证据。23 项全部保持整体 `review/hold`，`rights_checked=true` 是风险识别而非授权，`first_party_version_checked=null` 是一方旧同版身份未建立，`original_byte_match` 不被新版或镜像升级。没有任何 `active`、对外发布或现行医疗/法律/金融建议候选。

## 接受边界与后续验证

Primary 核验三报告的完整 ID、SHA、来源读取范围和合法 verdict/confidence/use_policy；未发现需重派的相互矛盾标签，所有原句 `misleading` 的使用策略为 `exclude`。下一机器台账 r10 只能把这 23 个 ID 加入“有界逐项审过”排重，且只按上表的 10 项设置 `representative_claim_checked=true`；其余保留 `null`。`first_party_version_checked` 本批 +0，`rights_checked` +23（不是许可），`current_applicability_checked` 与 `owner_accepted` 均不变化。所有非本批 536 条 record 必须深度相等。正式资产/索引/服务均禁写，Root 独占全库控制页和任何正式处置门禁。

<!-- PAISHU_META created_at=2026-09-26T19:57:38+08:00 updated_at=2026-09-26T19:57:38+08:00 last_verified_at=2026-09-26T19:57:38+08:00 authority_scope=project source_hash=sha256:5302fe82290c5e6201682a1e9cc5370866abcc400d61a9512ca4709fe1f8f30a freshness_status=blocked-review supersedes=none superseded_by=none -->

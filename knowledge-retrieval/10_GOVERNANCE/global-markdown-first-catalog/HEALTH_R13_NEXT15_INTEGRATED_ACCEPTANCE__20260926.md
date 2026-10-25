# 健康 r13 Next15：CIO 有界来源／主张审计集成验收（2026-09-26）

本报告仅验收 15 个 `review/internal` 完整 ID 的代表主张、来源身份／时点和权利风险；`mutation_authority=false`。冻结选择 `HEALTH_R13_NEXT15_SELECTION__20260926.md` 真 SHA-256 `a5004f47c34bff03514cbe4f7b10f9ead589d7d901193810c9ccb8cf70965928`，r13 JSON 前态真 SHA-256 `b760b7bd2279f447b1adc32043a294e14bf01f2e05d0ced0989d551a2dbf1e5f`。A/B/C 各五个完整 ID、互斥且与既审 176 ID 零交集；Primary 已逐节阅读并接受三份报告，未以子 Agent 完成代替验收。

| 子报告 | 最终真 SHA-256 | 目标 |
| --- | --- | ---: |
| `HEALTH_R13_NEXT15_A_SOURCE_CLAIM_AUDIT__20260926.md` | `1f342ba316be29710e167e1de7b3879f8dc7f4c7086dca1620eb363b74300508` | 5 |
| `HEALTH_R13_NEXT15_B_SOURCE_CLAIM_AUDIT__20260926.md` | `c7ea931f846feb47237b071036e3991ae532cc06f85afa49625fec1c7bbeac92` | 5 |
| `HEALTH_R13_NEXT15_C_SOURCE_CLAIM_AUDIT__20260926.md` | `9923c59d0b964fe81b4c2028d04add3edccbe71047c2f18f4ea1da70b87a0b13` | 5 |

Primary 复算三报告的 15/15 完整 ID、30/30 当前正式 MD／登记 SOURCE SHA，均与冻结简报及 r13 相符。正式 `status=review`、`access_tier=internal` 不变；外部网页可公开访问不改变正式层级。历史 SOURCE 是 Markdown 转写，不冒称旧 PDF 同字节；较晚的一方资料只支持自身时点，不能倒填旧研报当时的同版依据。权利风险已审不等于全文复制、转载、商业使用或模型外送许可。

## 逐 ID 判定与可用边界

表中短 ID 均加 `KB-71-HEALTH-REPORT-` 前缀。`claim_evidence=true` 仅指某个拆分子命题受外部一方正文直接定点测试，可支持、限制或排除该子命题；不表示整句、整文或现时适用性通过。15 项第三方旧报告的一方同版身份均未建立，`first_party_version_checked` 均保持 `null`。每行标注的是子报告中完整 ID 的身份行及判断行，可机器重算。

| 序／报告行 | ID 后缀 | 有界结论、用途与最小未闭门 | `claim_evidence` |
| --- | --- | --- | --- |
| A01 L5–11 | `E8D7355F4C50` | 友邦发行方正文窄证 2023 两产品推出 `qualified`；市场热情、份额与现时销售无量化底表 `hold`。需监管登记及销量／权利。 | true |
| A02 L13–18 | `F4FE944C7E28` | 孕期补充品 600 亿、21.8%、2026 预测与约 90% 使用率未得原表；OCR“909%”污染，医学建议 `hold`。需图页／样本／卫健正文。 | null |
| A03 L20–25 | `F65839271FF9` | 2019 未婚人数／城市单身率、2025 性别预测均未得同口径表 `hold`；已读七普年龄结构不证明婚姻表。需原统计交叉表。 | null |
| A04 L27–32 | `F6DDBFAC0780` | 2020 理财 6024 只及收益率缺登记原表 `hold`；“养老理财增长”是历史意见，不作 2026 投资结论。需同版统计及监管分类。 | null |
| A05 L34–39 | `EE05AA1F4B50` | 红杉 2019 消费力爆发是预测；66%／92% 是未核方法的城市调查，不能外推全国 `hold`。需原问卷／样本／许可。 | null |
| B06 L9–15 | `D7DF43B37CA6` | 5–6 亿头及价格为旧投资推演；已读 2021 假疫苗通知不证 2026 疫苗批准状态，原市场模型 `hold`。需时点存栏与现行兽药审批。 | null |
| B07 L17–23 | `C8CD7112AF5F` | 2015 养老 4 万亿缺原表；“爆发前夜”是意见。正式卡 `publisher: 京东` 与已读转写署银河证券冲突，标题比喻不能作原发归属，原归属 `exclude`。需同版首页／数据，正式纠错另起授权。 | null |
| B08 L25–31 | `BC8C7FA30DC3` | 法规窄证 OTC 免医师处方类别 `qualified`；“类别即保证所有个药疗效与安全” `misleading/exclude`。需逐药批准说明书／临床资料及现行法效力。 | true |
| B09 L33–39 | `AE1B072791BA` | 中国 2016 注册／备案双轨窄 `qualified`；与美国制度同构及备案导致增长的因果 `misleading/exclude`；旧市场年表 `hold`。需原表、同版报告、现行制度。 | true |
| B10 L41–47 | `AF8B905F4891` | 非营养素“2022版”为征求稿，不可冒正式目录 `misleading/exclude`；2023 营养目录发布窄 `qualified`；平台关键词／评论非疗效 `hold`。需魔镜原方法、产品备案与权利。 | true |
| C11 L7–13 | `B04D26485805` | 罗兰贝格原站窄证其曾估 2015 市场约 1200 亿 `qualified`，不证官方规模或 2026 实值。需原图表与市场定义。 | true |
| C12 L15–22 | `DB901956E3FC` | 公司招股说明书窄证历史合同生产为主 `partial/hold`；2015–17 出口第二无商会排名底表。需年度排名及现期披露。 | true |
| C13 L24–30 | `F0852435024B` | 公司 2018 产能 19.70 万吨／产量 23.7 万吨与券商 20.3 万吨未对齐时点／定义，全球第三及份额 `insufficient/hold`。需同版图表和行业分母。 | null |
| C14 L32–38 | `F03E925C7665` | 吉林省一方吉政发〔2010〕19号窄证 2012／2015／2020 是政策目标 `qualified`，不证实现或 2026 现行效力。需各年统计／效力状态。 | true |
| C15 L40–46 | `F2FBD96A0EC8` | 印度官方页仅可达查询入口，未读出 2010 药品市场／出口原表；14–16% 是旧预测，`insufficient/hold`。需精确商品、财年、币种和原图。 | null |

本批有 **7 项**获得某拆分子命题的直接外部正文定点证据，另 **8 项**虽完成本 ID 审阅仍缺直接代表主张证据；15 项均完成有限权利风险审阅，**0 项**取得第三方报告全文再用许可或旧原件同版确认。`insufficient/disputed/not_factual` 使用 `confidence=not_assessed`；`misleading/refuted` 的原命题 `use_policy=exclude`，各报告没有高影响 `usable`。A/B/C 原文中对预测、样本、指标分母和已读范围的限定继续生效。

可行动候选仅为后续受控修订准备，不是本批写入授权：`C8CD7112AF5F` 正式 MD 前态 SHA `4d1460d004b34252fd5c9f46fe2f54657206a880d487a0878967a667a3ee94d4` 的 `publisher` 字段需核同版首页后纠错；`AF8B905F4891` 正式 MD 前态 SHA `dcb07527244c026746a0c126c5e0581a028364e13fbc09ec0dc448805b48089a` 的“2022正式目录”解释需核语境并作精确改写候选。两者仍须 Owner 对目标、前态哈希、备份／权限／权利与检验门单独接受。其他数值／投资／医学说法不以一方邻接资料填空。

## r14 台账边界

r14 仅允许以上 15 完整 ID 的记录改变，其他 544 条深度相等；`representative_claim_checked` +7、`first_party_version_checked` +0、`rights_checked` +15，排重已审 176→191。`current_applicability_checked`、`owner_accepted` 均不动；整文适用、外部版权许可、原版字节和正式 active 均未达门。正式 KB/SOURCE/四索引、status/access、数据库／向量、Provider／Portable／Live／Current 不写；Root 独占总控与正式处置。

<!-- PAISHU_META created_at=2026-09-26T22:20:46+08:00 updated_at=2026-09-26T22:20:46+08:00 last_verified_at=2026-09-26T22:20:46+08:00 authority_scope=project source_hash=sha256:b760b7bd2279f447b1adc32043a294e14bf01f2e05d0ced0989d551a2dbf1e5f freshness_status=blocked-review supersedes=none superseded_by=none -->

# 健康 559 r19→r20 A 组：八份旧研究的来源／局部主张审计

业务日 2026-09-27（Asia/Shanghai）；知识库负责人 PAISHU；CIO A 组；`mutation_authority=false`。唯一有效选择 `HEALTH_R19_NEXT24_SELECTION__20260927.md` 真 SHA-256 `08371441398130c41ef43793df78ebaf7ca93a3acb67927844762b1f09fc2437`；r19 前态 JSON 真 SHA-256 `3c9adad6e9e476c4e4d0613e6c369dfe56c89bbf7da130374ad677a171a77578`。只审下列八个完整 ID；文件精确路径取 r19 `records[].path` 与 `source_links[].path`。八份正式 MD 与八份登记 SOURCE **转写 MD** 均已实读并实算当前 SHA-256，和冻结选择完全一致。SOURCE 不是当年 PDF；八份旧 PDF 均缺失，历史卡片的旧 PDF 指纹与页数不能由本轮重算，现时网上一方文件也不能冒称旧研报同版。下列在线 PDF 页数只来自实际打开的阅读器；未下载者不报文件 SHA。

| 项／完整 knowledge_id | 正式 MD 真 SHA-256 | SOURCE ID／转写真 SHA-256 | 历史转写卡页数，非本轮旧 PDF 实测 |
| --- | --- | --- | --- |
| A01 `KB-71-HEALTH-REPORT-EF8D4300607F` | `3975bde0c64b9aba4b5344e57bde97b62cf9bba53adbe4ef60e0c7fa56591ae0` | `SRC-20260917-001-0318` / `51b826905f7526b70b3264351db2c211ca8d7b544149c213d4f0db328d0002cc` | 3 |
| A02 `KB-71-HEALTH-REPORT-0513012C9EBF` | `b49619fc47c02060f26c386e02e884b237525ac5aae0a6c0f76b65dd0b7d1a88` | `SRC-20260917-001-0321` / `f312ec6210e134c8ce5b53974847d2dd9fd9851d2c930cfa3942a8adb2f23027` | 7 |
| A03 `KB-71-HEALTH-REPORT-57EE1DE73B8D` | `d4b6a79fe8338de5cee4233ef3acbff104078ca46e85e8e87a570712b7981729` | `SRC-20260917-001-0495` / `0181a8beca0daf1e0b058325497d2361b62a9356497bc943d827b98daae7358e` | 5 |
| A04 `KB-71-HEALTH-REPORT-68298F815347` | `7fff48a994631987320c6b803c9e207378f1919cb4d312cd840dcad87cd706c4` | `SRC-20260917-001-0493` / `c65186daa53467483d7864fd3015d2378ae9ed3120cf11b8d5c5bc2a5dcf150e` | 4 |
| A05 `KB-71-HEALTH-REPORT-BB24B34E34ED` | `68ad792a1de3408e75e4514fda6afa518c5f17b7e469e73feae55456c7d5f8d8` | `SRC-20260917-001-0491` / `dd7d7aac4815a282a573fbe9d443918a9d9c3a0b2357602c4cd9fd4843158f1d` | 4 |
| A06 `KB-71-HEALTH-REPORT-F7A3205756E0` | `970787988802c2747c6898ec4ec445da101ba1219a70d78adac7907f8e449785` | `SRC-20260917-001-0354` / `4df4cccdaea012ab5a7174862c19b4f7f0a0e6ade25201d0ae383b5d5634e856` | 5 |
| A07 `KB-71-HEALTH-REPORT-6D931912480C` | `a1b0b238f7e84a56ca5b2bae92f56aff25a9b846a7c443c1e354a040cf75c623` | `SRC-20260917-001-0470` / `b5b1933bea4470386c366172e2d70953b4b0861408d4374fff2de4d415d05923` | 7 |
| A08 `KB-71-HEALTH-REPORT-6798CD4175A7` | `e95a5d3b7204cc5a30be5fbc7ade4d11270543fd8dc5908bdac8ab7d9ec133e5` | `SRC-20260917-001-0505` / `e17298b7c429ba2b30a570fe757f41e0efa0b16de53220c2bdec120f31478097` | 30 |

**证据依赖口径**：A01/A02 都涉 H&H，但 A01 的 2017 半年报与 A02 的政府 2017 跨境电商决策不是两份相互独立的 H&H 经营观测。A03/A04/A05/A08 同为金达威，但分别是 2017-09 投资、2017Q3 财报、2016-12 体育协议、2018 年监管／2019 产业论述；既有 2017 年报或同一公司公告如被多处提及，仅计同一底层一次，不推高独立来源数。A06 的 2017Q3 与前批安琪 **全年**年报分期不同；A07 的西王 2016 年报与此前 2017 季报、2018 齐星重整亦非同事件。`true` 仅代表一个实际读到的一方正文支持的**窄子主张**，不等于全文、旧券商报告同版或重发许可。金融／医疗高影响不得标 `usable`。

## A01 合生元半年报：日期和发布者错配，利润数量级错误

安信国际券商转写在正式 MD 129–130 行同时写“现价 2017-08-24”和“报告日期 2016-08-25”，又在约 190 行讨论**2017 半年**，封面日期内部自相矛盾；正式 MD 内层 49–52 行错误将 `publisher/source_institution` 设为**商务部**，但正文 246–272 行安信国际声明及禁止未经授权复制／派发足以证明它不是商务部报告。先行记录身份冲突，**不**直接改正式 MD 或假定确切发行日。转写约 190–197 行称半年营收 35.5 亿元、净利润 **39.6 亿元**。实际读取 H&H 发行人[2017 中期报告](https://www.hkexnews.hk/listedco/listconews/sehk/2017/0831/ltn20170831666.pdf)，在线 PDF **88 页**；p32／网页 1082–1121 行列 2017 上半年收入 RMB **3,551,415 千元**、期内利润 RMB **396,630 千元**，即约 **35.514 亿**与 **3.9663 亿**，不是 39.6 亿。中期报告于 8 月 31 日披露，不能冒称 8 月 25 日已见完整同版。`C-A01-1（半年收入）verdict=supported; confidence=high; use_policy=qualified`；`C-A01-2（利润 39.6 亿元）verdict=refuted; confidence=high; use_policy=exclude`，数量级错约十倍。`C-A01-3（报告发行日／商务部身份）verdict=misleading; confidence=high; use_policy=exclude`，待同版封面定稿与正式身份更正计划。未选 `BEDEB0CAF4A7` 同底层不再审。

## A02 H&H：2017 过渡期延长的政策事实≠奶粉注册与 Swisse 增长因果

中泰券商转写正式 MD 172–204、260–314 行落款 **2017-09-28**，称跨境电商零售进口监管过渡期延至 **2018 年底**、H&H 婴配粉已获 5 系列 15 个配方、二胎及政策驱动业绩“确定性”。实际读取国务院网站刊载的[2017-09-20 国务院常务会议消息](https://app.www.gov.cn/govdata/gov/201709/20/412012/article.html)，网页 7–9 行原日记录决定延至 2018 年底；同一决定又见国家外汇管理局浙江分局所载[商务部发言人 9 月 21 日说明](https://www.safe.gov.cn/zhejiang/2017/1023/564.html)网页 21–27 行，但后者页面发布日期 **2017-10-23**，只是同一政策事件的后刊转述，**不计第二项独立决定**。`C-A02-1（2017 决定延过渡期）verdict=supported; confidence=high; use_policy=qualified`，只限当时政策及合法跨境零售进口范围，不是所有奶粉／保健品产品通用豁免；与 A08 的**2018 年过渡期后正式通知**不是同一政策事件。5 系列 15 配方需当年注册清单和对应注册人／产品名逐一核；库存底部、二胎、Swisse 24% 和盈利预测缺底表，`C-A02-2 verdict=insufficient; confidence=not_assessed; use_policy=hold`。正式 MD 472–473 行中泰证券书面授权限制；仅内部审阅。

## A03 金达威 PSupps：签约条款与交割日必须分开

东方证券转写约 150–191 行称公司 2017-09-16 公告以每股 100 美元认购 **75,000 优先股**，完成后持股 **14.71%**，并预测品牌整合及 EPS。实际读取金达威署名[2017-068 投资公告](https://static.cninfo.com.cn/finalpage/2017-09-16/1203978407.PDF)，在线 PDF **7 页**，p0／网页 0–17 行支持**拟投资／交易完成后**条件；另读同一交易的[2017-078 进展公告](https://static.cninfo.com.cn/finalpage/2017-11-14/1204136105.PDF)，在线 PDF **2 页**，p0／网页 0–18 行确认 **11 月已交割**。两公告属于**同一投资事件**，不得算两个独立项目或把 11 月完成倒灌至 9 月。`C-A03-1（9 月签约条款）verdict=supported; confidence=high; use_policy=qualified`；若原句被解释为 9 月已完成则 `C-A03-2 verdict=misleading; confidence=high; use_policy=exclude`。PSupps 70 国销售、协同、未来利润与 EPS 无本轮可复算一方底表，`insufficient/not_assessed/hold`。未选 `CB9F6586E287` 同底层不计；东方研报再用许可未取得，正式 MD 约 390–397 行有版权／未经授权转发警示。

## A04 金达威 2017Q3：合并事实不能证 VA、Q10 全球份额与未来价格

天风转写约 123–192 行日期 **2017-10-27**，称前三季收入约 13.71 亿元、归母净利约 2.40 亿元，推四季度因 VA/VD3 涨价大增、Q10 占全球近 60%、DRB 净利将突破 5000 万。实际读取金达威[2017 第三季度报告全文](https://static.cninfo.com.cn/finalpage/2017-10-27/1204077277.PDF)，在线 PDF **25 页**，p2／主要财务表及 p17／网页 585–591 行载**年初至报告期末**收入 RMB **1,371,087,509.68**；归母净利须按 p2 数表，而非用券商四舍五入反推。`C-A04-1（2017 前三季合并收入）verdict=supported; confidence=high; use_policy=qualified`。Q10 国际总产能／份额、VA 报价、订单滞后、2017Q4 实绩及 DRB 独立利润需同期间订单／分部底表，`C-A04-2 verdict=insufficient; confidence=not_assessed; use_policy=hold`；不能把 A03 的 PSupps 公告当成价格或利润证据。天风研报版权与外发许可未证，保持 `review/internal`。

## A05 金达威冰雪：公司陈述签约不证明“独家版权”法律范围

海通转写约 123–195 行日期 **2017-02-27**，称公司布局海外保健品并“独家签约冰雪赛事运营”，还列 2016 预告收入、利润及目标价。实际读取金达威署名[2016-12-28 投资者关系活动记录](https://static.cninfo.com.cn/finalpage/2016-12-29/1202973161.PDF)，在线 PDF **3 页**，p1／网页 53–63 行，公司陈述子公司与国家体育总局冬季运动管理中心于 **2016-12-06** 签《项目合作协议书》，并描述未来六年资源计划。`C-A05-1（公司曾披露签署合作协议）verdict=supported; confidence=high; use_policy=qualified`，仅证明该公司作此披露；未取得双方法定签章合同、具体赛事清单、可转授权范围和履行结算，**不**确认报告标题“独家”覆盖全部冰雪赛事／可用于 PAISHU 商业素材。`C-A05-2（独家权利范围、经营收益及品牌因果）verdict=insufficient; confidence=not_assessed; use_policy=hold`。未选 `E4D49B9CB81C` 同底层不计；海通研报及体育赛事影像／标识是两道不同权利门，均未授权外发。

## A06 安琪 2017Q3：当期合并数和 2018 增长预测分期

安信转写约 124–181 行日期 **2017-10-25**，称前三季收入 41.8 亿元、归母净利润 6.1 亿元，并预计保健品次年近 40% 增长、净利率超 20%。实际读取安琪酵母[2017 第三季度报告](https://static.cninfo.com.cn/finalpage/2017-10-25/1204065214.PDF)，在线 PDF **24 页**，p2／网页 33–49 行：**2017 年 1–9 月**收入 RMB **4,182,818,679.74**、归母净利 **611,534,298.35**，同比 19.47%／59.76%；季报注明未经审计。`C-A06-1（2017Q1–Q3 合并数）verdict=supported; confidence=high; use_policy=qualified`，不可写成单三季度。保健品分部净利率、2018 增速、糖蜜降价和投资目标价仍 `C-A06-2 verdict=insufficient; confidence=not_assessed; use_policy=hold`。前批 r18 A02 核的 2017 **全年**安琪年报与本季报不是新独立公司或互证样本，不能累计成两份独立经营观察。未选 `604C2A20E2B2` 同底层不计；正式 MD 364–365 行安信书面许可限制。

## A07 西王 2016 双主业：全年收入与并表两个月，集团担保预测未证

安信转写约 123–190 行日期 **2017-04-06**，称公司 2016 营收 33.75 亿元、归母净利 1.35 亿元、营养补给品并表收入约 5.3 亿元，Kerr 于 2016 年 11 月交割；又推断 2017 国内代理商和齐星担保风险可控。实际读取西王食品[2016 年度报告](https://static.cninfo.com.cn/finalpage/2017-04-06/1203252524.PDF)，在线 PDF **160 页**，p13／网页 441–455 行：合并收入 **3,375,222,285.86 元**，其中**营养补给品** **528,647,298.11 元**、毛利率 **43.52%**；p66／网页 2982–2985 行归母净利 **134,815,126.64 元**；p13 邻行指营养补给品仅并入 2016 年 **11–12 月**。`C-A07-1（2016 已并表口径及集团数）verdict=supported; confidence=high; use_policy=qualified`。Kerr 2016 全年 30.5 亿为**被并购标的全年口径**，不可混入上市公司两个月合并口径；2017 经销商计划和集团担保损失上限需要另案与最终法院文件，`C-A07-2 verdict=insufficient; confidence=not_assessed; use_policy=hold`。前批西王 2018 齐星重整有不同事件日与法律门，本轮不把后来的同事件公告倒算为 2017 已解决。正式 MD 505–506 行安信未经书面许可不得重发，保持 `review/internal`。

## A08 金达威 Q10 全产业链：2018 正式跨境政策可核，60% 份额未核

正式 MD 内层 49–52 行 `publisher/source_institution=待核验`；但转写 173–188、354–356 行分析师代码／落款和图表出处显示**中信建投证券研究发展部**，发行方待同版封面核实后另行修正。报告日期 **2019-02-12**，称 Q10 年产能约 500 吨、全球占比超 60%、成本仅竞手 60%及 2019 进口监管放宽，随后给股价目标。实际读取商务部等六部门[商财发〔2018〕486号通知](https://www.mofcom.gov.cn/zfxxgk/gkml/art/2018/art_1e2248ade45e4652a12c25d6a45e4f28.html)，网页 41–66 行：对**符合条件的跨境电商零售进口**按个人自用物品监管，相关商品不执行首次进口许可批件／注册／备案要求，且有清单、个人自用、三单等前提；`C-A08-1（2018 通知所述有条件监管）verdict=supported; confidence=high; use_policy=qualified`，不扩大为所有保健品进口免批文。该政策与 A02 的 **2017 过渡期延期**不同，不当同一公告重复计数。另实际读取金达威[2020 年年报](https://static.cninfo.com.cn/finalpage/2021-03-31/1209485598.PDF)，在线 PDF **207 页**，p23／网页 768–774 行披露**2020 年**辅酶 Q10 设计／实际产能 **600 吨**；这是后续时期，不证明 2019 研报的 500 吨、全球 60%、竞争对手成本或当下产能。`C-A08-2（份额／成本／2019 产能／股价判断）verdict=insufficient; confidence=not_assessed; use_policy=hold`。公司后续年报与同一政府通知各自只计一次底层证据；中信建投转写 1852–1862 行禁止未经书面许可复制／发布，保持 `review/internal`。

## 机器汇总与门禁

| knowledge_id | direct_external_subclaim | first_party_same_version | rights_risk_reviewed | 身份／主张／权利定位 |
| --- | --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-EF8D4300607F` | `true`（仅 H&H 2017 半年收入／反证利润） | `null` | `true` | A01；正式 MD 49–52、129–130、190–197、246–272；H&H 中报 p32 |
| `KB-71-HEALTH-REPORT-0513012C9EBF` | `true`（仅 2017 过渡期延期） | `null` | `true` | A02；正式 MD 172–204、260–314、472–473；国务院网站 2017-09-20 会议页 7–9 行 |
| `KB-71-HEALTH-REPORT-57EE1DE73B8D` | `true`（仅 2017 PSupps 签约条款） | `null` | `true` | A03；正式 MD 150–191、390–397；金达威 2017-068 p0／2017-078 p0 |
| `KB-71-HEALTH-REPORT-68298F815347` | `true`（仅 2017 前三季合并收入） | `null` | `true` | A04；正式 MD 123–192；金达威季报 p2、p17 |
| `KB-71-HEALTH-REPORT-BB24B34E34ED` | `true`（仅公司披露体育协议签约） | `null` | `true` | A05；正式 MD 123–195；金达威活动记录 p1；体育合同未得 |
| `KB-71-HEALTH-REPORT-F7A3205756E0` | `true`（仅安琪 2017Q1–Q3 合并数） | `null` | `true` | A06；正式 MD 124–181、364–365；安琪季报 p2 |
| `KB-71-HEALTH-REPORT-6D931912480C` | `true`（仅西王 2016 并表及营收） | `null` | `true` | A07；正式 MD 123–190、505–506；西王年报 p13、p66 |
| `KB-71-HEALTH-REPORT-6798CD4175A7` | `true`（仅 2018 跨境进口有条件监管） | `null` | `true` | A08；正式 MD 49–52、173–188、1175、1852–1862；商务部通知网页 41–66；2020 年报 p23 为不同期反例 |

八项均有实际读取的一方**局部**证据 `direct_external_subclaim=true`，并不代表八份旧券商报告获同版或八个相互独立公司披露；历史报告同版确证 **0/8**，权利风险已审 **8/8**，对外／商用重发授权 **0/8**。严重待处理：A01 发行者错误、年份互撞及利润十倍错误；A03 签约与交割时点；A05 体育“独家”权利；A08 发行身份与 Q10 60% 底表。八份保持 `review/internal`；缺同版 PDF、来源身份复核、原表、现时适用和权利／PAISHU 接受，不激活、不投向量、不改正式知识或索引。

<!-- PAISHU_META created_at=2026-09-27T01:01:55+08:00 updated_at=2026-09-27T01:01:55+08:00 last_verified_at=2026-09-27T01:01:55+08:00 authority_scope=project source_hash=sha256:3c9adad6e9e476c4e4d0613e6c369dfe56c89bbf7da130374ad677a171a77578 freshness_status=blocked-review supersedes=none superseded_by=none -->

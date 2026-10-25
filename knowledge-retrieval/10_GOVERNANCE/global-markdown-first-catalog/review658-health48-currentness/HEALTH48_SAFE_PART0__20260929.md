# HEALTH48 安全集：偶数索引 14 项来源与现时性复核

- 审查日：2026-09-29（Asia/Shanghai）；唯一知识负责人：PAISHU。仅是本地治理证据，不是医疗或投资建议。
- 冻结输入：`FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；`REVIEW658_SINGLE_PASS_TASK_QUEUE__r07__20260929.json` SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`。
- 精确集合：r22 `review_health_pdf_missing` 与 r07 `local_next_action=reuse_prior_bibliography_then_review_claim_rights_currentness` 交集 48；剔除第三方插页、`u7_l12_local_recheck`、已知 local-only 隐私/权限风险的并集 21，得安全 27；按完整 `knowledge_id` 排序后，本报告只审 0-based 偶数位 14 项。另 13 项和 21 个排除项未读正文、未改写。
- 旧版书目身份沿用既有 `family181`、`remaining115`、`cover38`、`family54` 治理记录，**本轮不重做**旧 PDF 页数、出版身份或格式审计。登记 SOURCE 均为 PDF 转写 `.md`，不是原 PDF。转写 frontmatter 中历史 `source_sha256` 是不可在本机复算的旧 PDF 声明，不列为真实原件指纹。
- 已逐项检查 14 个 frontmatter 原 PDF 路径：**14/14 缺失**。当前 14 份正式 MD 与 14 份登记 SOURCE 转写的真实 SHA-256 均与 r07 匹配；原 PDF 缺失与下方一方网页今日可访问分开记载。旧文档仍为 `review`；`activation_ready=false`、`whole_document_reviewed=false`、`rights_reuse_confirmed=false` 对 14/14 均成立。

## 精确文件指纹与代表主张

`L2` 是该项登记转写 SOURCE 的 YAML 题名行，只用于限定“当年的报告标题提出何种论点”，不等于正文证成，也不证明旧 PDF 同版。MD 和 SRC 的完整相对路径由冻结 r07 的同一 ID 行绑定；下表给出实算字节 SHA，而非文件名哈希前缀。所有条目均为 `internal/review`。

| i | 完整 knowledge_id | 当前 MD SHA-256 | 登记 SOURCE ID；转写字节 SHA-256 | 单条历史主张/行位 |
|---:|---|---|---|---|
| 0 | `KB-71-HEALTH-REPORT-09B9C3E46366` | `a06651d33a449d6086121c366d98845c95d18bd91fd059248254bd7d239d9ac9` | `SRC-20260917-001-0278`；`67530e06285ef9aff17b39b517f6a124ff40abbd778a4748867adcbde86e0d82` | 转写 L2：2017 新版医保目录调整被报告视为投资机会。 |
| 2 | `KB-71-HEALTH-REPORT-15B69147515F` | `592402aa6e1e53b577ea8c02e2f7bb41730fb01a3e1ae39a06b1e96efec6382f` | `SRC-20260917-001-0204`；`50ca47a9522b15c9907994c188e5440314577b641230588cb3345c20a833be6b` | 转写 L2：养老产品研究提出关注累计定投回报的建议。 |
| 4 | `KB-71-HEALTH-REPORT-1A6469B740E8` | `dce37f8c541878b70e9144ac3a6fe62bf85daeb7d4c6016ba191f26f0842139a` | `SRC-20260917-001-0197`；`8817f407c07627daf5c65971fbd0cf1bd7ad36872eee18c577657309021554a1` | 转写 L2：基金被报告描述为助力个人养老金投资。 |
| 6 | `KB-71-HEALTH-REPORT-3A7768B6C1DE` | `d4c2ca904fb67875eba02601950b3f319a347cca94785150d294649ccffcb95c` | `SRC-20260917-001-0456`；`a29a8a2323c524adea10f573bddf37cc5838e16270c5c5f2b230064cb752a829` | 转写 L2：2018 西王食品中报被解读为收入增速环比回升、保健品受益成本下降。 |
| 8 | `KB-71-HEALTH-REPORT-604C2A20E2B2` | `092cc11308964a4f956562bdb58c84bd5390194c7d6d11cd5a7c9ce4c9e56487` | `SRC-20260917-001-0348`；`94a75eaaf3cdb20752d08dbba819e69b47f1833d9a8ec640d4c4d1e711e1eb7c` | 转写 L2：2017 安琪酵母业绩高增及保健品业务亮点。 |
| 10 | `KB-71-HEALTH-REPORT-7781B5F32CC8` | `4479a4f235f03f75f6d38ccca2e27ef43e9248a1aee51a8e0e645e553669f74b` | `SRC-20260917-001-0257`；`a83d02e4ea93907a13d9776e5cf2d107db23b60ac28b75acaa240177eb53b097` | 转写 L2：医疗保健“特色与创新引领升级”的旧策略判断。 |
| 12 | `KB-71-HEALTH-REPORT-83B64696352D` | `ad00eff005238cb3d59a6d043cdb6071ed18d2ed566f077f765b50357500db86` | `SRC-20260917-001-0011`；`aadadfc03d39bf93e5f7eed66613dc02e231e01ddbeb4bd6337cb387fb8e4068` | 转写 L2：2016 上半年保健品行业分析。仅题名，不抽取市场数字。 |
| 14 | `KB-71-HEALTH-REPORT-A3ABF96F56D8` | `65941d970c3f184ad484113591ad1af107d2a19f2e603e04b0928b80b7dee263` | `SRC-20260917-001-0253`；`0f0d4edc8a86023243c72b92ea5838c809a1f938184e3a639df77451fa18761a` | 转写 L2：“平淡中孕育希望”的旧市场判断。 |
| 16 | `KB-71-HEALTH-REPORT-AD7528712E62` | `acd2b72b011cb8811cfc1df9a0f35d1dd0359fe5d6f9040fd079c75222e71f82` | `SRC-20260917-001-0152`；`f23a4390dac429b6073d39cc970d3effdb4b3412ac83f6c5f812de7f4455aacf` | 转写 L2：保健品行业“爆发增长、激烈变革”的旧判断。 |
| 18 | `KB-71-HEALTH-REPORT-BA4D588E88A8` | `fa52f329772b401dffd08cacb1b35c42a87b3403e3fc5acf3d677565fc8d48d7` | `SRC-20260917-001-0238`；`103bc8e961e32080508a4cda514391337908b9bb11ae1cf025c385804443308f` | 转写 L2：IVD 被旧报告称作“崛起中的朝阳行业”。 |
| 20 | `KB-71-HEALTH-REPORT-BF94D9D460A4` | `83b4b757fef68ca41b155b6b2ef626b817a6367047028a1f311f581e265b64d8` | `SRC-20260917-001-0136`；`5072cca5905f1f308047b3a9d974b2523206e7e770d6015eda68c390c1d8a370` | 转写 L2：旧报告将老龄人口和收入变化与保健品需求、备案制进程作因果关联。 |
| 22 | `KB-71-HEALTH-REPORT-E4D49B9CB81C` | `26feb9b9e410001d4eff552ad2229b94f9a8c6458127f43c844ac9c8cf30e34f` | `SRC-20260917-001-0502`；`dce9e45a8cc995f37b6c2cedee05bc6e240f0a4862fbe6c3c96c30916b56e39f` | 转写 L2：金达威海外保健品布局与冰雪赛事合作。 |
| 24 | `KB-71-HEALTH-REPORT-F31094760700` | `8778db2f75d7598ca331d979cd64538e5671c63faf18cc52713a38f3c9c7ac2c` | `SRC-20260917-001-0498`；`894aba58bc54cc72eaf9e72b2acdd898e5a18bc42ddd52b2779ddbb9f5d1c01c` | 转写 L2：金达威辅酶 Q10 量价变化和保健品盈利判断。 |
| 26 | `KB-71-HEALTH-REPORT-FB091B0891A3` | `d7bde95223a5461943be7cbc0726790e010a136296a7a3ab8bfe3380b450d194` | `SRC-20260917-001-0503`；`5f57e45afe6b1d35fbca0c375eedd5e21cd9bce62ab3cc83d8e8016177f8ebaf` | 转写 L2：金达威参股 Labrada 并进入运动营养领域的旧报告判断。 |

## 实际打开的一方入口

下列只记录去敏公开主题所得、在 2026-09-29 实际打开的原发/官方网页；是**不同文件和时期**，均未与缺失旧 PDF 作字节、页数或版次同一性认定。`opened` 仅指页面能读，不能证明对旧券商报告的复制、改写、向量或对外发布权。每项最多绑定一个入口；`none` 表示本轮没有足够针对性的一方入口，不以相似转载凑数。

| 证据 | 发布主体、资料期 / 页面日期 | 实际访问状态与可证明范围 |
|---|---|---|
| S1 | [国家医保局、人社部 2025 药品目录通知](https://www.nhsa.gov.cn/art/2025/12/7/art_104_18970.html)；发布 2025-12-07，2026-01-01 起执行 | `opened`；证明 2025 版目录及实施日期，不证明 2017 选股收益。 |
| S2 | [证监会个人养老金基金名录](https://www.csrc.gov.cn/csrc/c101900/c6551799/content.shtml)；名录截至 2026-06-30，页面发布 2026-07-10 | `opened`；证明官方有该时点基金名录，不证明 2019 定投收益或未来回报。 |
| S3 | [西王食品 2018 半年度报告](https://static.cninfo.com.cn/finalpage/2018-08-24/1205319742.PDF)；披露 2018-08-24，数据期 2018 上半年 | `opened`，PDF 135 页；公司披露该期收入/成本（PDF P40），不证明券商“环比回升”或成本下降因果。 |
| S4 | [安琪酵母 2017 三季度报告](https://static.cninfo.com.cn/finalpage/2017-10-25/1204065214.PDF)；披露 2017-10-25，数据期 2017 前三季度 | `opened`，PDF 24 页；公司披露收入、净利同比数据（PDF P3），不证明保健品业务是高增长原因。 |
| S5 | [原食药监总局等发布 2016 保健食品目录的公告](https://www.samr.gov.cn/tssps/zcwj/art/2023/art_e3e3f48562d84da4807756bc01edc831.html)；公告落款 2016-12-27，站点展示 2019-03-13 | `opened`；证明目录发布，不提供 2016 上半年行业市场统计。 |
| S6 | [市场监管总局 2025 保健食品注册备案答复](https://www.samr.gov.cn/zw/zfxxgk/fdzdgknr/tssps/art/2025/art_d6deb8047bbe477b9d023c4bd27dfaea.html)；发布 2025-06-24，部分统计截至 2025-03 | `opened`；证明答复中的监管口径，不证明旧行业增长率或投资回报。 |
| S7 | [国家药监局体外诊断试剂注册备案规定](https://english.nmpa.gov.cn/2024-06/05/c_993311.htm)；页面更新 2024-06-05 | `opened`；证明 IVD 的注册备案监管范围，不证明其为“朝阳行业”或商业增速。 |
| S8 | [国家统计局对 2025 人口抽样调查的解读](https://www.stats.gov.cn/xxgk/jd/sjjd2020/202601/t20260119_1962338.html)；发布 2026-01-19，资料期 2025 年末 | `opened`；证明老年人口统计，不证明保健品需求的因果弹性。 |
| S9 | [金达威 2016-12 投资者关系记录](https://static.cninfo.com.cn/finalpage/2016-12-29/1202973161.PDF)；记录 2016-12-28，发布 2016-12-29 | `opened`，PDF 3 页；公司陈述子公司与冬季运动管理机构已签合作协议（PDF P2），不证明赛事独家运营成效。 |
| S10 | [金达威 2017 年报摘要](https://static.cninfo.com.cn/finalpage/2018-04-10/1204594804.PDF)；披露 2018-04-10，资料期 2017 年 | `opened`，PDF 5 页；公司称当年辅酶 Q10 销量增加（PDF P4），不证明券商“量价齐升”或当前盈利。 |
| S11 | [金达威 2017-02 参股公告](https://static.cninfo.com.cn/finalpage/2017-02-22/1203097069.PDF)；披露 2017-02-22，所述协议签署 2017-02-20 | `opened`，PDF 9 页；公司披露拟取得 Labrada 30% 股权且尚需手续（PDF P1），不能写成交易已完成。 |

## 逐项判定与未核实点

`partial/qualified` 仅用于可归因于官方/公司原发资料的**狭义历史子命题**，原券商报告整篇仍 hold；`insufficient/hold` 不等于反证。`not_factual/not_applicable` 是无法操作化的旧价值判断，正式文档同样保持 `review`。数据、图表、收益、推荐和当前政策均未整文校验，旧转写中的联系方式和投资敏感内容未外送。

| i | 一方入口 | 判定 / 用途 | 关键限制与下一证据 |
|---:|---|---|---|
| 0 | S1 | `insufficient / hold` | 2025 目录证明后续政策换版，不能追认 2017 医保调整带来的投资机会；旧 PDF/券商版权缺失。 |
| 2 | S2 | `insufficient / hold` | 2026 基金名录不能证明 2019 旧报告的累计定投回报或个人适用性；需当年产品、口径、风险与合法复用证据。 |
| 4 | S2 | `insufficient / hold` | 官方名录只说明现有产品清单，不能证明旧基金投资建议；不能把预测写成已实现。 |
| 6 | S3 | `insufficient / hold` | 公司半年报有历史财务表，但不自动支持券商标题的“环比回升”或“成本下降致保健品受益”；需同口径季度/业务分部对账。 |
| 8 | S4 | `partial / qualified` | 只可表述“安琪酵母在其 2017 三季报披露该期同比增长”；保健品业务贡献与旧报告评级、2026 业绩均未证。 |
| 10 | none | `not_factual / not_applicable` | “特色与创新引领升级”是旧策略判断，未界定指标/基期；不能拿新行业新闻替换。 |
| 12 | S5 | `insufficient / hold` | 官方 2016 年末目录不提供这份“2016 上半年行业分析”使用的规模和增长数据；出版责任与原始统计须另核。 |
| 14 | none | `not_factual / not_applicable` | “平淡中孕育希望”是方向性判断，不构成当下可验证行业事实。 |
| 16 | S6 | `insufficient / hold` | 2025 监管答复只能说明注册/备案制度和当时资料，不能证明旧报告的爆发增长、竞争格局及预测。 |
| 18 | S7 | `insufficient / hold` | IVD 监管规定不等于市场增长或临床效果证据；“朝阳行业”仍为旧评价。 |
| 20 | S8 | `insufficient / hold` | 2025 老年人口统计只支持人口变动，不支持“决定保健品需求”或备案制催化的因果/收益。 |
| 22 | S9 | `partial / qualified` | 仅可归因为公司 2016 年底所披露的冬季赛事合作协议；“独家”“全产业链”和实际运营结果仍需原协议/后续执行证据。 |
| 24 | S10 | `partial / qualified` | 仅可归因为公司 2017 年报对辅酶 Q10 销量增加的陈述；价格同向、业务盈利归因及现时效益未核。 |
| 26 | S11 | `partial / qualified` | 仅可说公司 2017-02 公告拟参股并提示审批不确定性；交易完成、持有至今、运动营养收益未证。 |

## 验收边界

- 当前 MD 14/14、登记转写 SOURCE 14/14 的真实 SHA-256 匹配；旧原 PDF 14/14 缺失。既有书目审查只作身份线索，不以相似题名或现在能打开一方网页宣称旧券商 PDF 同版。
- 本轮短命题用途 `qualified=4`（只限一方历史子命题）、`hold=8`、`not_applicable=2`；**14/14 整篇正式知识均维持治理 hold**，状态仍为 `review`、`activation_ready=false`。未刷新 `last_verified_at`、未推断版权许可、未核所有图表/数字/当前投资适用。
- 未修改正式 KB、SOURCE、四索引、控制页、数据库、向量、集合、Provider、Portable、Live 或 Current；没有向任何外部入口发送旧转写正文、联系方式或投资敏感字段。

# HEALTH r05 NEXT12 C 组一方来源与主张审计（2026-09-26）

## 范围与共通限制

- 冻结简报 `HEALTH_R05_NEXT_BATCH_SELECTION__20260926.md` 实算 SHA-256：`268113360f8f129a903f3490c19e6e1be80819495ceb14f9fc98364e9117d377`。只审 09–12 四个完整 ID；不修改正式 KB、登记 SOURCE、索引、状态、访问级别或下游服务。
- 依 `verifying-information-sources` 的主张—证据链核查。下列 SHA 是**现存文件真实字节**的本轮实算值；卡内旧 PDF 哈希是历史登记，不能当本轮原件复验。`supported` 只限明确的历史、样本和分母；高影响养老金融／投资主张即便获支持，也最多 `qualified`，绝不 `usable`。`insufficient` 配 `confidence=not_assessed; use_policy=hold`。
- 四份登记 SOURCE 为原 PDF 的转写／OCR 派生件，均记载原 PDF 已删除。第三方报告版权与再发布许可未知；维持 `review / pending_review / internal`，不复制全文、不开放原文检索。敏感扫描仅 D27 为 `email_pattern_detected`、DEF 为 `phone_pattern_detected`，F13 与 AEB 为 `no_pattern_detected_by_basic_scan`；机器筛查不等于完整隐私审计，不把报告分析员联系方式纳入交付，问卷级隐私/再识别风险仍未核。

## 09｜`KB-71-HEALTH-REPORT-F13A36E2E6D6`

- 正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/复旦大学-2024年新经济时代精智人群养老新洞察报告-f13a36e2e6d6-e99a893639f3__20260917.md`，实算 SHA-256 `ec8385550aaf66c3b62177c27781b3ff0d6cd9fbe9a9851039fa8814f674db4b`；实际读主张 L153–163 及邻段。登记 `SRC-20260917-001-0342`，SOURCE `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/复旦大学-2024年新经济时代精智人群养老新洞察报告-f13a36e2e6d6.md`，实算 SHA-256 `4ad3bc247b832b378bc0d63aa970ecba82184ff5a577dc5e3d96c021ebd7be1c`；实际读 SOURCE L119–129 及来源卡相关段。SOURCE_INDEX L558，资产索引 L352。
- C09a：截至 **2023 年末**全国 65 岁及以上人口约 2.17 亿、占 15.4%。E09a：实际读取国家统计局 [《中华人民共和国2023年国民经济和社会发展统计公报》](https://www.stats.gov.cn/zt_18555/zthd/lhfw/2024/hgjj/202402/t20240229_1947948.html) 2024-02-29 版，正文 L31–49／表1：全国人口 140,967 万，65 岁及以上 21,676 万，15.4%。`21,676 万=2.1676 亿`，保留两位小数为 2.17 亿。判定 `supported`，confidence `high`，`use_policy=qualified`：仅作 2023 年末中国人口历史事实，不当 2026 现值，也不把报告“精智人群”样本当人口普查分母。
- C09b：“已达到中度老龄化社会的国际标准（14%）”是报告附加分类语句；本轮未定位一个对各国家／机构普遍适用、具有法定效力的“国际标准”一方定义。`15.4% > 14%` 的算术成立，不足证明该称谓的统一权威性。判定 `insufficient`，confidence `not_assessed`，`use_policy=hold` 该标签；不影响 C09a 的人口数。人口统计发布页为一方；原商业／学术合作报告版权许可和样本其他结论未核。

## 10｜`KB-71-HEALTH-REPORT-AEB0755C51D8`

- 正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/中国农村养老金融调查研究报告2022-中国养老金融50人论坛-腾讯金融研究院-aeb0755c51d8-fdbbb68f07ed__20260917.md`，实算 SHA-256 `7c138347950e834d0563163b4eaea214996c9742e7c2299dca219e95ff74cf4c`；实际读 L470–480、L705–715 及邻段。登记 `SRC-20260917-001-0108`，SOURCE `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/中国农村养老金融调查研究报告2022-中国养老金融50人论坛-腾讯金融研究院-aeb0755c51d8.md`，实算 SHA-256 `cd3a8af98126a8ad796f53a5bef4635a9d6beaf92a6bf4e9cae7c19c86c26d61`；实际读 SOURCE L360–375、L436–445、L671–681 及来源卡相关段。SOURCE_INDEX L324，资产索引 L118。
- C10：2022 年农村养老金融**调查对象**中 89.92% 自报参加某种社会基本养老保险，10.08% 未参加；不是全国农村居民行政参保率。E10a：本地转写的问句与分项；E10b：实际通过只读 HTTP 取得并逐页解析 [基金业协会托管的《中国农村养老金融调查报告2022》PDF](https://www.amac.org.cn/hyyj/hjtj/202304/P020231126399735957274.pdf)，62 个 PDF 文件页、34,442,297 字节，当前在线文件 SHA-256 `e4dc2e77675bd2eafb732fa30aa3b6f4f17ba015eb5f2a451bfbd772ada3185e`。该在线版是**报告正文的一方内容在协会网站的托管副本**，未证明与已删除本地旧 PDF 同字节。实读文件页 9–10（印刷页 7–8）方法：面向 18 岁及以上农村居住人口，在线、电话、流动拦截混合，目标一万、有效问卷 10,269；文件页 13（印刷页 11）原问句与 89.92/10.08，附 61.77/25.58/2.56 分项，且报告自己提示农村样本与全国分布不同；文件页 22（印刷页 20）再述该数。
- 判定 `supported`，confidence `high`，`use_policy=qualified`，只可说“该调查有效样本中自报 89.92%”；样本抽取／后分层权重／非应答和答题分母未取得问卷级底表，故**全国农村真实参保率**仍 `insufficient/not_assessed/hold`。报告可能以全国代表性为目标，不能据此跳过非概率接触方式与最终权重核查；协会托管不使统计自动变行政登记。不得作个人养老金产品或财务建议。

## 11｜`KB-71-HEALTH-REPORT-DEF276EB2734`

- 正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/调查推介-中国养老金融调查报告-2022-CAFF50-2022-10-61页-def276eb2734-a6f69bdb187c__20260917.md`，实算 SHA-256 `a7abe2cccc60baefd6efb4b59b44147829034ab71e055ba6b7bd7624e0a9ae63`；实际读 L407–426、L1344–1354 及邻段。登记 `SRC-20260917-001-0477`，SOURCE `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/调查推介-中国养老金融调查报告-2022-CAFF50-2022-10-61页-def276eb2734.md`，实算 SHA-256 `7acd21b9c04a666f5a52a78f9d1d71673f29b155a6e0f92f95ae65edad88391f`；实际读 SOURCE L407–426、L1310–1320 及来源卡相关段。SOURCE_INDEX L693，资产索引 L487。
- C11：转写报告称 2022 城镇养老金融调查中，在**税收优惠激励下进行市场化养老财富储备**这一假设问法中，91% 愿参与、4.06% 犹豫、4.94% 明确不愿参与。SOURCE 方法段称面向 18 岁及以上城镇居住人口，有效问卷 12,015，在线／电话／流动拦截混合；图51 是调查态度，不是实际个人养老金开户、缴费、购买或持续参与。另 SOURCE L709 的 4.94% 是金融受骗后申请仲裁／诉讼的**另一道题**，绝不能混入图51 分母。
- E11a 是本地已登记报告转写；E11b 是实际读取 [中国养老金融50人论坛发行方目录](https://ciprc.pbcsf.tsinghua.edu.cn/pff50/ltcg/_zgyljrdcbg_.htm) L44–58 和 [2022 报告落地页](https://ciprc.pbcsf.tsinghua.edu.cn/pff50/info/1029/1985.htm) L45–62，证该版列示；点击附件实际返回[验证码下载页](https://ciprc.pbcsf.tsinghua.edu.cn/system/_content/download.jsp?owner=2039448455&urltype=news.DownloadAttachUrl&wbfileid=14890109) L0–4，**未读到发行方原 PDF 正文／图51**。媒体转述与搜索摘要不是一方底表，不充主张证明。
- 判定 `insufficient`，confidence `not_assessed`，`use_policy=hold` 精确 4.94% 及其总体外推。可仅内部标注“本地转写称某问卷样本有 4.94% 不愿参与，发行方正文待核”；若将 4.94% 解释为已开户者未缴费比例或全国居民当前拒绝率，属 `misleading/exclude`。下一动作：合法取得发行方 2022 完整报告和图51／问卷、权重及该题有效答题数，再单独取人社部同年实际开户缴费口径；不同年份与指标不机械比较。

## 12｜`KB-71-HEALTH-REPORT-D27AE443BBBD`

- 正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/保险行业系列深度之二-保险-养老社区-布局养老产业-抢占蓝海市场-提升保险服务覆盖度-d27ae443bbbd-858a3396e250__20260917.md`，实算 SHA-256 `48b975b7dfd0126f4ef75a5b22d91e4da2d1c9c00344b0c159e4ef75ab9deaf4`；实际读 L172–182、图26相关邻段。登记 `SRC-20260917-001-0170`，SOURCE `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/保险行业系列深度之二-保险-养老社区-布局养老产业-抢占蓝海市场-提升保险服务覆盖度-d27ae443bbbd.md`，实算 SHA-256 `0153631c2e388b324d0aea0521af10c6add8702abece647699a8e958cec0820c`；实际读 SOURCE L138–148、L1009–1017 及来源卡相关段。SOURCE_INDEX L386，资产索引 L180。
- C12a：券商转写称截至 2019 Q1 美国 seniors housing 十年年均回报约 11.7%，分成“运营 6.9%、地产增值 5.0%”，图26标 NCREIF；这是**历史机构物业收益率索引候选**，并非美国所有 REIT、所有养老社区项目或个人投资者可得回报。E12a 为本地天风证券报告转写；E12b 为实际读取 [NCREIF Property Index 方法页](https://user.ncreif.org/data-products/property/) L29–40、L47–58：季度、物业级、市值加权、未加杠杆、机构持有，样本非全市场，且 NPI 与 seniors-housing 子型需进一步区分；E12c 为实际读取 [NIC 基于 NCREIF 的 2019 Q3 报告](https://www.nic.org/blog/seniors-housing-annual-total-returns-equal-7-80-in-3q-2019/) L56–69：当季样本 124 处／65 亿美元，当季 2.29%、截至 Q3 一年 7.80%，是**不同期间指标**，不能直接反驳 Q1 十年年均 11.7%；E12d 为 [NIC 资本市场说明](https://www.nic.org/industry-faqs/capital-market-trends-senior-housing-care-property-market/) L27–31：截至 2020 Q3 十年年均 11.6%，也是相邻但不同终点。没有读到 NCREIF 的 **2019 Q1 seniors-housing 十年原始回报及 6.9/5.0 底表**。
- 判定 `insufficient`，confidence `not_assessed`，`use_policy=hold` 精确 11.7/6.9/5.0。尤其 6.9+5.0=11.9，并不等于 11.7，可能是年化复合与组件算法不同或转写／图表误差，原方法未取不得自我修正。报告卡还把“中国平安／中国太保”候选标作责任方、平台写为“天风证券研究平台”，而正文是天风证券研报；责任署名尚待原封面人工复核。把 NCREIF 私募物业样本写成“美国 REITs 保障收益”或中国保险养老社区投资保证属于 `misleading/exclude`；“保单+养老必然整体盈利”是券商前瞻判断，非已证实投资回报。NCREIF 方法页 L83–85 明示其数据未经书面同意不得再分发；券商报告和底表版权／许可均未核，维持内部摘要。
- 未核范围／下一动作：取合法许可下的 NCREIF seniors-housing 2019 Q1 十年累计／年化总回报、income/appreciation 指数底表与当季成分／修订记录，核券商图26及单位；再单独比较中国养老社区融资、汇率、税、杠杆、入住率及现金流风险，不能跨国保收益。

## 总处置

C09 2023 年末官方人口数与 C10 问卷样本自报比例仅在窄范围内 `qualified`；C09 的“国际标准”标签、C11 精确 4.94%、C12 精确 11.7% 均保留 `hold`。本报告不提升任何正式卡的 review 状态、访问级别、向量资格或金融实务可用性；样本意愿、行政参保和实际收益必须分开建证。

# DATE_NUMERIC110 首轮验收补件：96 个未检索项的书目身份与有界第一方入口

- 日期：2026-09-29（Asia/Shanghai）；Owner：PAISHU；`mutation_authority=false`。本补件由 Primary 在两份子报告首次验收发现 `not_run/NR` 概括过度后独立编制，不覆盖子报告，也不修改正式知识。
- 前态：r22 ledger SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；r07 queue SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`；accepted limited247 integrated SHA-256 `db8106482aaba7f8e4da9e2d9dccbf9202a72acdea66257869b20082353c89be`。
- 本轮仅修复 [PART0](DATE_NUMERIC110_PART0__20260929.md) SHA-256 `c620cfb0ae494dd60590028dc3df363e1188f2bf3048052e2e0f1304d6ae5b00` 的48个 `not_run` 和 [PART1](DATE_NUMERIC110_PART1__20260929.md) SHA-256 `8f8202e741c8b4d3d108ab9fb226a3478475c7df3d13ef3f644cdc5b481d6ce7` 的48个 `NR`。96个完整 knowledge_id 唯一，升序逐ID加换行的 SHA-256 为 `59889f1c8b8bde34f117aac3cd6934440529ffbed31044e4f97808bf66aab9b1`。`P0-i` / `P1-i` 唯一指向上述分区表的第 `i` 行，该行给完整 ID、当前 MD/SOURCE 真实 SHA 和 SOURCE 行位；补件不重复抄写原文或联系资料。

## 修正口径

原 PART0「其余48项没有会改变 hold 的精确一方原页」和 PART1「NR=未新增联网查询」**不能证明**第一方原页不存在。Primary 将这96项逐项按本机 SOURCE frontmatter 的候选 `publisher/publication_date/source_url/attribution_confidence` 与公开题名筛分；这些机器字段并非人工确证的发行身份，`publication_date` 不能自动填正式 `source_date`。其中58项可作去敏的公开书目查询，按发行方/报告族合并实际检索；33项 `publisher=待核验` 无可靠发行方，另5项发行方字段与可见平台或题名冲突/含个人名，合计38项 `identity_insufficient`，不向公开搜索传送私有题名或 SOURCE 正文。

以下 `search_no_exact_in_bounded_query` **仅表示本次指定官方域及关键词没有返回可打开的对应原版**，不是全网不存在、报告有误或整文可激活；搜索摘要/相似题名不构成原版证据。未检索项标 `identity_insufficient/not_run`，不伪称 `not_found`。所有96项当前仍 `review/internal`、`activation_ready=false`，整文权利、隐私、现时适用与 PAISHU 版本接受均待核。

## 有界查询账：58个可检索 ID

2026-09-29 实际使用公开发行方名称、报告族短题和候选官方域查询；每行的 `P0/P1` 索引是精确成员集。除 Q26 外，未找到足以将旧 SOURCE 转写与第一方原版逐页或逐字节同版对齐的材料。若候选发行方与实际报告署名不符，此查询只能作排查线索，不能确证身份。官方入口的公开发布日和数据覆盖期均不能冒充旧 PDF 的日期。

| 查询组 / 成员（合计58） | 实际查询入口和短关键词 | 本次结果与边界 |
| --- | --- | --- |
| Q01 中泰5：P0-0,7,8,44,45 | `site:r.qlzq.com.cn 合生元 汤臣倍健 保健品 深度 报告` | `search_no_exact_in_bounded_query`；旧发行身份仅候选。 |
| Q02 华创6：P0-47,50；P1-4,9,26,31 | `site:hcyjs.com 康复医疗 西王食品 线上数据 华创证券`，并按2016-11-08康复专题复查 | `search_no_exact_in_bounded_query`。 |
| Q03 中信4：P1-15,23,27,34 | `site:citics.com 保健品 看成长 读趋势 食品饮料` | [官方研究入口](https://www.citics.com/newsite/business/research_sales/research/)可访问，未定位对应原报告；入口不是报告同版证据。 |
| Q04 华泰4：P0-22；P1-19,28,53 | `site:htsc.com 保健品 需求向上 养老社区`、`site:htsc.com.cn 成分党崛起` | 搜到其他年份华泰研究 PDF，非这些卡的精确原版；`search_no_exact_in_bounded_query`。 |
| Q05 东北3：P1-5,13,24 | `site:nesc.cn 保健品行业深度 千亿市场 潜力无限` | 只返不同时期/领域材料；`search_no_exact_in_bounded_query`。 |
| Q06 平安集团2：P0-13；P1-18 | `site:pingan.com.cn 2019 食品饮料 保健品 平安 周报 养老产业` | 官网相关业务页非旧研报；`search_no_exact_in_bounded_query`。P0-46另列身份冲突，不计本组。 |
| Q07 兴业3：P0-16；P1-12,17 | `site:xyzq.com.cn 养老保险 挪威 美国 养老体系 资金投资` | 官网较新养老金融材料非旧报告；`search_no_exact_in_bounded_query`。 |
| Q08 西南3：P0-19；P1-3,35 | `site:swsc.com.cn 动物保健 金达威 保健品 西南证券` | `search_no_exact_in_bounded_query`。 |
| Q09 东兴2：P1-20,39 | `site:dxzq.net.cn 九生堂 多肽保健品` | `search_no_exact_in_bounded_query`。 |
| Q10 东方2：P0-18；P1-43 | `site:orientsec.com.cn 金达威 PSupps 海外保健品` | `search_no_exact_in_bounded_query`。 |
| Q11 光大2：P0-20；P1-46 | `site:ebscn.com 澳大利亚未来基金 养老FOF 光大证券` | [光大研究公开入口](https://www.ebscn.com/ourBusiness/jgzq/gdyj/)及转载声明线索可见，旧报告原版未定位；不能由网站可访问推得再发布权。 |
| Q12 国泰2：P0-40；P1-1 | `site:gtjas.com`、`site:gtja.com 西王食品 保健品 三季报` | `search_no_exact_in_bounded_query`；券商域名变迁不证明旧署名。 |
| Q13 安信2：P0-30；P1-45 | `site:essence.com.cn 养老 保健品`、`2017 08 01 功能饮料 小功能大市场` | 搜到不同主题安信 PDF；`search_no_exact_in_bounded_query`。 |
| Q14 广发2：P0-14；P1-6 | `site:gf.com.cn 2019 养老金 投资 产品概览` | 官网公司年报/产品页非旧研究；`search_no_exact_in_bounded_query`。 |
| Q15 海通2：P0-2；P1-0 | `site:htsec.com 养老金会不会耗尽 2019`、`2021养老服务供需错配康养` | 搜到2024相关研报，不能充当旧版；`search_no_exact_in_bounded_query`。 |
| Q16 长江2：P0-4；P1-14 | `site:cjsc.com.cn Blackmores 澳洲保健品 龙头 成长之路`及保健品系列 | 官网公司页非该系列原版；`search_no_exact_in_bounded_query`。 |
| Q17 中银1：P0-11 | `site:bocichina.com 细胞免疫治疗进入成果收获期` | 官网公司业务页非旧报告；`search_no_exact_in_bounded_query`。 |
| Q18 信达1：P1-54 | `site:cindasc.com 2019 保健品板块 复苏 周报` | 官网其他公告非旧周报；`search_no_exact_in_bounded_query`。 |
| Q19 国信1：P0-27 | `site:guosen.com.cn 新版基药目录 医药保健 研究` | 官网相关研究业务/异年报告非旧原版；`search_no_exact_in_bounded_query`。 |
| Q20 国海1：P1-7 | `site:ghzq.com.cn 食品饮料 20200819 淘数据 保健酒` | `search_no_exact_in_bounded_query`。 |
| Q21 国盛1：P1-29 | `site:gszq.com 化妆品 成分党 崛起` | [国盛研究入口](https://research.gszq.com/research/report)可访问，未见旧报告全文；登记 `source_url` 为第三方平台，不能视原发。 |
| Q22 天风1：P1-22 | `site:tfzq.com 居家养老 将成主流 医药生物` | 搜到官方异题文件，非旧研报；`search_no_exact_in_bounded_query`。 |
| Q23 平安证券1：P1-52 | `site:stock.pingan.com 2019 07 10 保健食品 行业全景图` | `search_no_exact_in_bounded_query`；标题里的日期仍只是待核候选。 |
| Q24 招商1：P0-33 | `site:cmschina.com.cn 华润三九 收购山东圣海 研报` | 搜到官方登录门，未获可访问旧报告；`access_limited/hold`，不绕过登录。 |
| Q25 易观1：P0-35 | `site:analysys.cn 中国互联网居家养老服务专题分析 2017` | 官方目录有异题报告、未定位本旧附件；`search_no_exact_in_bounded_query`。 |
| Q26 罗兰1：P0-28 | `site:rolandberger.com 千亿保健品市场 蛋糕谁来分享` | [2017-05-15官方发布页](https://www.rolandberger.com/zh/Insights/Publications/%E5%8D%83%E4%BA%BF%E4%BF%9D%E5%81%A5%E5%93%81%E5%B8%82%E5%9C%BA%EF%BC%8C%E8%9B%8B%E7%B3%95%E8%B0%81%E6%9D%A5%E5%88%86%E4%BA%AB%EF%BC%9F.html)与其[官方20页PDF](https://www.rolandberger.com/publications/publication_pdf/the_winning_strategy_for_china_nutrition_industry_in_the_13th_five_year_period_a.pdf?v=712824)已实际打开；PDF P0 L0-L2有同题及2017年5月，P1 L8-L10、P2 L49-L63是当年判断/2005-2015历史及2015-2020预测。**旧本地PDF缺失，未证字节同版；当前短卡对美国市场历史规模/品类的具体措辞与分母未完成逐项对齐，仍hold**。 |
| Q27 西部1：P0-32 | `site:research.xbmail.com.cn 养老产业 踏草夕阳间` | `search_no_exact_in_bounded_query`，候选研究平台旧域可达性未证。 |
| Q28 长城1：P0-41 | `site:cgws.com/cczq/ggdt/ccyj/ 金达威 从原料走向品牌` | [官方2020年食品饮料周报](https://www.cgws.com/cczq/ggdt/ccyj/202005/P020200527582291125880.pdf)的搜索索引列出同题公司深度及「5月14日」；实际打开原页超时，故仅 `search_hit_access_failed`，不能认定该报告发表年/同版、不能用索引摘要升级短卡。 |

## 身份不足：38个精确索引，保持本机hold

- `publisher=待核验` 的33项：P0-1,3,9,10,12,17,21,25,26,29,31,34,36,37,38,39,42,48,53,54；P1-2,8,10,11,16,21,30,32,33,36,40,44,48。登记材料虽有题名或年份，有的甚至带商业品牌词，但**没有可确认的原发机构与同版标识**；仅用这些题名去外网撞相似 PDF 会重演误归属，故本波不外送正文/私人信息，不将其写成 `not_found`。P0-36 曾以公开品牌词试查官方网站但无匹配，仍不能消除发行身份未知。
- 发行方/平台/题名冲突或个人名5项：P0-23（frontmatter「富达」而域为海通）、P0-43（个人姓名题名，大学候选身份未证）、P0-46（frontmatter「中国平安」而域为天风）、P1-42（「京东」字段仅从文件名推断）、P1-47（frontmatter「阿里健康」而域为中信）。仅本机登记冲突，须核原封面/版权页和合法访问边界后才可公开检索；不自动改其正式 `publisher`、access tier 或 SOURCE。

## 真实结论与后续门

- 96/96 逐项归属：58项经28个报告族/发行方查询组有界检索（其中1项官方同题PDF已打开但旧字节同版未证，1项官方索引命中而打开失败，其余56项本次未定位可打开精确原版）；38项身份不足而未执行题名外搜。这里的「56」不是不存在证明，所有96项均保持 `hold`。
- 原两份子报告的6项狭义历史 `qualified`、3项 `partial` 仅作为独立第一方事实/背景证据，不能把另外96项算作完成第一方实质审核；110项仍需权利、整文隐私、原PDF同版/缺失边界、资料期与当前适用、Owner接受。`source_date`、`last_verified_at`、正式状态、访问级别、四索引和向量均未更动。
- 本补件只新增治理证据。PAISHU 对公开官方材料的本地有限引用、旧第三方PDF的再发布权、向Provider发送完整内容或外部发布均未获本报告授权。

<!-- PAISHU_META created_at=2026-09-29 updated_at=2026-09-29 last_verified_at=null authority_scope=local-governance-evidence source_hash=sha256:a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a freshness_status=partial supersedes=none superseded_by=none -->

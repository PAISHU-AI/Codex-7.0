# HEALTH48 安全27 奇数分区 · 13 项有限来源核验

- 业务审查日：2026-09-29（Asia/Shanghai）；知识库唯一负责人：PAISHU；执行：CIO 信息治理。`mutation_authority=false`。
- 前态：`FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；`REVIEW658_SINGLE_PASS_TASK_QUEUE__r07__20260929.json` SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`。
- 精确范围：r22 `review_health_pdf_missing` 与 r07 `local_next_action=reuse_prior_bibliography_then_review_claim_rights_currentness` 交集 48；排除第三方插页、`u7_l12_local_recheck`、既有 local-only 隐私风险并集 21，余 27 按完整 `knowledge_id` 排序，本报告仅 0-based 奇数索引 13 项。未读取/处理 21 排除项及同批另一子分区。
- 复用既有 [家族181书目 r04](../HEALTH_R23_FAMILY181_BIBLIOGRAPHIC__r04__20260927.md) 的分类与历史结论，不重做旧封面/格式轮次；两项 `same_source_confirmed` 仅为**转写稿谱系**，不是原 PDF 字节、完整事实或许可确认。
- 13/13 当前正式 MD 与 13/13 登记 SOURCE（均为 PDF 转写 Markdown）本轮真实 SHA-256 匹配 r07；13 个转写前态所记原 PDF 路径当前均不存在。转写 frontmatter 的 `source_sha256` 是历史声明，无法重算原 PDF 字节与实际页数，不能拿来代替本轮实算的登记 SOURCE 指纹。
- 判定：`supported=2`、`partial=4`、`insufficient=7`；仅 **2 条狭义历史/书目命题**可带官方归因 `qualified`，其余 11 项 `hold`。全部仍 `status=review`、`activation_ready=false`、`whole_document_reviewed=false`；没有激活知识、更新核验日或入向量。
- 公开检索只用去敏题名及机构；实际打开的公司公告、交易所披露和 IBM 文档在各 ID 下至多列一个入口。较新/不同文档只是独立旁证，绝不证明已缺失的旧 PDF 同版。没有向外部发送旧转写正文、联系人或投资敏感材料。

## 逐 ID 证据

URL 的 `opened` 指本轮实际打开；`access_failed` 指尝试打开但未取得正文。所有结论仅针对所列单个代表历史命题或书目身份，不能外推整篇研报。每项 SOURCE 路径和层级身份与 r07 `records[knowledge_id].registered_sources[]` 精确绑定。

### 01. KB-71-HEALTH-REPORT-0F639F7487B8

- 现行 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/西王食品-000639-17年报及18年最坏时间已过-静候运动保健品龙头-17年报及18年-0f639f7487b8-6089da9b3f92__20260917.md`；SHA-256 `sha256:e8e568a9c9365d2020424dde7150f18065f436b45ba45ff884f58ac383c65216`。
- 登记 SOURCE：`SRC-20260917-001-0448`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/西王食品-000639-17年报及18年最坏时间已过-静候运动保健品龙头-17年报及18年-0f639f7487b8.md`；本轮真实 SHA-256 `sha256:770f07341ec6e563a28132eb4970e012a82050fbee4b148072ded5a8bb8c704f`。历史原 PDF：`missing_at_recorded_path`；历史声称指纹未复算。
- 有限命题/行位：转写 SOURCE:L2（旧标题观点）。
- 一方入口：[原发/官方文件](https://static.cninfo.com.cn/finalpage/2017-04-06/1203252524.PDF)；访问：`opened; issuer annual report; 2016 reporting year; 160 pages; P23 L954-L958`。
- 判定：`partial`；使用边界：`hold`。公司 2016 年报将 KERR 收购与运动营养布局表述为历史事实/当时计划；不支持转写题名所称 2017 年报结论或“最坏时间已过”。 原件身份/同版、数字图表、复用权及现时适用性仍未闭合；`activation_ready=false`。

### 02. KB-71-HEALTH-REPORT-17176CC5AAD6

- 现行 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/健康养老养生地产世联经验-17176cc5aad6-529fc04d7abe__20260917.md`；SHA-256 `sha256:846418d95092c0b6788767c4d50ec7fa90f09a787c7d9dd9f0ce3ee0a54c331b`。
- 登记 SOURCE：`SRC-20260917-001-0174`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/健康养老养生地产世联经验-17176cc5aad6.md`；本轮真实 SHA-256 `sha256:7b95f119da80ccb176fff9f21bff00acdff69e737655a738d69949371e2dbfb4`。历史原 PDF：`missing_at_recorded_path`；历史声称指纹未复算。
- 有限命题/行位：转写 SOURCE:L2（旧题名）。
- 一方入口：[原发/官方文件](https://www.worldunion.com.cn/)；访问：`opened; issuer current homepage; old report not located`。
- 判定：`insufficient`；使用边界：`hold`。官网能打开，但未找到所指 2015 年健康养老养生地产经验原稿；第三方镜像不作一方证据。 原件身份/同版、数字图表、复用权及现时适用性仍未闭合；`activation_ready=false`。

### 03. KB-71-HEALTH-REPORT-2594EFD924EC

- 现行 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/医疗保健行业-特色与创新引领升级-2594efd924ec-d079b3999584__20260917.md`；SHA-256 `sha256:9be92c243dd7636f513468a65c88a075d3ad6b35955c97d972a4b59f8c5f1dc6`。
- 登记 SOURCE：`SRC-20260917-001-0258`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/医疗保健行业-特色与创新引领升级-2594efd924ec.md`；本轮真实 SHA-256 `sha256:40523cbd1b0307bc774ee610fb3e5ecafe2c2b8ebb495b4f23752a3eb0982aca`。历史原 PDF：`missing_at_recorded_path`；历史声称指纹未复算。
- 有限命题/行位：转写 SOURCE:L2（旧题名）。
- 一方入口：`none`；访问：`no issuer original opened; official research index search_only`。
- 判定：`insufficient`；使用边界：`hold`。长江证券研究栏目不能证明旧《特色与创新引领升级》的发行版次、作者或主张。 原件身份/同版、数字图表、复用权及现时适用性仍未闭合；`activation_ready=false`。

### 04. KB-71-HEALTH-REPORT-53809FA2D9D3

- 现行 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/合生元-保健品逐步由品牌过渡为平台型公司-高增长可期-53809fa2d9d3-74a055cadcdf__20260917.md`；SHA-256 `sha256:e5ead9d15f75a771927a714bf4da6d788e89d5f553e15c07f3bbcf0079d134d2`。
- 登记 SOURCE：`SRC-20260917-001-0325`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/合生元-保健品逐步由品牌过渡为平台型公司-高增长可期-53809fa2d9d3.md`；本轮真实 SHA-256 `sha256:df02f47c2345ed0e441970169a908554531401ac15fb5cd5b224d5b87d2a3349`。历史原 PDF：`missing_at_recorded_path`；历史声称指纹未复算。
- 有限命题/行位：转写 SOURCE:L2（旧标题预测）。
- 一方入口：[原发/官方文件](https://www1.hkexnews.hk/listedco/listconews/sehk/2017/0822/ltn20170822852_c.pdf)；访问：`opened; issuer interim announcement; period ended 2017-06-30; 30 pages; P6 L179-L185`。
- 判定：`partial`；使用边界：`hold`。公司披露 Swisse 股权与业务扩展历史，不能证明券商研报的“平台化”评价、高增长预测或今天仍适用。 原件身份/同版、数字图表、复用权及现时适用性仍未闭合；`activation_ready=false`。

### 05. KB-71-HEALTH-REPORT-72C3BBF52F42

- 现行 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/华润三九-000999-收购保健品公司-加快发展大健康板块-点评报告-72c3bbf52f42-9cbc61c9c7ac__20260917.md`；SHA-256 `sha256:0b1df2801dafcb7def8ef6f97402d072f0a8de92fc864e02be6f4febaa4df394`。
- 登记 SOURCE：`SRC-20260917-001-0306`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/华润三九-000999-收购保健品公司-加快发展大健康板块-点评报告-72c3bbf52f42.md`；本轮真实 SHA-256 `sha256:4102faafbd8081a99086da732759d072e0f439b8289b429103b82e268fbffac5`。历史原 PDF：`missing_at_recorded_path`；历史声称指纹未复算。
- 有限命题/行位：转写 SOURCE:L2（收购题名）。
- 一方入口：[原发/官方文件](https://static.cninfo.com.cn/finalpage/2017-09-13/1203967720.PDF)；访问：`opened; issuer board announcement; meeting 2017-09-12; 1 page; P0 L8-L13`。
- 判定：`supported`；使用边界：`qualified`。狭义历史事件：华润三九董事会在 2017-09-12 审议收购山东圣海 65% 股权。只能归因公司公告，不确认旧中金研报同版、盈利预测或复用许可。 原件身份/同版、数字图表、复用权及现时适用性仍未闭合；`activation_ready=false`。

### 06. KB-71-HEALTH-REPORT-7D4F0992DEE2

- 现行 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/安琪酵母-600298-年报顺利收官-保健品潜力逐步释放-点评报告-7d4f0992dee2-39a1125ef6bd__20260917.md`；SHA-256 `sha256:b964c590f52f8692c3757d2577566cecd9b1cdf9c7cce7a00eea683ffe4ed284`。
- 登记 SOURCE：`SRC-20260917-001-0351`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/安琪酵母-600298-年报顺利收官-保健品潜力逐步释放-点评报告-7d4f0992dee2.md`；本轮真实 SHA-256 `sha256:d3d10124f021292c42b04dc48be02fb7faa2e2a526450e91337cf8e8b4fee780`。历史原 PDF：`missing_at_recorded_path`；历史声称指纹未复算。
- 有限命题/行位：转写 SOURCE:L2（旧年报点评题名）。
- 一方入口：[原发/官方文件](https://static.cninfo.com.cn/finalpage/2018-05-12/1204932442.PDF)；访问：`opened; issuer 2017 annual report; 167 pages; P11 L398-L403`。
- 判定：`partial`；使用边界：`hold`。年报确有 2017 年经营披露；不等于招商证券旧点评所称保健品潜力已实现或 2026 年可用。未复算财务表及预测。 原件身份/同版、数字图表、复用权及现时适用性仍未闭合；`activation_ready=false`。

### 07. KB-71-HEALTH-REPORT-98DE39C13885

- 现行 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/西王食品-000639-食用油稳健增长-保健品成本红利初现-98de39c13885-ef8ea17a5032__20260917.md`；SHA-256 `sha256:7c575b3c59d8403c5561be470232b70461f1ec531127ce701958f8297323f520`。
- 登记 SOURCE：`SRC-20260917-001-0467`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/西王食品-000639-食用油稳健增长-保健品成本红利初现-98de39c13885.md`；本轮真实 SHA-256 `sha256:1874240da31672795c8a59741bbacfecacdcb5dd844088380589866e5be5619c`。历史原 PDF：`missing_at_recorded_path`；历史声称指纹未复算。
- 有限命题/行位：转写 SOURCE:L2（旧标题判断）。
- 一方入口：[原发/官方文件](https://static.cninfo.com.cn/finalpage/2017-04-06/1203252524.PDF)；访问：`opened; issuer 2016 annual report; 160 pages; P23 L948-L958`。
- 判定：`insufficient`；使用边界：`hold`。公司较早年度披露与旧题名的成本红利/稳健增长同年口径不匹配，不作支持或反证。 原件身份/同版、数字图表、复用权及现时适用性仍未闭合；`activation_ready=false`。

### 08. KB-71-HEALTH-REPORT-AC18A9F13071

- 现行 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/农业行业-背靠大养殖-行业谋新变-被低估的动物保健品行业-ac18a9f13071-71a202c221be__20260917.md`；SHA-256 `sha256:b31f1ca275e626fbcdc1bbaeb13e112705c0fb7ae45c31e8841f3daefb4037e2`。
- 登记 SOURCE：`SRC-20260917-001-0203`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/农业行业-背靠大养殖-行业谋新变-被低估的动物保健品行业-ac18a9f13071.md`；本轮真实 SHA-256 `sha256:a7d49305f6ef6c6d057471aa0a187ff93cbcb1aef5beb48d6b6f63d00847f9f7`。历史原 PDF：`missing_at_recorded_path`；历史声称指纹未复算。
- 有限命题/行位：转写 SOURCE:L2（旧标题判断）。
- 一方入口：`none`；访问：`no matching first-party issuer report opened`。
- 判定：`insufficient`；使用边界：`hold`。未找到中金该动物保健品报告发行方原页；公开检索线索不能证明“被低估”或当前投资价值。 原件身份/同版、数字图表、复用权及现时适用性仍未闭合；`activation_ready=false`。

### 09. KB-71-HEALTH-REPORT-AFFCC0D92E7A

- 现行 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/合生元-01112-达摩克利斯之剑落地-全球保健品巨头启航-affcc0d92e7a-11ae5acfee0e__20260917.md`；SHA-256 `sha256:16de6fb36ede5f7998de46d67e5bac4bbac61ccff952fd92083e8eb7e6898b57`。
- 登记 SOURCE：`SRC-20260917-001-0323`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/合生元-01112-达摩克利斯之剑落地-全球保健品巨头启航-affcc0d92e7a.md`；本轮真实 SHA-256 `sha256:b1913fcc6185b9448c743bd6bee9378e65e29f015385cafcce8396e6d4801dbe`。历史原 PDF：`missing_at_recorded_path`；历史声称指纹未复算。
- 有限命题/行位：转写 SOURCE:L2（旧标题判断）。
- 一方入口：[原发/官方文件](https://www1.hkexnews.hk/listedco/listconews/sehk/2017/0822/ltn20170822852_c.pdf)；访问：`opened; issuer interim announcement; period ended 2017-06-30; 30 pages; P6 L175-L185`。
- 判定：`partial`；使用边界：`hold`。公司披露名称变更及 Swisse 股权历史，只是背景；“全球保健品巨头启航”属券商判断，不是交易所公告事实。 原件身份/同版、数字图表、复用权及现时适用性仍未闭合；`activation_ready=false`。

### 10. KB-71-HEALTH-REPORT-BA639EFE4ABA

- 现行 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/医疗保健行业的数字化重塑-1-ba639efe4aba-2cfff40b7cd4__20260917.md`；SHA-256 `sha256:069509f65f8d4bf0bd6eaebf31221e2855aebb81d7d6776520f66f97b9a1b14f`。
- 登记 SOURCE：`SRC-20260917-001-0279`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/医疗保健行业的数字化重塑-1-ba639efe4aba.md`；本轮真实 SHA-256 `sha256:55222a5b7e46a73109729f4e52b9423fcb6d71aa8e494a1f5d4e0c6a85dd44e6`。历史原 PDF：`missing_at_recorded_path`；历史声称指纹未复算。
- 有限命题/行位：转写 SOURCE:L2（题名与机构候选）。
- 一方入口：[原发/官方文件](https://www.ibm.com/downloads/cas/KJAWDJDE)；访问：`opened; IBM-origin report; 20 pages; P0 L0-L1`。
- 判定：`supported`；使用边界：`qualified`。仅支持 IBM 官方可读文档存在、题名含“医疗保健行业的数字化重塑”；没有旧 PDF 真字节对照，不能认定同版或验证报告图表/医疗效果。 原件身份/同版、数字图表、复用权及现时适用性仍未闭合；`activation_ready=false`。

### 11. KB-71-HEALTH-REPORT-C0D68CC0F70E

- 现行 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/2024中国个人养老金发展报告-c0d68cc0f70e-c244d66f98ba__20260917.md`；SHA-256 `sha256:0d423a9ea47ee153a1420a7f0c2f8dc2883eda818b72ee2932148fff7cdd27d4`。
- 登记 SOURCE：`SRC-20260917-001-0064`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/2024中国个人养老金发展报告-c0d68cc0f70e.md`；本轮真实 SHA-256 `sha256:15b2eacbe0d5b91852c0e2f7f9639982978457094aba7b75c8e152f5f1632630`。历史原 PDF：`missing_at_recorded_path`；历史声称指纹未复算。
- 有限命题/行位：转写 SOURCE:L2（2024 题名）。
- 一方入口：[原发/官方文件](https://www.bjstb.gov.cn/bjtb/zwgk/zccs11/1342655/index.html)；访问：`access_failed; official policy page returned Internal Error; not a report-original match`。
- 判定：`insufficient`；使用边界：`hold`。未取得《2024中国个人养老金发展报告》原发机构及原页；制度政策与该研究报告不能互代。 原件身份/同版、数字图表、复用权及现时适用性仍未闭合；`activation_ready=false`。

### 12. KB-71-HEALTH-REPORT-F055F1976B4B

- 现行 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/保健品行业深度报告-行业依旧朝阳-变革接踵而至-精选顺势龙头-1-f055f1976b4b-d230a6b78d8f__20260917.md`；SHA-256 `sha256:694eaf2066d7d42b89da3f11caad70fc084929ca3130fc48a5929a1e9f600be7`。
- 登记 SOURCE：`SRC-20260917-001-0153`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/保健品行业深度报告-行业依旧朝阳-变革接踵而至-精选顺势龙头-1-f055f1976b4b.md`；本轮真实 SHA-256 `sha256:854d265f272824479d100b9d53a88ba78605b916d9915758767a4da6f989cfa1`。历史原 PDF：`missing_at_recorded_path`；历史声称指纹未复算。
- 有限命题/行位：转写 SOURCE:L2（旧标题判断）。
- 一方入口：`none`；访问：`no issuer original opened`。
- 判定：`insufficient`；使用边界：`hold`。华创证券旧报告原发页面未获；“朝阳/龙头”评价和数据没有独立来源适用性核查。 原件身份/同版、数字图表、复用权及现时适用性仍未闭合；`activation_ready=false`。

### 13. KB-71-HEALTH-REPORT-F3A3309929D7

- 现行 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/食品饮料行业电商专题报告-休闲零食景气度较高-保健品环比有改善-f3a3309929d7-9ff9e417da6b__20260917.md`；SHA-256 `sha256:efc120d94600003a9fa705d4342493a8f8811a68b01cfe726405818a79a7da73`。
- 登记 SOURCE：`SRC-20260917-001-0551`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/食品饮料行业电商专题报告-休闲零食景气度较高-保健品环比有改善-f3a3309929d7.md`；本轮真实 SHA-256 `sha256:1245a425390c07815b3c85d2b1132479251e6cdccbb9ec6a24d9fedaee48276d`。历史原 PDF：`missing_at_recorded_path`；历史声称指纹未复算。
- 有限命题/行位：转写 SOURCE:L2（旧标题判断）。
- 一方入口：`none`；访问：`no issuer original opened`。
- 判定：`insufficient`；使用边界：`hold`。未取得国泰君安这份电商专题原稿；休闲零食景气和保健品环比判断需报告期、指标与底表，不用其他同题报告替代。 原件身份/同版、数字图表、复用权及现时适用性仍未闭合；`activation_ready=false`。

## 统一未决与后续边界

- 本轮所获公司年报/公告或 IBM 官网文档均非已登记转写稿所对应旧 PDF 的真实字节验证；一些还是不同年份、不同发行主体或不同体裁。金融、医疗、保健及养老金相关主张不得据此作为 2026 年决策建议。
- 13 项的原 PDF 真实页数、图表/OCR 覆盖、券商原始发行版次、商业再用/转发权、整文个人信息和当前适用性仍未解决；`review_due_at` 到期不等于已失效，也不刷新 `last_verified_at`。
- 只新增本报告；正式 KB、已登记 SOURCE、四索引、控制页、数据库、向量、集合、Provider、Portable、Live、Current 均未改。若后续需状态/投影变更，需精确目标、现时前态、权利隐私和负责人验收另行绑定。

<!-- PAISHU_META updated_at=2026-09-29 last_verified_at=null authority_scope=project-review-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=review supersedes=none superseded_by=none -->

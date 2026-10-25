# HEALTH26 第一方现时来源与历史原件分离核验

- 核验日：2026-09-29（Asia/Shanghai）。知识库唯一负责人：PAISHU。本件是治理证据，不是正式知识文档或发布回执；`mutation_authority=false`，26 项 `activation_ready=false`。
- 精确范围：r22 全库台账 `review_health_pdf_mismatch` 8 项与 `review_health_nonpdf_missing` 18 项，合计 26 个完整 knowledge_id；不覆盖另外 533 个健康 PDF 缺失项或 99 个其他 review 项。
- 前态真 SHA-256：`FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json`=`1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；`REVIEW658_SINGLE_PASS_TASK_QUEUE__r07__20260929.json`=`a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`；`REVIEW658_CORE_FORMAT_AUDIT__r06__20260929.json`=`a57c2de4f4690eea62296ae32e95efbef7cc49c719e7ba506c2250e66b4861b1`。写前控制页检查点 `FULL_LIBRARY_CLOSURE_CONTROL__20260929.md`=`fd96abf5c1c333aba071ad70c832773ad0ec7187ad4aa6238c330d374d721179`，仅供状态导航，不构成授权来源。
- 互斥子证据：[8 项 PDF 版次](HEALTH26_PDF_MISMATCH_PART__20260929.md) SHA-256 `d1d2e2907d944bda3746f1c04a7f85966eb40bb696fd018f413c86fe268dfd8b`；[18 项非 PDF](HEALTH26_NONPDF_MISSING_PART__20260929.md) SHA-256 `69c2215c065d01de3261c2c204f3a93a25fe8cc9e87a6fc03839bd0f8691f0e2`。各项登记 SOURCE ID、现行 MD/SOURCE 真指纹、第一方地址、访问状态、资料期、页数或不可得原因和主张范围见对应子证据；本件不重复版权原文。

## 跨分区验收与精确结论

我独立按 r22/r07 重新取得 26 项全集，重算 **26 份当前 MD + 34 份登记 SOURCE = 60 个文件**的 SHA-256，全部与当前记录一致。两张子表分别恰好覆盖 8 和 18 个完整 ID，交集为空、并集为 26。此项只是当前登记层字节一致；不恢复历史原始 PDF/Office/图片，也不证明旧原件与后来可得网页或 PDF 同版。

| 范围 | 完整 knowledge_id | 有界来源判断 | 整文处置 |
| --- | --- | --- | --- |
| PDF | `KB-71-HEALTH-REPORT-4798E4272FF3` | 太保公开发行记录可核；第三方插页，原正文未读；原命题证据不足 | `hold` |
| PDF | `KB-71-HEALTH-REPORT-52E9AECF754E` | FAO 2017 报告中的限定历史指标有官网书目／本地现存 PDF 支持，旧版不明 | `hold` |
| PDF | `KB-71-HEALTH-REPORT-55300EC7432F` | IBM 2015 年调查的特定高管群体意向部分支持；非现实疗效 | `hold` |
| PDF | `KB-71-HEALTH-REPORT-74E0B9706D57` | 同一 IBM 新来源，仅部分支持历史调查范围；本 ID 旧版独立待核 | `hold` |
| PDF | `KB-71-HEALTH-REPORT-7CA415CC1CD4` | WCRF 2018 报告身份／方向部分支持；非个体诊疗结论 | `hold` |
| PDF | `KB-71-HEALTH-REPORT-D2FCDB5630B4` | 太保公开发行记录可核；第三方插页，原正文未读；原命题证据不足 | `hold` |
| PDF | `KB-71-HEALTH-REPORT-DF9B7602C349` | FAO 2014–2016 指标范围部分支持；旧 OCR 数值有错误 | `hold` |
| PDF | `KB-71-HEALTH-REPORT-E6FF4F7B77EF` | 太保发行身份部分支持；2030 年预测非 2026 已发生事实 | `hold` |
| 非 PDF | `KB-71-HEALTH-REPORT-06E658DF3FCD` | 官方 2030 目标片段部分支持；文章前瞻未核实绩 | `hold`，窄命题 `qualified` |
| 非 PDF | `KB-71-HEALTH-REPORT-146A899D6EF0` | 出版者页面仅证相关报告存在；旧 JPG 未匹配 | `hold` |
| 非 PDF | `KB-71-HEALTH-REPORT-268190A94B58` | 历史作者观点部分可归因；护理员缺口数字待原统计 | `hold`，窄命题 `qualified` |
| 非 PDF | `KB-71-HEALTH-REPORT-27DB3D59413F` | 旧单页图主体不可辨；证据不足 | `hold` |
| 非 PDF | `KB-71-HEALTH-REPORT-3FE40F44D1CC` | 多篇汇编，单一来源身份不成立；证据不足 | `hold` |
| 非 PDF | `KB-71-HEALTH-REPORT-4800F5066BDD` | 基金图缺名称、期间、分母；证据不足 | `hold` |
| 非 PDF | `KB-71-HEALTH-REPORT-49C53DFFB264` | 历史政策目标／作者说法有界；项目数及经营结论未核 | `hold`，窄命题 `qualified` |
| 非 PDF | `KB-71-HEALTH-REPORT-4A9262955669` | 内部专有规划，未外搜；原件及授权不足 | `local-only hold` |
| 非 PDF | `KB-71-HEALTH-REPORT-5247ADCB112B` | 2021 全国预期寿命均值有官方证据；个体养老金推论不成立为已证事实 | `hold`，窄命题 `qualified` |
| 非 PDF | `KB-71-HEALTH-REPORT-78828578DD37` | 签到资料仅本机元数据核查；SOURCE `restricted` / KB `internal` 冲突 | `local-only hold` |
| 非 PDF | `KB-71-HEALTH-REPORT-9BAF3CE7CFCD` | 旧图 OCR 不足；证据不足 | `hold` |
| 非 PDF | `KB-71-HEALTH-REPORT-C5E4690847F9` | 记者转述不等于数据生产者原报告；证据不足 | `hold` |
| 非 PDF | `KB-71-HEALTH-REPORT-C8818CEF4F2A` | 旧图无可靠命题；证据不足 | `hold` |
| 非 PDF | `KB-71-HEALTH-REPORT-CFE7CCEF31FE` | 平台历史消费描述部分支持；旧 PNG 身份未证 | `hold`，窄命题 `qualified` |
| 非 PDF | `KB-71-HEALTH-REPORT-E6BAAA9C4630` | 官方分类可核；课程转写与前瞻原发不同源，预测未验兑现 | `hold`，窄命题 `qualified` |
| 非 PDF | `KB-71-HEALTH-REPORT-F0D651D43060` | 内部商业计划未外搜，授权不足 | `local-only hold` |
| 非 PDF | `KB-71-HEALTH-REPORT-F6AFC0BF6406` | 专有商业计划未外搜，授权不足 | `local-only hold` |
| 非 PDF | `KB-71-HEALTH-REPORT-FDED17DE62CB` | 旧 DOCX 原发不可核，标题问题并非事实结论 | `hold` |

表中 `qualified` 只允许带来源、历史时点、统计口径的**窄命题内部证据评估**，绝非整文可用、对外复用、知识激活或向量写入资格。两个第三方插页项因安全停读，其旧知识原命题应判 `insufficient/not_reviewed`；子报告中的 `not_factual` 只适用于“本轮未选择其原正文事实主张”这一审查范围，不可误读为原文全部非事实。

## 第一方访问抽核与版本门

- 我独立打开[中国太保主站发布页](https://www.cpic.com.cn/c/2021-10-28/1628746.shtml)，正文可读并写 10 月 29 日联合发布；该页 PDF 链接在本轮网页读取中超时。8 项子报告的“主站直接请求 403”是其访问路径结果，不应概括为所有读取工具均无法打开主站。官网报道不证明远端 PDF 字节等于本机登记 PDF，更不证明三份历史 PDF 同版。
- 我独立打开 [IBM 官方 PDF](https://www.ibm.com/downloads/cas/ZGRXG9DX)：网页阅读显示物理 23 页，封面身份与“熟悉认知计算的医疗保健高管”的调查子群可定位；它不证明现实临床疗效或两个旧 25 页原件的版次。
- 我独立重开[中央《“健康中国2030”规划纲要》官方刊载正文](https://app.www.gov.cn/govdata/gov/201610/25/391793/article.html)，其 2030 年数值是**规划目标**，不得与已达成实绩混写。18 项子报告中无法打开的卫健委原页与经济观察网原发页保持 `access_failed`，转载只作为线索。
- 现时公开 URL 的 `published_at` 与 `source_date` 须按网页正文和资料期分别记；URL 中年份、抓取时间、PDF 存储路径或本地文件修改时间都不是发布日。旧原件缺失与新网页可访问是两个不同事实；HTML 无 PDF 物理页数，未下载附件记 `not_verified`，不编造 0 页。

## 尚未闭环的门槛与后续可执行工作

1. 26 项的历史原件或其同版关系、整篇代表图表/数字、著作与商业复用许可、完整隐私、现时适用性及 PAISHU 对具体知识版本的接受均未齐；不刷新 `last_verified_at`。现行 26 项保持 `review`，不可自动更新状态或向量。
2. `4798…`、`D2FC…` 两项第三方插页继续隔离；`788285…` 的访问级别冲突须走独立精确目标、前态与授权路径，不在本波改写。四项专有/签到资料不进入公开检索或外部处理。
3. 可在下一份**精确哈希绑定**计划中，仅针对已定位的窄历史命题准备 review 新版候选，同时保留旧 SOURCE、旧版本与四索引关系；数字和医疗／金融建议必须先回查原图、方法与现时第一方证据。候选不等于激活。已审而无新证据的条目维持 hold，不再循环搜索同一题名。

本波只新建三个治理证据 MD；正式知识、SOURCE、四索引、控制页、access tier、数据库、向量、集合、Provider、Portable、Live、Current 均未修改。

<!-- PAISHU_META updated_at=2026-09-29 last_verified_at=null authority_scope=local-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=partial supersedes=none superseded_by=none -->

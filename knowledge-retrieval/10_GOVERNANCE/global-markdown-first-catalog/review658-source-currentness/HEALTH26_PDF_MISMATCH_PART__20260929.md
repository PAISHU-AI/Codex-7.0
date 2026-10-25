# HEALTH26：PDF 版次不匹配 8 ID 第一方现时入口复核

- 核查日：2026-09-29（Asia/Shanghai）；知识负责人：PAISHU；本文件仅为治理证据，`mutation_authority=false`、`activation_ready=false`。范围严格限 r22 台账中 `disposition=review_health_pdf_mismatch` 的 8 个完整 ID，不等于 HEALTH26 全部 26 项或全库激活验收。
- 冻结前态：`FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；`REVIEW658_SINGLE_PASS_TASK_QUEUE__r07__20260929.json` SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`；`REVIEW658_CORE_FORMAT_AUDIT__r06__20260929.json` SHA-256 `a57c2de4f4690eea62296ae32e95efbef7cc49c719e7ba506c2250e66b4861b1`，均为本轮实算。
- 复用既有 [8 项 PDF 实审](../HEALTH8_PDF_VERSION_INTEGRATED__20260928.md)、[养老发行页补证](../HEALTH8_JMY_PUBLISHER_PAGE_FOLLOWUP__20260928.md) 和 [假核验日期修复回执](../HEALTH8_FALSE_VERIFICATION_DATE_INDEX_REPAIR__20260928.md)，不把 2026-09-28 的旧网页访问称为今日访问。8 个历史 Downloads PDF 精确路径在既有实审中均缺失；历史 PDF SHA 不能复算。现存登记 PDF 是独立来源，不能用同题、局部语句或页数追认旧 PDF 同版。
- 本轮逐 ID 重算 8/8 当前正式 MD、13/13 唯一登记 SOURCE 的 SHA-256，全部与 r22／本地 `SOURCE_INDEX.md` 一致；只进行字节指纹核对。`4798…` 与 `D2FC…` 带 `third_party_insert=true`，不读取其正式 MD 或旧转写正文，也不引述其中个人/客户内容。其余 6 项仅复用既有有界本地页证，不重做整篇 OCR。

## 第一方证据入口与实际页数

| 家族 | 本轮实际打开的第一方页面或 PDF；获取状态 | 出版／资料期、现存登记 PDF 页数与版次关系 |
| --- | --- | --- |
| 中国太保／社科院养老白皮书 | [中国太保移动官网报道](https://m.cpic.com.cn/c/2021-11-11/1629246.shtml)可在网页工具读取，页面写明双方于 **2021-10-29** 联合发布；[集团官网原页](https://www.cpic.com.cn/c/2021-10-28/1628746.shtml)及其 [PDF 链](https://www.cpic.com.cn/upload/pdf/bxzx/jmylghh.pdf) 本轮直接访问均 **403**，未取得远端 PDF 字节。移动网页工具显示的是约两个月前抓取内容，不等于今日官网实时可取。 | 当前登记 `SRC-20260922-005/jmylghh.pdf` 本机 `pdfinfo` **75 页**，后段解析有已记录故障；不是历史三份旧 PDF 的同版证明。报道只支持发行方与活动日，不证明个人养老金现时建议、商业复用或再发布权。关系：`related_newer`／旧件 `unavailable`，非 `exact`。 |
| FAO 非洲 2017 | [FAO 官方书目页](https://www.fao.org/family-farming/detail/en/c/1062954/)实见题名、2017 年、ISBN `978-92-5-109981-0` 和历史 2016 年 22.7%／224.3 百万人指标；[FAO 发布说明](https://www.fao.org/africa/news-stories/news-detail/The-number-of-people-suffering-from-chronic-undernutrition-in-sub-Saharan-Africa-has-increased-/)记 **2017-11-16**。官网 PDF 入口 `a-i7967e.pdf` 本轮网页工具直取 **403**；终端 HEAD 经 FAO 仓储重定向，未取得 PDF 字节。 | 当前登记 `SRC-20260922-002/a-i7967e.pdf` 本机 **108 页**；旧转写标 118 页，旧 PDF 缺失。网页支持报告身份与限定历史数值，不支持今日非洲现状。关系：`related_newer`／旧件 `unavailable`，非 `exact`。 |
| IBM 医疗认知未来 | [IBM 官方医疗报告目录](https://www.ibm.com/cn-zh/services/insights/industry-health)实见题名，点击得到 [IBM 官方 PDF](https://www.ibm.com/downloads/cas/ZGRXG9DX)；网页工具实际打开并报告 **23 页**。本地旧实审据 PDF 末页定为 **2015-09** 出版月份。 | 当前登记 `SRC-20260922-006/ZGRXG9DX.pdf` 亦 **23 页**；两个旧转写各标 25 页，旧 PDF 均缺且历史摘要不同。官方 PDF 仅支持现存版身份与当年调查口径；网页工具未取得远端字节 SHA，不声称与本地 PDF 字节相同。关系：`related_newer`／旧件 `unavailable`，非 `exact`。 |
| WCRF/AICR 癌症报告摘要 | [WCRF 官方摘要页](https://www.wcrf.org/research-policy/library/diet-and-cancer-report-2018-summary/)仍提供 [英文 PDF](https://www.wcrf.org/wp-content/uploads/2024/11/Summary-of-Third-Expert-Report-2018.pdf)，本轮网页工具实际打开并报告 **116 页**；[WCRF 推出说明](https://www.wcrf.org/about-us/news-and-blogs/a-blueprint-to-beat-cancer/)记 **2018-05-24**。 | 当前登记 `SRC-20260922-004/Summary-of-Third-Expert-Report-2018.pdf` 本机 **116 页**；旧转写标 127 页，旧 PDF 缺失。远端路径含 `2024/11` 只是站点存储路径，不可当作报告新版发布日期；未取远端 SHA。关系：`related_newer`／旧件 `unavailable`，非 `exact`。 |
| FAO 欧洲及中亚 2017 | [FAO 发布页](https://www.fao.org/newsroom/detail/New-FAO-report-reveals-food-insecurity-nutrition-problems-in-Europe-and-Central-Asia/en)实见 **2017-12-04** 发布、报告题名及 **2014–2016** 年 FIES 指标范围；其官方 PDF 入口 `a-i8194e.pdf` 本轮网页工具直取 **403**，终端 HEAD 经仓储重定向未拿到 PDF。 | 当前登记 `SRC-20260922-003/a-i8194e.pdf` 本机 **80 页**；旧转写标 87 页，旧 PDF 缺失。网页支持出版身份与历史范围，不证明今日区域状况。关系：`related_newer`／旧件 `unavailable`，非 `exact`。 |

`related_newer` 在这里仅表示“后来登记、题名／主题局部对应的独立可得来源”，**不**表示出版时间较旧 PDF 更新、同版或正式替代。上表页数来自本机已登记 PDF 的既有 `pdfinfo` 实审，IBM/WCRF 的远端页数另有本轮网页 PDF 打开证据；中国太保与 FAO 远端 PDF 页数本轮不可得，不能拿本机页数冒充远端实测。

## 8 个完整 ID 的逐项限定结论

| 完整 knowledge_id；来源 ID | 本轮代表命题判断 | 全文处置／待解决点 |
| --- | --- | --- |
| `KB-71-HEALTH-REPORT-4798E4272FF3`；`SRC-20260917-001-0359`、`SRC-20260922-005` | `not_factual`：本轮只核公开发行方、报告存在及 2021-10-29 活动日，不读取有第三方插入标记的原正文。 | `hold`；旧 PDF 缺失、现存 PDF 后段损坏、整文隐私和权利未放行。 |
| `KB-71-HEALTH-REPORT-52E9AECF754E`；`SRC-20260917-001-0020`、`SRC-20260922-002` | `supported`，仅指 FAO 在其 **2017 报告**所述的 2016 年撒哈拉以南非洲营养不足率／人数；官方书目与发布页有界相互印证。 | `hold`；118→108 页旧新版关系未证，2026 现况、图表全部口径、复用许可和整文隐私未核。 |
| `KB-71-HEALTH-REPORT-55300EC7432F`；`SRC-20260917-001-0236`、`SRC-20260922-006` | `partial`：官方 23 页 PDF 支持 **2015 年调查中熟悉认知计算的高管**的意向，不证明医疗技术现实疗效；旧 OCR 的子群／分母不完整。 | `hold`；旧 `(1)` PDF 缺失、25→23 页版次未证，作者联系信息和商业复用未处理。 |
| `KB-71-HEALTH-REPORT-74E0B9706D57`；`SRC-20260917-001-0237`、`SRC-20260922-006` | `partial`：与上一项共用官方新 PDF，但另一历史旧 PDF 的真实版次无法由相似转写推断。 | `hold`；旧件、独特信息、联系信息、复用权与现时适用待核。 |
| `KB-71-HEALTH-REPORT-7CA415CC1CD4`；`SRC-20260917-001-0434`、`SRC-20260922-004` | `partial`：WCRF 官方当前 PDF 和 2018 推出页支持报告身份与当年防癌建议方向；不作个体诊疗结论。 | `hold`；127→116 页旧新版关系未证；登记 PDF `copy:no` 权限、医学现时适用和商业传播权待核。 |
| `KB-71-HEALTH-REPORT-D2FCDB5630B4`；`SRC-20260917-001-0358`、`SRC-20260922-005` | `not_factual`：本轮仅核公开发行记录，因第三方插入标记，不读取本项原正文或客户数据。 | `hold`；与 `4798…` 同 PDF 家族但不能据相似性合并，旧件/隐私/权利/样本口径未决。 |
| `KB-71-HEALTH-REPORT-DF9B7602C349`；`SRC-20260917-001-0019`、`SRC-20260922-003` | `partial`：FAO 发布页支持 2017 报告、2014–2016 FIES 历史范围；旧 OCR 对 `N1`／小数有已记录错误，不采旧数值为准。 | `hold`；87→80 页版次、完整图表脚注、最新资料期与权利待核。 |
| `KB-71-HEALTH-REPORT-E6FF4F7B77EF`；`SRC-20260917-001-0360`、`SRC-20260922-005` | `partial`：公开发行身份可证；旧实审对现存 PDF 的 2030 年养老预测仅有有告警局部页定位，不能当 2026 年已发生事实。 | `hold`；旧 PDF 缺失、现存 PDF 后段解析故障、预测依据／权利／适用待核。 |

## 字节核对与未解除门禁

8 份 MD 的完整真 SHA（按上表顺序）：`1a4bf5a595b9355e21a1584dd46a9783c039dd18807632bc895a563e7c8ce23f`、`dc5077ea51ec54673082ceaa1697f5e0d3ddf4b8e19fb4b34201f52c57de0360`、`2a72d272e64151baa5c2e8ca1df4afb33366f8fbcccfdadf4c3c8eb5aaf28899`、`302a4979759737679badc921b9c58a0fa525aaa5e39402f5908c740d6eaaf0f4`、`8bf195a1305ad5681dc6dbf7e217a467ee92dec96672d2e55320b70560793bda`、`ef439b85eb60e213c2aa878a7670cac3d47b2a25b789ca735dd9992b1ae42072`、`b07601fca8c176f3845528f4e5e9399209f8cbd1eebc861923cd8256a94f093e`、`55cc65cdeceb98940a6fabe0f15b391c14677fbb9e80b62fd7680859fa31020f`。各自路径由 r22 的 `current_document_path` 精确绑定。

13 个唯一 SOURCE 真 SHA：`SRC-20260917-001-0359=06c4ad4d9a6da7436192a5da1cf92cbecf3d7e09f3ba1384ca0f93a07a2da499`；`0020=96c801c9aa5155a4e8425d56f94f9de4e6c64995c6cb2ff108ddb83e44718c1d`；`0236=b8a0e45443817f84105cdac58d93fe50a7795f5215e1f74b5529ea0214bf6ffc`；`0237=6e058a86b40295acee810a9f2d1717fb1cbd0fde15fa1fd9aec03cdb3c80ede5`；`0434=908995000932e44affd32966afd5eddd1a720f1cb4fbca32986316d158b46adc`；`0358=2045166ec315e19dbd1d5cbd4e690a0b19c9e487fff7a165015d9166d0b50758`；`0019=b54840efdb2afa88ef7457db4f6a69919e7a82e9b1a6dae2e52a3e4ab4416306`；`0360=8651cbf2cb6782e5bb2398b63639a814da2c4ba4e254dffc33fe05d15caf3195`（这 8 个短号均在 `SRC-20260917-001-` 下）；`SRC-20260922-002=635f779352e2ea31a8e1e4d92feff9c5b22ff4050caf3a992b0752b4a7c0c5bd`；`003=76a4e51111006de22fc909e141cf156846189bfc45a1bc50f2faaecfb20e9836`；`004=7d063e71452ff99961cd7e8a169862e440b5c02ff88e93c5aab2135c158726aa`；`005=1e1a8f652d89391aa2dc42dc13f0ffabd7d6092bdbb5780a757d98194334b331`；`006=6df59d726a2e31320663ce3f778d7d362deff08fc634411845ebf68c097e89a5`（后四个短号均在 `SRC-20260922-` 下）。实际路径以本资产 `SOURCE_INDEX.md` 为准，未改源文件。

旧 [假核验日期修复回执](../HEALTH8_FALSE_VERIFICATION_DATE_INDEX_REPAIR__20260928.md)已使本地索引 6 格 `last_verified_at` 恢复为 `null`，这不是有效性核验。余下日期/版本派生问题须按**当前**索引另做精确前态审查；不得复用旧报告中的预修复 SHA。8/8 的旧原件、整文权限／隐私／权利、现时适用与 PAISHU 对具体知识版本的接受仍未齐。处置为 **8 hold、0 qualified 激活、0 exclude、0 向量或外发**；本轮 `last_verified_at` 不刷新。未修改正式 KB、SOURCE、索引、控制页、数据库、向量、Provider、Portable、Live、Current。

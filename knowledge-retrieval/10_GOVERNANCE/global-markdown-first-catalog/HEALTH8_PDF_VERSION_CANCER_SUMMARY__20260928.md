# HEALTH8 癌症预防报告摘要：1 ID PDF 版次与主张审查

- 审查日：2026-09-28（Asia/Shanghai）；CIO / Data Governance Owner；`mutation_authority=false`。本报告只处理完整 ID `KB-71-HEALTH-REPORT-7CA415CC1CD4`，不更改正式知识。
- 冻结输入 `HEALTH8_PDF_VERSION_SELECTION__20260928.json` 实算 SHA-256 `5b52023af979ea7b0503f6ae35f713e8983036fcbb13e46dc7274223e765a085`；现行 r09 台账实算 `a6aa285aa761b18d9d997f1628f660319a0a8d5841fe006c534ba03dec7e71b1`。r09 仍列此 ID 为 `review/internal/pending_review`，`disposition=review_health_pdf_mismatch`；旧 658 矩阵仅作阻碍线索。
- 检索边界：按完整 ID 查 r09、旧矩阵及本资产四索引对应行，再读本 ID 正式 MD、旧 PDF 转写 SOURCE 和新登记 PDF。未检索未授权密级、WORKSPACE/ARCHIVE/EXPORT、向量副本；未把公开网页或版式近似当作旧原件的字节证据。

## 三层证据与旧原件状态

| 层 | 当前核验 | 能证明与不能证明 |
| --- | --- | --- |
| 历史原 PDF | 旧记录路径 `/Users/hinchamtsang/Downloads/行业文件/保健/膳食、营养、运动与癌症：全球观点摘要（英文版）.pdf` 本轮逐路径 `test -e` 为**不存在**；历史记载 SHA-256 `7ca415cc1cd4a42d79306b240949a9a3a9c96199e5d7e8c17f681291ece77f29` | 旧 SHA 是历史登记值，本轮不能重算，也不能由新 PDF 追认。旧转写称曾按授权删除原件，该历史处置说明不代替现时字节。 |
| 现存旧转写 SOURCE | `SRC-20260917-001-0434`，本资产 `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/膳食-营养-运动与癌症-全球观点摘要-英文版-7ca415cc1cd4.md`，实算 SHA-256 `908995000932e44affd32966afd5eddd1a720f1cb4fbca32986316d158b46adc` | 转写记录旧 PDF 为 127 页、其中 123 页图片 OCR，原 `publisher/publication_date` 待核。它是旧版的派生文字与历史路径记录，不能重建旧页图表或验证 OCR 正误。 |
| 现存登记 PDF | `SRC-20260922-004`，本资产 `00_知识源文件_SOURCE/SRC-20260922-004/Summary-of-Third-Expert-Report-2018.pdf`，实算 SHA-256 `7d063e71452ff99961cd7e8a169862e440b5c02ff88e93c5aab2135c158726aa`，与 selection、SOURCE_INDEX 一致；`pdfinfo` 为 **116 页**、5,240,690 字节、Letter、PDF 1.7 | 现存文件可打开与渲染，提供一方报告摘要的具体可见内容；它和旧记录 SHA 不同，127 对 116 页也不同。局部主题一致不证明同一物理版本、完整内容等同或可替代旧 PDF。 |
| 当前正式 MD | `10_知识文档_KB/膳食-营养-运动与癌症-全球观点摘要-英文版-7ca415cc1cd4-8d7b905f1ecb__20260917.md`，实算 SHA-256 `8bf195a1305ad5681dc6dbf7e217a467ee92dec96672d2e55320b70560793bda`，与 selection/r09 一致 | v1.0 外层已把新 PDF 注册为 `source_ref` 并记录 `source_date=2018-05-24`，但 `last_verified_at=null`、`status=review`；正文仍嵌入旧 127 页 OCR 转写。新源链接不使旧 OCR 自动改为 116 页同版转写。 |

本资产四索引（KNOWLEDGE/SOURCE/VERSION/TAG）本轮实算 SHA-256 分别为 `ba2fd3250be1bca667d8abd437f201e18abba96bcd6e31049ca1d2701856648c`、`bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052`、`bc2d61f70cf3c7bff5aa47a7a2d375855c7ca610ca3551a077e15e04c51c8b79`、`4b481b395bc2f8f5a1275a08273b7ddfa9b199763cd74b64744e12999ccf0bcb`。对应行指向上述 MD 和 `SRC-20260922-004`；`VERSION_INDEX` 的 `is_current=true` 只是当前版本指针，不是内容 active 验收。

**索引字段冲突**：本地 `KNOWLEDGE_INDEX.md` 第 438 行的第 9 列是 `last_verified_at=2018-05-24`，第 10 列 `review_due_at=2026-09-22`，而正式 MD 分别为 `null`、`2026-09-17`。`2018-05-24` 是 MD 的 `source_date`，不能挪作负责人核验日期。全局 `KNOWLEDGE_INDEX.md` 第 389 行在这两字段仍为 `null`、`2026-09-17`，与 MD 一致。本地 `VERSION_INDEX.md` 第 441 行与全局 `VERSION_INDEX.md` 第 408 行的 `updated_at=2026-09-17`，也都与正式 MD 的 `updated_at=2026-09-22` 不一致；`generated_at=2026-09-17` 则一致。导航和文件哈希准确不等于这些日期字段准确，本轮不据猜测改写任一索引。

## PDF 身份、可读性、首页与代表页

`pdfinfo` 的 Title 为 `Diet, Nutrition, Physical Activity and Cancer: a Global Perpective`（元数据本身漏写 `s`），Author 为 `AICR/WCRF`，CreationDate 为 2019-06-13；创建时间是该 PDF 文件元数据，不能改写报告的 2018 年发表时间。已用 `pdftoppm` 本机渲染并目检物理页 1、2、4、50、52、57、60、115：

- **首页物理页 1**：可视标题正确拼为 `Diet, Nutrition, Physical Activity and Cancer: a Global Perspective`，副题 `A summary of the Third Expert Report`，有 WCRF、AICR、Continuous Update Project 标识。物理页 4 的引用格式明确写 WCRF/AICR、2018 Third Expert Report、ISBN（PDF）`978-1-912259-47-2`。这支持此现存 PDF 的一方机构与摘要身份；首页不证明它是历史已删 PDF 的同一字节。
- **图表/封面定位**：物理页 1 的地球图与物理页 2 的说明相邻；物理页 2 写封面图为 2012 年全球癌症估计发病率（每 10 万人），来源 `GLOBOCAN 2012`，制图归 IARC/WHO。旧转写的“第 2 页”也出现这个说明，但 OCR 对配色与文字有噪声；仅可判局部主题相符，不能以图表名称/年份恢复旧图或给 2026 年现时发病率背书。
- **代表主张 1**：新 PDF 物理页 52（纸面页 50）可视标题 `Be physically active`，正文建议把活动融入日常、走更多路、少久坐；旧转写“第 57 页”第 2528–2529 行有近似句，正式 MD 第 2564–2565 行保留旧 OCR。物理页 115 又汇列相同建议。这证明现存新 PDF 支持该**历史报告建议的局部表述**，不证明旧 PDF 页码/全篇同版，也不构成个人诊疗建议或 2026 年自动适用结论。
- **代表主张 2**：新 PDF 物理页 60（纸面页 58）可视 `Limit consumption of red and processed meat`，给出红肉每周约三份、熟重约 350–500 克及加工肉尽量少的限定；旧转写“第 65 页”第 2878–2884 行、正式 MD 第 2914–2920 行有对应数字。这里同时保留“若食用红肉”“熟重”“约”的条件；旧 OCR 页和新物理页相差五页，不能据文字近似断言整份报告等同或把数字用作个体医学处方。

可读/扫描状态：上述页在渲染图上清晰可读，物理页 1 与 2 的图文、物理页 4 的版权/引用、建议页的标题/脚注均可辨。`pdfinfo` 标记文件加密，权限为 `print:yes, copy:no`；本机无 `pdftotext`，本轮遵守该复制限制，没有尝试绕过权限做全文文字提取或 OCR。故**新 PDF 的完整文本层/扫描页比例为未验证**；旧转写的 `123/127` OCR 计数只属于旧版，不能套给新 PDF。页 57 有一个渲染器 `Invalid Font Weight` 警告，但该页图像仍可见；本轮只检查列出的代表页，未验 116 页完整可读性。

## 日期、权利、隐私与处置

[WCRF 官方 2018 摘要页](https://www.wcrf.org/research-policy/library/diet-and-cancer-report-2018-summary/)仍列此摘要及英文 PDF；[WCRF 官方 2018-05-24 发布说明](https://www.wcrf.org/about-us/news-and-blogs/a-blueprint-to-beat-cancer/)支持 2018-05-24 作为**报告推出日期**。官网当前有下载入口只证明可访问，不能证明本地 116 页 PDF 与历史 127 页原件同版、2018 结论在 2026 年逐项未变化或可商业再发布。

新 PDF 物理页 4 写 `© 2018 World Cancer Research Fund International / All rights reserved`，同时仅许可在署名条件下作 teaching/personal use；这不是对商业再版、外部全文分发、训练输入或图像再用的一揽子许可。旧转写已有 `email_pattern_detected` 预警；本轮未外发本地 PDF、转写、邮箱候选或正文。癌症预防、BMI、肉类摄入及患癌后行为都属于高责任健康内容，必须按目标人群、地区、最新官方建议与医生/公共卫生语境复核，不能以 2018 PDF 对个人作诊疗结论。当前整文隐私放行、许可、现时适用和 PAISHU 对具体 v1.0 的接受均无回执。

七类处置 `add/supplement/replace/coexist/conflict/no_retain/unknown` 中，本 ID **当前主候选为 `unknown`**：尚不能确定新 116 页 PDF 与旧 127 页转写之间的完整命题关系。将旧 OCR 作为“历史转写证据”、新 PDF 作为“独立现存来源”分开保留有界 `coexist` 价值；若逐页确定相同命题和不同页位，可提出 `supplement` 来源定位和 OCR 修正候选。没有同版证据或明示替代关系，不能 `replace` 旧版；有独立研究价值，不能整篇 `no_retain`。若发现同范围同时间不兼容的建议，再按具体原文进入 `conflict`，不预判。

**正式修订：hold**，目前只能拟“旧转写与新 PDF 独立来源”对照计划；**正式激活/向量/外发：hold**。下一证据：找回旧原件或合法的精确同版副本并核历史 SHA，或明确承认旧版不可恢复、以新来源批次重做 116 页带页位的知识版本；同步核主张/图表差异、许可与隐私、当期健康适用性和 PAISHU 版本接受。修订需另立精确 MD/SOURCE/四索引前态与影响清单；本报告不提供写入许可，也不修改任何这些资产。

<!-- PAISHU_META created_at=2026-09-28 updated_at=2026-09-28 last_verified_at=2026-09-28 authority_scope=project-governance-evidence source_hash=sha256:5b52023af979ea7b0503f6ae35f713e8983036fcbb13e46dc7274223e765a085 freshness_status=review supersedes=none superseded_by=none -->

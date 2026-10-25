# HEALTH8 PDF 版本审查：ZGRXG9DX 两条知识 ID

- 审查日：2026-09-28（Asia/Shanghai）；CIO 信息治理 `REVIEW`；知识负责人 PAISHU；`mutation_authority=false`。
- 冻结选择：`HEALTH8_PDF_VERSION_SELECTION__20260928.json` 实算 SHA-256 `5b52023af979ea7b0503f6ae35f713e8983036fcbb13e46dc7274223e765a085`；r09 实算 `a6aa285aa761b18d9d997f1628f660319a0a8d5841fe006c534ba03dec7e71b1`；旧 Matrix 实算 `2c071004cb98cc0955f7caed00171d224c0ed80984a1e68dd572df45e5326a3c`。目标报告落盘前不存在。
- 精确范围：仅 `KB-71-HEALTH-REPORT-55300EC7432F` 与 `KB-71-HEALTH-REPORT-74E0B9706D57`。检索顺序为本资产和全局 KNOWLEDGE／SOURCE／VERSION／TAG 四索引对应行、r09／旧 Matrix、两份正式 MD、两份登记历史转写、现存登记 PDF。未读取其余 HEALTH8 PDF 正文，未联网或外送全文。

## 文件、页数与两个旧路径

现存登记 SOURCE 是 `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260922-006/ZGRXG9DX.pdf`，source ID `SRC-20260922-006`。本轮真实 SHA-256 为 `6df59d726a2e31320663ce3f778d7d362deff08fc634411845ebf68c097e89a5`，与 selection、本地 `SOURCE_INDEX.md` 第 8 行和全局 `SOURCE_INDEX.md` 第 800 行一致。`pdfinfo` 报 **23 页**、无加密、Tagged、首页尺寸 648×486 pt，PDF 标题 `A booster shot for health and wellness`，作者元数据 Heather Fraser，创建时间 2015-12-26、修改时间 2016-02-26。日期是文件元数据，不等于可证明的出版日或历史旧文件版本。

用 bundled `pdfplumber` 对 23 页逐页抽取：每页均有可读文本层，首页另含封面图片（首页可抽文字 34 字），没有发现必须先 OCR 才能辨读的整页扫描。对首页、第 9、21、23 个 PDF 物理页分别用 `pdftoppm` 渲染并目视检查；渲染中 Fontconfig 报缓存／默认配置警告，但四张 PNG 均生成并可辨读。首页视觉标题为《医疗保健的“强心针”——医疗保健行业的认知未来》，署名 IBM 商业价值研究院；第 9 页（印刷页码 7）展示 81%、84%、95% 图表；第 21 页（印刷页码 19）显示 2015 年初的研究方法和地区／行业样本图；第 23 页（印刷页码 21）有 IBM 2015 版权、`2015 年 9 月` 出品文字及通用指南／免责与商标说明。抽取文本和视觉定位共同支持“这份现存 PDF 是 IBM 商业价值研究院的 2015 年 9 月出版物”这一**现存文件身份**，不证明它与任一旧 Downloads 文件同版。

| 完整 knowledge_id | 历史 Downloads 路径逐项 `test` | 历史记录 SHA-256，仅旧记录 | 现行正式 MD 真 SHA-256 | 本 ID 历史转写 SOURCE 真 SHA-256 |
| --- | --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-55300EC7432F` | `/Users/hinchamtsang/Downloads/行业文件/保健/医疗保健的“强心针”医疗保健行业的认知未来(1).pdf`：不存在 | `55300ec7432f49a35c3e10b2dd0e9005dcf3fd67818121eab70023c9a06b6774`，本轮无法复算 | `5e377aec53c3be898e476efe443f2c7fb92c0caf11fed4cdb2e6117be597d1dd` | `SRC-20260917-001-0236`：`b8a0e45443817f84105cdac58d93fe50a7795f5215e1f74b5529ea0214bf6ffc` |
| `KB-71-HEALTH-REPORT-74E0B9706D57` | `/Users/hinchamtsang/Downloads/行业文件/保健/医疗保健的“强心针”医疗保健行业的认知未来.pdf`：不存在 | `74e0b9706d5770d98dbab5f5dc3c3d8bacda822add182fe475f14a82511197b3`，本轮无法复算 | `302a4979759737679badc921b9c58a0fa525aaa5e39402f5908c740d6eaaf0f4` | `SRC-20260917-001-0237`：`6e058a86b40295acee810a9f2d1717fb1cbd0fde15fa1fd9aec03cdb3c80ede5` |

两个正式 MD 的 frontmatter 1–25 行和本地 KNOWLEDGE_INDEX 第 240–241 行、全局 KNOWLEDGE_INDEX 第 301／363 行、两级 VERSION_INDEX 对应行一致：各自 `version=1.0`、`status=review`、`freshness_status=pending_review`、`access_tier=internal`、`source_date=null`、`last_verified_at=null`，登记转写与现存 PDF 是两个独立 source ID。两级 TAG_INDEX 的 `internal`／`待复核` 行包含本两 ID。r09 是 `review_health_pdf_mismatch`，旧 Matrix `ready_for_formal_activation=false`、`ready_for_vector_publication=false`。索引登记和当前 PDF 哈希一致，不建立与已消失旧 PDF 的同版关系。

## 转写与现存 PDF 的定位对照

两份历史转写各标“25 页／25 页图片 OCR”，正式 MD 的内嵌转换说明也保留这一说法（两卡均第 113–119 行）；**现存 PDF 是 23 个物理页**。两份历史转写的第 1–25 页正文逐页字节相同，其中第 22 与第 23 页转写片段内部完全重复；它们各自的原件历史 SHA 不同。由此只可证明这两份**现存转写文本**高度重合和页标存在重复，不能反推两份已删除 PDF 的字节或版本相同，也不能把 23 页新 PDF“修正”为旧文件的真实页数。

对照例：现存 PDF 第 9 页（印刷页码 7）正文及图示同时显示“熟悉认知计算的医疗保健行业高管”中的 81% 认为未来业务重要、84% 认为行业有颠覆作用、95% 计划投资；两份正式 MD 第 297–319 行／历史转写第 261–283 行有相邻 OCR 文本，但排列破碎、图文混排且未准确表达调查子群和分母。现存 PDF 第 21 页（印刷页码 19）写明研究在 2015 年初进行，收集**全球 800 多位、跨医疗保健及其他行业**高管洞察；两份正式 MD 第 601–632 行和历史转写第 565–596 行混入 OCR 错字，且第 22／23 页重复。不能把 800 多位说成医疗保健单行业样本，也不能把 2015 年意向比例说成 2026 年行业现实或临床效果。

### `KB-71-HEALTH-REPORT-55300EC7432F`

- 来源／版本：历史标题末尾 `(1)`、旧源 SHA `5530…6774` 与另一 ID 不同。旧路径现已缺失；登记转写 `SRC-20260917-001-0236` 与正式 MD 真 SHA 已按上表重算。现存 IBM PDF 封面标题与旧转写同主题，PDF 真 SHA 为 `6df5…89a5`、23 页；没有旧原件可做逐页、版次或字节级比对。MD 第 31–33 行的“已恢复 23 页出版版本”只能解释新来源链，不能把历史 `(1)` 版归并入新 PDF。
- 主张与适用：第 9 页三项图表数值及第 21 页跨行业研究方法有视觉＋文字定位；旧 MD 第 316–319、610 行 OCR 部分对应。出版时间以现存 PDF 末页 `2015 年 9 月` 为**月份级**，PDF 元数据的 2015-12／2016-02 只说明该文件技术时间；旧原件日期／版次未知。适用为历史医疗保健行业认知计算研究，不支持现时医疗疗效、监管、投资或市场预测。
- 权利／隐私：末页 `© IBM Corporation 2015`、商标及通用指南声明可见；本地审查与对外再传播／课程商业复用是不同权利。作者页有具名作者和联系信息，旧 OCR 把联系信息带入转写；未完成整份隐私最小化或许可审查，不应向外输出原文。七类候选：`unknown`，因旧 `(1)` 版与新 PDF 的权威、版次关系未证；可另行 `supplement` 新 PDF 身份、页码和带分母的图表定位，但仅针对**新来源事实**。`replace/coexist/no_retain` 均需先证明旧版关系、独特信息与授权；本轮不选。维持 `hold / review / internal`，不进入正式修订或激活。下一证据为旧文件可得原件或可信同版校验、图表完整方法注、IBM 使用许可、负责人的 2026 适用性回执。

### `KB-71-HEALTH-REPORT-74E0B9706D57`

- 来源／版本：无 `(1)` 的旧 Downloads 路径亦不存在；旧记录 SHA `74e0…97b3` **没有本轮复算**，登记转写 `SRC-20260917-001-0237` 与正式 MD 真 SHA 已按上表重算。其 25 个历史页文本与上一 ID 的转写正文逐页相同，但不同旧 SHA 与文件名不容许据此认定两份原件相同；共享现存 `ZGRXG9DX.pdf` 只说明同一个新 PDF 被登记为两卡的补充证据。
- 主张与适用：正式 MD 第 297–319 行重复呈现 81／84／95 图表 OCR，第 601–632 行呈现“全球 800 多位高管”方法文本；现存 PDF 第 9、21 页可核主题和数字，但旧 OCR 的“第 9／22／23 页”不能直接当 23 页 PDF 的物理页码。首页及末页支持现存文件身份和月份级 `2015-09`，历史无 `(1)` PDF 的真实版本仍未知。该研究是历史技术机会陈述，任何当前临床或行业成效主张需独立新证据。
- 权利／隐私：同一 IBM 版权与作者联系信息边界；登记 `internal` 只支持本地待审使用，不证明商业转载、活动向量或外部分发权。七类候选：`unknown`，因旧原件同版关系和现时适用性未证；可针对现存 PDF 做 `supplement` 的候选页证据，但不把新 PDF `replace` 已删除旧文件。两份转写的重复可能将来成为 `no_retain` 评估输入，须先做独特信息和旧版权版次审查；不能由文本相同自动删卡。维持 `hold / review / internal`，不进入正式修订或激活。下一证据为旧无 `(1)` 文件的同版校验或来源链回执、图表抽样定义、使用许可和负责人复核。

## 有界结论及下一动作

2/2 ID 已完成旧路径逐项存在性测试、现存 PDF／两份转写／两份正式 MD 的真实 SHA、`pdfinfo` 页数、23 页文本层检查、首页与相关图表／方法／版权页视觉检查，以及两级四索引、r09、旧 Matrix 对照。**0/2 可激活；0/2 可向量发布。**本轮只建立现存 PDF 的身份和局部主张定位，未给历史旧 PDF 复算 SHA 或同版结论。PDF 数值属于 2015 年调查和当时对认知计算的看法，不应被用于 2026 年医疗建议或行业现实叙述。

下一安全动作由来源责任人确认两份历史旧 PDF 是否有可验副本、历史删除／下载链与 IBM 文件的版次关系；若无法恢复，明确旧原件不可核，并为现存 PDF 的出版身份、图表页和版权边界建立单独候选来源记录。任何正式 MD、四索引或状态更新需另立精确前态、独特信息保留和负责人回执。本轮未改 KB／SOURCE／四索引／台账／向量／Provider；正式验证器、检索负例和对外版权核验均 `not_run`。

<!-- PAISHU_META created_at=2026-09-28T13:26:52+08:00 updated_at=2026-09-28T13:26:52+08:00 last_verified_at=2026-09-28T13:26:52+08:00 authority_scope=project source_hash=sha256:5b52023af979ea7b0503f6ae35f713e8983036fcbb13e46dc7274223e765a085 freshness_status=blocked-review supersedes=none superseded_by=none -->

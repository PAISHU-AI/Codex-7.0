# REVIEW658：7 项原生／混合来源只读复核

2026-09-29 · `paishu-cio-agent` · `REVIEW` · `mutation_authority=false`

本报告只覆盖 `REVIEW658_DIRECT_PREFIX_SEMANTIC_TRIAGE__20260928.json`
中 `unreviewed_records.reason=non_markdown_source_requires_native_review`
的 **7 个完整 knowledge_id**。逐 ID 的正式 MD 路径、真实 SHA-256、
全部登记 SOURCE 路径和真实 SHA-256、来源 ID、可定位短命题及未核项，
见同名 [JSON](REVIEW658_NATIVE7_TRIAGE__20260929.json)。

## 冻结前态与验法

| 证据 | 实测 SHA-256 |
|---|---|
| 初筛 2026-09-28 | `97a03a89240318e76f524418e225d054986845d335ea2e38f8c40cec9f188f0d` |
| 全库 r19 | `cda99791b3b9430723448831980b1ed76873db2d84d8004c0445c1f01e579c6b` |
| 658 队列 r04 | `ed4c8c33c3ba9fd35917c942463439bce457d5bd7b96bd3a955a5208c9db8168` |
| 格式审计 r03 | `591529698b57d7fcc7beeaea76a8c9ee3d40f5d0e8e37aff590572ed0a71c2eb` |

7/7 当前正式 MD、10/10 不重复登记 SOURCE 的当前字节与队列指纹相符；
7 项共 15 个 SOURCE 引用。两份 DOCX 经 ZIP 完整性检查和本机文本抽取；
`claim-ledger.jsonl` 逐行解析为 5 条；两份登记 PDF 经 `pdfinfo` 计页并在
本机渲染第 1 物理页。中国太保 PDF 的解析器有 xref 重建警告，故没有
据此推断逐页正文完整性。未向外部服务提交 `internal` 内容。

## 逐 ID 有界结论

1. `KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-AI-SHORT-DRAMA-COMIC-PREMIUM-VIDEO-PROMPT-TEMPLA-3D71EB879A73`：
   来源为 DOCX，正式 MD 为 v1.1。DOCX 开头标题、引言和其自述的
   2026-07-27 更新日可定位为一条**历史模板自述**：该文件面向短剧、
   漫剧和精品剧视频提示词。DOCX 有 376 个 Word 段落元素；版式可变，
   无可证实的固定物理页。模型能力、平台规则、素材权利与现时适用性未核。
2. `KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-ECOMMERCE-AI-VIDEO-PROMPT-TEMPLATE-D28F81EDEC4A`：
   来源为另一份 DOCX，正式 MD 为 v1.1。开头标题、引言和文件自述日期
   支持有限历史命题：这是一份电商 AI 视频提示词模板，附品类示例。
   DOCX 有 373 个 Word 段落元素，无法给出固定物理页。不得把其中
   产品/API/模型能力陈述当作当前验证结果。
3. `KB-71-DAHHEALTH-BUSINESS-FORMAT-AI-CAPABILITY-MAP-20260809-DOC-2B50021173FE`：
   当前唯一登记 SOURCE 是 5 行 JSONL claim ledger；正式 MD 为 v1.1。
   可安全定位的仅是元命题：第 5 行 `DHB-INV-002` 标为
   `needs-business-validation`。账本引用的 HTML 与相邻材料在该资产的
   SOURCE 登记中没有可复算原件指纹，因此不接受投资、收入、业务优先级
   等实质命题。JSONL 不存在物理页，使用行号和 claim ID 定位。
4. `KB-71-HEALTH-REPORT-4798E4272FF3`：正式 MD v1.0，旧登记 SOURCE
   是已删除 PDF 的 Markdown 转写；另登记中国太保/社科院 PDF，实测 75 页。
   物理第 1 页封面可支持白皮书标题与联合发布机构的**书目短命题**。
   旧转写自记 76 页，r04 标记第三方插页风险；同版、页位对应与插页处理未核。
5. `KB-71-HEALTH-REPORT-74E0B9706D57`：正式 MD v1.0，旧 SOURCE 是
   PDF 的 OCR 转写；另登记 IBM PDF，实测 23 页。物理第 1 页封面支持
   标题及 IBM 商业价值研究院署名的书目短命题。旧转写自记 25 页，
   原 PDF 已删除；同版关系、OCR、具体出版日与正文命题未核。
6. `KB-71-HEALTH-REPORT-D2FCDB5630B4`：正式 MD v1.0，旧 SOURCE 为
   已删除 PDF 的 Markdown 转写；关联同一份 75 页中国太保/社科院 PDF。
   仅第 1 物理页书目信息可定位。旧转写自记 76 页，r04 标记第三方插页
   风险；不能据现存转写 SHA 或相近封面认定旧 PDF 同版。
7. `KB-71-HEALTH-REPORT-E6FF4F7B77EF`：正式 MD v1.0，旧 SOURCE 为
   已删除 PDF 的 Markdown 转写；关联同一份 75 页中国太保/社科院 PDF。
   仅第 1 物理页书目信息可定位。旧转写也自记 75 页，但页数相同仍
   不证明原 PDF 字节、图表或完整正文同版。

## 留待核验的共同门槛

以上 7 项均保持 `review/internal`；**0 项正式激活，0 项现时业务或模型
能力命题获接受**。外部复用/再发布权利、完整隐私检查、旧 PDF 与后获 PDF
的同版关系、逐页/OCR/图表真实性、整个正式 MD 的当前适用性，以及 PAISHU
对具体版本的接受均未成立。登记 PDF 封面支持的只是有限书目识别；
转写 Markdown 的 SHA-256 不等于已删除历史 PDF 的同版证明。

本轮未修改正式 KB、SOURCE、四索引、控制页、向量/数据库/Provider、
Portable、Live 或 Current。下一安全动作是按 ID 取得原始版次与权利证据，
再由负责人决定是否进入有界修订；本报告不授予写入或投影权限。

# HEALTH8 现存 PDF 与历史旧件版次：8 ID 集成审查

- 业务日：2026-09-28（Asia/Shanghai）；CIO / Data Governance Owner，知识负责人 PAISHU；`mutation_authority=false`。本报告集成四份互斥家族审查，不代替单项页图、权利或医学/统计适用性复核。
- 精确输入：`HEALTH8_PDF_VERSION_SELECTION__20260928.json` 实算 SHA-256 `5b52023af979ea7b0503f6ae35f713e8983036fcbb13e46dc7274223e765a085`；现行 `FULL_CORPUS_DISPOSITION_LEDGER__r09__20260928.json` 实算 `a6aa285aa761b18d9d997f1628f660319a0a8d5841fe006c534ba03dec7e71b1`；旧 658 矩阵用于历史阻碍线索，不能覆盖 r09 路径/状态。
- 选择集为 8 个互异 `review/internal` 完整 ID；四份报告分别覆盖 3+2+2+1，集合互斥并与选择集 8/8 相同。8 份当前正式 MD 与 13 个唯一登记 SOURCE（5 PDF、8 历史转写）共 **21 个唯一路径**本轮重算 SHA-256，21/21 与选择文件一致。8 条历史 Downloads PDF 精确路径逐一检查均不存在；旧 SHA 仅为历史记录，本轮一条也没有“重算成功”。

## 家族报告与现存 PDF 真值

报告路径均相对本目录，文件 SHA 是四份报告落盘后本轮重算值。PDF 页数及可读性只属于**现存登记文件**，不能反填已缺失旧件。

| 家族报告、完整 ID | 现存登记 PDF / 真 SHA-256 | `pdfinfo` 与读页状态 | 报告 SHA-256 |
| --- | --- | --- | --- |
| `HEALTH8_PDF_VERSION_JMYLGHH__20260928.md`；`KB-71-HEALTH-REPORT-4798E4272FF3`、`KB-71-HEALTH-REPORT-D2FCDB5630B4`、`KB-71-HEALTH-REPORT-E6FF4F7B77EF` | `SRC-20260922-005/jmylghh.pdf`；`1e1a8f652d89391aa2dc42dc13f0ffabd7d6092bdbb5780a757d98194334b331` | 75 页，目录/交叉引用错误；PDFium/pdfplumber 只可靠载入前 38 页，Poppler 可渲染抽样 1/15/30/39/75 页但多语法/字体告警；后段全文完整性未知 | `6eb4697a08d4a2a8cb3f1198e91cce62ca2ee0ec4b449f52e2e0c9ec55fcc2da` |
| `HEALTH8_PDF_VERSION_ZGRXG9DX__20260928.md`；`KB-71-HEALTH-REPORT-55300EC7432F`、`KB-71-HEALTH-REPORT-74E0B9706D57` | `SRC-20260922-006/ZGRXG9DX.pdf`；`6df59d726a2e31320663ce3f778d7d362deff08fc634411845ebf68c097e89a5` | 23 页、逐页可提取文字；封面、统计图第 9 页、方法第 21 页、版权第 23 页已渲染目检 | `2c21540bdd51d564363aa3df8b5027f027c5ea6587d4dfbbfe18e4946a294a95` |
| `HEALTH8_PDF_VERSION_FOOD_SECURITY__20260928.md`；`KB-71-HEALTH-REPORT-52E9AECF754E`、`KB-71-HEALTH-REPORT-DF9B7602C349` | `SRC-20260922-002/a-i7967e.pdf`：`635f779352e2ea31a8e1e4d92feff9c5b22ff4050caf3a992b0752b4a7c0c5bd`；`SRC-20260922-003/a-i8194e.pdf`：`76a4e51111006de22fc909e141cf156846189bfc45a1bc50f2faaecfb20e9836` | FAO 非洲 108 页、欧洲及中亚 80 页；封面、版权、主张/图表页目检；各自末尾有无文字层页，需区分空白页与封底视觉字 | `5eabd61ef13c19be5df61bf425136ed90501a76e3a1efc94aaa2bc09fed1f6b2` |
| `HEALTH8_PDF_VERSION_CANCER_SUMMARY__20260928.md`；`KB-71-HEALTH-REPORT-7CA415CC1CD4` | `SRC-20260922-004/Summary-of-Third-Expert-Report-2018.pdf`；`7d063e71452ff99961cd7e8a169862e440b5c02ff88e93c5aab2135c158726aa` | WCRF/AICR 摘要 116 页；加密权限 `print:yes/copy:no`，本机渲染目检封面、引用/版权、图及建议页；未绕过复制限制提取全文，新 PDF 扫描/文字层比例未验证 | `dbd0bee38405258f4a9d155e3a4a90625ac64e0e5759e5ce0c2cab4ac5868874` |

五份现存 PDF 均可由本机打开、`pdfinfo` 返回页数，文件模式均为 `-rw-r--r--`；“可打开”不能掩盖 `jmylghh.pdf` 的后段解析错误或癌症摘要的复制限制。四份报告中的首页、相关图/表或建议页均有实际物理页定位；题名、责任机构、版权/出版日期与主张只在各自已目检范围内成立。

## 逐家族版次与主张边界

1. **养老 3 ID**：三条历史旧 PDF 路径均缺失；两份旧转写各标 76 页且正文页段相同，第三份标 75 页；当前 `jmylghh.pdf` 为 75 页。现存第 15 页的 2015 年老人家庭收入材料、第 30 页太保寿险客户保单图与“子女为父母投保仅 4%”的口径、第 39 页 2030 年养老人口/床位预测，分别与各 ID 的旧转写有局部对应。第 39 页所在后段解析器不可靠，需格外保守。不能把客户保单比例推为全体居民比例，也不能把 2021 报告预测当成已发生事实；三旧文件的字节/版次关系未证，3/3 hold。
2. **IBM 医疗认知未来 2 ID**：两历史旧 PDF 路径均缺失且旧记录 SHA 不同；两份旧转写各标 25 页、页段正文相同并有重复页。当前 IBM PDF 为 23 页，封面与末页支持现存文件 2015 年 9 月身份；第 9 页 81/84/95 图只关乎调查子群的当年态度/投资意向，第 21 页“全球 800 多位高管”跨行业样本不能写成医疗行业单一样本。局部图文对应不证明两个旧原件彼此相同、也不证明当前 23 页与旧 25 页同版，2/2 hold。
3. **FAO 粮食安全 2 ID**：非洲旧转写 118 页对现存 108 页，欧洲及中亚旧转写 87 页对现存 80 页；两旧 PDF 均缺。非洲现存第 18 页 `FIGURE 2/TABLE 1` 的 2016 年撒哈拉以南非洲 22.7% / 224.3 million 与旧转写第 19 页局部对应；欧洲及中亚现存第 15 页 `FIGURE 1` 的 2014–2016 年严重粮食不安全区域值与旧转写第 16 页局部对应，但旧 OCR 存在 `N1`/`MN` 和小数点错误。数字严格限报告所定义的人群、地区和历史年份，不表示 2026 年现况；2/2 hold。
4. **WCRF/AICR 癌症摘要 1 ID**：旧转写记 127 页、123 页图片 OCR，旧 PDF 缺失；现存摘要 116 页。封面和版权页支持现存一方摘要身份；物理第 52 页“日常多活动、少久坐”与旧转写第 57 页、物理第 60 页“红肉每周约三份/熟重约 350–500 克、加工肉尽量少”与旧转写第 65 页局部对应。封面发病率图仍引用 GLOBOCAN 2012。页位差与旧版/新版之关系未证，2018 建议不能自动变成 2026 年个体医学处方；1/1 hold。

上述“代表主张有定位”是有界语义审查，未逐页核尽图注、附表、例外或 8 份正文全部命题。四报告均把旧原件缺失和现存 PDF 可读分开；没有用相似文字、相同题名、PDF 页数或现存新 SHA 推导旧 SHA。

## 七类处置、权利及适用

| 处置类 | 本轮判断 |
| --- | --- |
| `add` | 8 ID 已有正式 MD；本批未发现可独立新增、且经过完整范围检索的知识项。 |
| `supplement` | FAO 两项可对新 PDF 图表页和指标口径提出逐命题补充候选；IBM 与 WCRF 项也可提出新来源页位/限定条件候选，养老须先解决 PDF 损坏与图表完整性。候选不等于已经获准修订。 |
| `replace` | 8 条旧 PDF 字节均缺，未建立新旧同版/明示替代；0 项可直接替代旧转写或现行 MD。 |
| `coexist` | 旧转写与现存新 PDF 可以作为身份分明的两个证据层并存；这只保留历史和新来源，不宣称两个文本同义、同版或都现时有效。 |
| `conflict` | 尚未发现足以裁断两版同范围原文互斥的内容冲突；但见下节 **索引日期字段冲突**，属于独立治理 Finding，不能用自动状态变更掩盖。 |
| `no_retain` | 重复的养老/IBM 旧转写或 OCR 错字可进入未来逐片段保留价值审查，现无旧原件和独特信息检查可支持整篇不保留，更不构成删除许可。 |
| `unknown` | 8/8 的新旧 PDF 完整版本关系仍未知，均为整篇主候选；不能以局部页面核对解除权利、隐私和现时适用的 hold。 |

权利边界分开：养老白皮书的图表、地图、标识和客户样本再用未证；IBM 末页 ©2015、具名作者和联系方式需最小化；FAO 报告的署名非商业使用条件不能直接扩展到商业翻译/图表重制；WCRF/AICR 摘要版权页保留全部权利，仅说明署名教学/个人用途。所见权利说明来自各 PDF 的具体页，不自动推为 PAISHU 已取得商业再发布、外部分享、Provider 上传或向量发布许可。历史健康/粮食/养老统计的年份、地区、调查对象、分母和预测条件均需随具体使用重新核；癌症相关表述还需当期公共卫生和临床适用性审查。

## 独立 Finding：索引日期字段漂移

本资产的 `KNOWLEDGE_INDEX.md` 与正式 MD 在选定 8 行存在 **14 个已定位字段差异**：`last_verified_at` 6 行有日期而 MD 为 `null`，其中日期恰与对应 MD `source_date` 相同；`review_due_at` 8 行为 `2026-09-22` 而 MD 为 `2026-09-17`。全局 `KNOWLEDGE_INDEX.md` 对应 8 行的这两个字段按正式 MD 为 `null` / `2026-09-17`，不能把本地 K 索引“已验证”日期当作负责人实际核验。

本地及全局 `VERSION_INDEX.md` 对应 8 行的 `updated_at` 均为 `2026-09-17`，而 8 份正式 MD 的 `updated_at` 均为 `2026-09-22`；两级各 8 个差异，共另 **16 个字段差异**。`generated_at=2026-09-17` 一致。这些是本轮按表头逐字段比对的观察，合计 **30 个已定位字段差异**；不因四索引路径可导航、PDF/MD 哈希正确或现有格式验证器无错而称日期语义一致。修复若获单独授权，应先确定具体事实的权威值和时间元数据规则，再绑定两级精确索引当前哈希/行及回归验证；本轮保持索引原样。

**字段证据源与待决点。**Markdown-first 契约以现行正式 MD 的 frontmatter 承载知识元数据，四索引是其导航/版本派生；本批 8 份正式 MD 的路径和真实 SHA 已由冻结选择逐项绑定。`last_verified_at=null` 与尚无来源加现时适用性负责人回执相符，本地 K 索引把 `source_date` 放入 `last_verified_at` 列的 6 个日期不能升级为已核验。8 份 MD 在 2026-09-22 登记新 PDF 后 `updated_at=2026-09-22`，两级 V 索引仍是 2026-09-17，构成待修候选。`review_due_at` 的 2026-09-17 与本地 K 索引 2026-09-22 谁是经批准的新复审日，当前没有独立排期回执；先保留冲突，不凭“较晚”自动选值。正式 MD 的规范地位也不免除检查其具体元数据真伪。

未来若另立**仅索引**精确修复，候选目标及当前前态如下；这些 SHA 只是本轮读到的 prestate，写前须重算并取得独立授权，不能从本报告直接 apply。行集合严格限这 8 个完整 ID，未检查或修改其他行。全局 K 索引这两字段与 MD 一致，当前不是目标；其他 27 个 `superseded_by` 线索可能是历史派生，均排除在本 Finding 和修复计划外。

| 候选精确目标 | 8 ID 对应行差异 | 当前文件 SHA-256 |
| --- | --- | --- |
| `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md` | `last_verified_at` 6 格、`review_due_at` 8 格；due 值须先裁决 | `ba2fd3250be1bca667d8abd437f201e18abba96bcd6e31049ca1d2701856648c` |
| `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/20_治理索引_GOVERNANCE/VERSION_INDEX.md` | `updated_at` 8 格 | `bc2d61f70cf3c7bff5aa47a7a2d375855c7ca610ca3551a077e15e04c51c8b79` |
| `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/VERSION_INDEX.md` | `updated_at` 8 格 | `fa39bcb90c2a43629a40c6e7fbb861ca68a3b78b21fd637e249ccaa7f11d17af` |

## 验收与下一安全动作

- 覆盖：8/8 选择 ID 在四报告中恰归一组；每个 ID 的历史旧路径、现行 MD 和转写 SHA、共享 PDF 真 SHA、来源/主张/图表的可见定位或明确无法核原因、版权和适用边界、七类处置候选均有记录。5/5 现存 PDF 真 SHA 与选择集一致；8/8 历史旧 PDF 路径缺失。
- 验证层级：已执行字节、文件存在性、`pdfinfo`、代表页渲染/目检以及有界旧转写对照。`jmylghh.pdf` 后段解析完整性、癌症 PDF 文本层比例、8 份旧 PDF 同版关系、整文事实/图表、权利、完整隐私、现时适用、负责人具体版本接受和检索负例均 `not_verified/not_run`。**可直接正式激活 0/8；可直接向量或外发 0/8。**
- 当前写入仅为四份家族报告与本集成报告。正式 SOURCE、KB、四索引、r09、旧 Matrix、控制页、状态、密级、数据库、向量、Provider、Portable、Live、Current及删除均未在本阶段执行。
- 下一批先取可完整解析的发布方养老 PDF、各旧 PDF 或可信版本链，补 FAO/WCRF/IBM/养老具体复用权利与当期适用回执，并处理上述 30 个索引字段差异。正式修订或索引修复均需另建精确目标、当前 prehash、独特信息保留及负责人审核；没有证据时保持 hold。

<!-- PAISHU_META created_at=2026-09-28 updated_at=2026-09-28 last_verified_at=2026-09-28 authority_scope=project-governance-evidence source_hash=sha256:5b52023af979ea7b0503f6ae35f713e8983036fcbb13e46dc7274223e765a085 freshness_status=review supersedes=none superseded_by=none -->

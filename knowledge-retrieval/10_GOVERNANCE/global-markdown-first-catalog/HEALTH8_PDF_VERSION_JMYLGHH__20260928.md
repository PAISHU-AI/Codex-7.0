# HEALTH8 / jmylghh.pdf 三 ID 版本与主张审查（2026-09-28）

## 审查边界和共同结论

- 本报告只覆盖 `KB-71-HEALTH-REPORT-4798E4272FF3`、`KB-71-HEALTH-REPORT-D2FCDB5630B4`、`KB-71-HEALTH-REPORT-E6FF4F7B77EF`。只读证据为冻结 selection、r09、旧 Matrix、三份正式 MD、三份注册的旧转写、现存 `jmylghh.pdf` 与本资产四索引。`mutation_authority=false`；不改知识状态、不宣布原版等同、不授予传播权。
- 冻结绑定：`HEALTH8_PDF_VERSION_SELECTION__20260928.json` 实算 SHA-256 `5b52023af979ea7b0503f6ae35f713e8983036fcbb13e46dc7274223e765a085`；`FULL_CORPUS_DISPOSITION_LEDGER__r09__20260928.json` 实算 SHA-256 `a6aa285aa761b18d9d997f1628f660319a0a8d5841fe006c534ba03dec7e71b1`。3/3 ID 在 r09 仍为 `review`、`pending_review`、`review_health_pdf_mismatch`、`internal`，历史处置为 `hold_pdf_version_unmatched`。
- 现存注册 PDF：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260922-005/jmylghh.pdf`，实算 SHA-256 `1e1a8f652d89391aa2dc42dc13f0ffabd7d6092bdbb5780a757d98194334b331`，与 selection、旧 Matrix、SOURCE_INDEX 一致。`pdfinfo` 报 75 页、未加密、Adobe Illustrator CC 23.0 生成，创建时间为 2021-11-01；同时报 `xref num 2560 not found`。首页实渲染可见“中国太保”和“中国社科院世界社保研究中心”标识及“居民养老规划与风险管理白皮书”，没有在首页实见 `2021-10-29`。该联合发布日期由 SOURCE_INDEX/正式 MD 记载，本轮没有据首页独立核定具体日。
- 解析和视觉：PDF 是可选文字、图形/图像混合载体，不能称为纯扫描件。`pdfinfo`、pypdf、PDFium 均报目录 75 页；PDFium 只成功加载第 1–38 页，第 39–75 页报 `Failed to load page`，pdfplumber 只列出 38 页；pypdf 在重建对象流后可抽取第 39、75 页，但出现缺失对象、解压和字形告警，后段文字质量不稳定。Poppler 实渲染了第 1、15、30、39、75 页：封面可读；第 15 页正文和第 30 页图表可见；第 39 页地图/文字可见；第 75 页为品牌尾页。Poppler 同时有交叉引用、字体和语法告警，故“能渲染抽样页”不能推出 75 页完整无损。临时图像仅在 `/private/tmp/paishu-jmylghh-review.4crmSl/`，未写入知识根。
- 三份历史旧 PDF 的**精确路径**逐一 `test -f` 均为缺失：`/Users/hinchamtsang/Downloads/行业文件/养老/居民养老规划与风险管理白皮书-中国太保与社科院.pdf(1).pdf`；`/Users/hinchamtsang/Downloads/行业文件/养老/居民养老规划与风险管理白皮书-中国太保&社科院-2021-75页.pdf`；`/Users/hinchamtsang/Downloads/行业文件/养老/居民养老规划与风险管理白皮书-中国太保与社科院.pdf (1).pdf`。历史转写内的三个旧 SHA 只作为旧记录，不是本轮从旧 PDF 字节重算。现存 `jmylghh.pdf` 是另一个登记来源 ID，不能填补旧 PDF 的字节同一性证明。
- 四索引包含 3/3 ID 和各自旧转写 SOURCE，以及共同 PDF SOURCE。SOURCE_INDEX 将旧转写标为 `legacy_knowledge_artifact/derived_transcription`，共同 PDF 标为 `publisher_original_recovered; ... version_relationship_pending_owner_review`。KNOWLEDGE_INDEX 三行的 `last_verified_at=2021-10-29`、`review_due_at=2026-09-22` 与正式 MD 三份的 `last_verified_at=null`、`review_due_at=2026-09-17` 不一致；VERSION_INDEX 三行 `updated_at=2026-09-17` 与正式 MD `updated_at=2026-09-22` 不一致。日期字段不得按猜测回填；这本身维持 hold。
- 七类处置术语：`add` 新增、`supplement` 补充、`replace` 替代、`coexist` 并存、`conflict` 冲突、`no_retain` 不保留、`unknown` 未知。当前每个 ID 的主候选是 `unknown`，待版次、命题、权利和日期证据补齐后再选。局部文字对应不构成 `replace`，相似旧转写也不构成 `no_retain` 或去重许可。

## KB-71-HEALTH-REPORT-4798E4272FF3

- 旧原件路径：`/Users/hinchamtsang/Downloads/行业文件/养老/居民养老规划与风险管理白皮书-中国太保与社科院.pdf(1).pdf`，本轮 `test -f` 为缺失；历史转写所记旧 SHA-256 `4798e4272ff31585a6bf55dfbf3635f0c5f5bb525ceaa99cc888d3438dab5781` 未复算。旧转写 `SRC-20260917-001-0359` 实算 SHA-256 `06c4ad4d9a6da7436192a5da1cf92cbecf3d7e09f3ba1384ca0f93a07a2da499`。正式 MD 实算 SHA-256 `1a4bf5a595b9355e21a1584dd46a9783c039dd18807632bc895a563e7c8ce23f`，与 selection/r09/旧 Matrix 一致。
- 代表命题：旧转写第 657–659 行与正式 MD 第 693–695 行载“第四次城乡老年人生活状况抽样调查”下老年人家庭总收入 `3.67 万元` 等数值；现存 PDF 第 15 个 PDF 页（印刷页 13）文字抽取含同一段，实渲染可见。旧转写把该段编在“第 16 页”段落，存在至少一页编号偏移。该抽样定位只支持这些历史材料之间的局部内容关系，不证明旧 PDF 与现存 PDF 为同一版。
- 范围与时效：PDF 同段明说调查于 2015 年举行、数据集于 2018 年底发布；数字反映当时被抽样老年人家庭，不能直接用作 2026 年现状、个人养老预算或理财建议。现存 PDF 的 2021 报告背景、MD `source_date=2021-10-29` 与 2026 年适用性是不同问题。
- 权利/隐私：封面联合署名可见，旧转写仅记录本地使用许可、商业再发布与外部分发未验证；公开复制图文、引用数值或营销转化需核对出版方授权和原始调查口径。抽样数据不等于已完成隐私公开放行；本轮未见可据以放行的个人级明细许可。
- 处置与 hold：主候选 `unknown`，维持 `hold_pdf_version_unmatched`。下一证据是找回该历史 SHA 所属旧 PDF 或可信发布方版本关系说明，逐页比对至少 76→75 的错位/增删，核验调查原表、许可及索引/正文日期冲突。正式修订落地、激活和向量发布均暂否。

## KB-71-HEALTH-REPORT-D2FCDB5630B4

- 旧原件路径：`/Users/hinchamtsang/Downloads/行业文件/养老/居民养老规划与风险管理白皮书-中国太保&社科院-2021-75页.pdf`，本轮 `test -f` 为缺失；历史转写所记旧 SHA-256 `d2fcdb5630b438391cd8041d875268e3a9d2be8693d58c06f864867f6e889e45` 未复算。旧转写 `SRC-20260917-001-0358` 实算 SHA-256 `2045166ec315e19dbd1d5cbd4e690a0b19c9e487fff7a165015d9166d0b50758`；正式 MD 实算 SHA-256 `ef439b85eb60e213c2aa878a7670cac3d47b2a25b789ca735dd9992b1ae42072`，与冻结记录一致。
- 代表命题与图表：旧转写第 1527–1528 行、正式 MD 第 1563–1564 行写“子女为父母投保养老保障的占比仅有 4%”，旧转写编在“第 31 页”；现存 PDF 第 30 个 PDF 页（印刷页 28）可抽出对应句。实渲染的第 30 页含图 2.11–2.13 和数据范围注记；图 2.12/2.13 的数据范围为太保寿险客户/截至 2020 年末有效保单，不是全体居民比例。旧页与现存 PDF 的局部对应存在页码错位，不能以转写标题“2021-75页”或这一个数值推断整份同版。
- 转写关系：`D2FC...` 与 `4798...` 两份旧转写在“完整转换文本”之后的 76 个页段字节相同，实算该正文部分 SHA-256 同为 `63aeb00c4f8c1fd56dae53c32bb6b0db2c4c2d4ea82940b65039f9c96e922c54`；其元数据、旧 PDF 路径及记录 SHA 不同。该一致性只证明现存**转写文本副本**相同，不能证明缺失的两份历史 PDF 同一、可删一份或可将其知识 ID 自动合并。
- 范围/权利：4% 为历史太保寿险保单内的关系描述，不能转换成 2026 年普通家庭购买建议。图表和文字有出版方权利，旧转写中商业再发布、外部分发许可均标未核；客户统计应保留聚合口径，任何公开使用需核保密/隐私及统计来源。
- 处置与 hold：主候选 `unknown`，维持 `hold_pdf_version_unmatched`。下一证据是历史 PDF 或发布方同版证明、图 2.12/2.13 的清晰原页与统计底表、权利范围、2026 现时适用性和索引/正文日期冲突裁决。正式修订落地、激活和向量发布均暂否。

## KB-71-HEALTH-REPORT-E6FF4F7B77EF

- 旧原件路径：`/Users/hinchamtsang/Downloads/行业文件/养老/居民养老规划与风险管理白皮书-中国太保与社科院.pdf (1).pdf`，本轮 `test -f` 为缺失；历史转写所记旧 SHA-256 `e6ff4f7b77efd6d617d333b82bcca0f93aa136f77a6f9f91f25dc09e85f18e46` 未复算。旧转写 `SRC-20260917-001-0360` 实算 SHA-256 `8651cbf2cb6782e5bb2398b63639a814da2c4ba4e254dffc33fe05d15caf3195`；正式 MD 实算 SHA-256 `55cc65cdeceb98940a6fabe0f15b391c14677fbb9e80b62fd7680859fa31020f`，与冻结记录一致。
- 代表命题和视觉页：旧转写第 2119 行、正式 MD 第 2155 行的“到 2030 年约有 4 亿老龄人口、约需机构养老床位 1200 万张”位于旧转写“第 39 页”。现存 PDF 第 39 个 PDF 页（印刷页 37）经 Poppler 实渲染可见该段及中国地图；pypdf 重建解析后抽得近似句，但 PDFium 无法加载该页，故对该页只建立**有告警的局部视觉/文字定位**。此为 2021 报告中的 2030 年预测，不是 2026 事实，也不是已经证成的 2030 结果。
- 版次关系：这份旧转写标 75 页；抽样页 1、15、30、39、75 与现存 PDF 的对应页号吻合，尾页 OCR 所记“1991–2021”标识与现存第 75 页视觉相近。相同页数、封面、段落和尾页只能形成较强的版本候选，不能在旧 PDF 缺失和现存 PDF 有解析错误时认定旧 SHA 对应的 PDF 与 `jmylghh.pdf` 相同。
- 权利/隐私：地图、数据预测、封面和尾页标识属于出版材料，未取得对外转载、商用或转售许可。仅抽样页可见不构成隐私放行；报告应继续限内部审查，预测数据不用于个体养老或投资决策。
- 处置与 hold：主候选 `unknown`，维持 `hold_pdf_version_unmatched`。下一证据是旧 PDF 原字节或出版方版本/勘误说明、可完整解析的现存 PDF、对 39–75 页逐页检查及预测来源和口径、权利文件与日期字段裁决。正式修订落地、激活和向量发布均暂否。

## 验证回执与未决项

- `3/3` selection ID 与 r09 记录交叉确认；`3/3` 历史精确 PDF 路径缺失；`3/3` 旧转写 SHA 与正式 MD SHA 实算匹配登记；`1/1` 现存 PDF SHA 实算匹配登记；`4/4` 本资产索引中可定位本组三 ID、对应来源、当前版本和标签（TAG_INDEX 为大行，计数只能证明链接出现，不能代替字段一致性）。
- PDF 页数与可读性只局部验收：目录 75 页；第 1、15、30、39、75 页渲染可见；PDFium 仅 1–38 页可载入，后 37 页不能由其可靠抽取。Poppler/pypdf 错误使全篇图表、OCR 与字形无损状态 `not_verified`。局部引用逐条标出数据年份、对象和页号；整份旧版关系、官方发布日期独立核验、现时适用性、再发布权、隐私公开放行和所有者接受均未完成。
- 下轮最小行动：优先取得不损坏的发布方 PDF 和版本/勘误凭证，在不改旧 SHA 记录的前提下核 75 页完整性；找回各历史旧 PDF 或其可信版次证明；逐命题比较和裁定 76/75 页错位；由权利/知识 Owner 决定七类处置、日期字段与公开边界。任何输入字节变化均重新绑定，不直接改 KB、SOURCE、四索引或 r09。

<!-- PAISHU_META updated_at=2026-09-28T13:28:25+08:00 last_verified_at=2026-09-28T13:28:25+08:00 authority_scope=project source_hash=sha256:5b52023af979ea7b0503f6ae35f713e8983036fcbb13e46dc7274223e765a085 freshness_status=intake-candidate supersedes=none superseded_by=none -->

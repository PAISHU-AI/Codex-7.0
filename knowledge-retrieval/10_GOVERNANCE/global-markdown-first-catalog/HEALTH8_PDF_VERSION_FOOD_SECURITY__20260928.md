# HEALTH8：两份 2017 年粮食安全报告的 PDF 版本实审

- 业务日：2026-09-28（Asia/Shanghai）。范围仅为 `KB-71-HEALTH-REPORT-52E9AECF754E` 与 `KB-71-HEALTH-REPORT-DF9B7602C349`；`mutation_authority=false`。
- 冻结输入：`HEALTH8_PDF_VERSION_SELECTION__20260928.json` 实算 SHA-256 `5b52023af979ea7b0503f6ae35f713e8983036fcbb13e46dc7274223e765a085`；现行 `FULL_CORPUS_DISPOSITION_LEDGER__r09__20260928.json` 实算 SHA-256 `a6aa285aa761b18d9d997f1628f660319a0a8d5841fe006c534ba03dec7e71b1`。两项在 r09 均为 `review/review_health_pdf_mismatch`。旧 `REVIEW658_UNIFIED_CLOSURE_MATRIX__20260927.json` 均标旧原件字节不可同一性确认、权利/现时适用/隐私/owner 接受待决；本审查只更新报告层证据，不改变状态。
- 方法：逐路径 `test -f` 旧 Downloads PDF；实算现存登记 PDF、旧转写 SOURCE、正式 MD 哈希；本机 `pdfinfo`、`pdfplumber` 逐页文本层检查；用 `pdftoppm` 本机临时渲染并目检每份封面、版权页、主张/图表页和无文字层的末页。无下载、外发或全文网页检索。下文“物理页”从 PDF 文件第 1 页计；旧转写的“第 N 页”是其原有页标签，二者不能直接等同。
- 四索引：本资产 `KNOWLEDGE_INDEX.md`、`SOURCE_INDEX.md`、`VERSION_INDEX.md`、`TAG_INDEX.md` 均含两项对应行；当前真 SHA-256 依次为 `ba2fd3250be1bca667d8abd437f201e18abba96bcd6e31049ca1d2701856648c`、`bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052`、`bc2d61f70cf3c7bff5aa47a7a2d375855c7ca610ca3551a077e15e04c51c8b79`、`4b481b395bc2f8f5a1275a08273b7ddfa9b199763cd74b64744e12999ccf0bcb`。**索引字段冲突**：两行 `KNOWLEDGE_INDEX.md` 的 `last_verified_at` 分别填 `2017-11-16`、`2017-12-04`，但正式 MD 同字段均为 `null`；这两个值恰与 MD 的 `source_date` 相同，不能把索引值当作负责人已核验日期。索引联通只证明导航和登记指纹，不证明历史 PDF 与新 PDF 同版或正式知识已核验。

## 1. `KB-71-HEALTH-REPORT-52E9AECF754E`（非洲）

**路径与字节。**正式 MD 是 `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/2017年非洲粮食安全和营养区域概览-英文版-副本-1-52e9aecf754e-5b1cf2178205__20260917.md`，本轮实算 SHA-256 `dc5077ea51ec54673082ceaa1697f5e0d3ddf4b8e19fb4b34201f52c57de0360`。旧转写 SOURCE `SRC-20260917-001-0020` 当前真 SHA-256 `96c801c9aa5155a4e8425d56f94f9de4e6c64995c6cb2ff108ddb83e44718c1d`；现存 PDF SOURCE `SRC-20260922-002/a-i7967e.pdf` 当前真 SHA-256 `635f779352e2ea31a8e1e4d92feff9c5b22ff4050caf3a992b0752b4a7c0c5bd`，两者均与 selection 及 `SOURCE_INDEX.md` 相符。

**旧件和现存件分离。**历史路径 `/Users/hinchamtsang/Downloads/行业文件/保健/2017年非洲粮食安全和营养区域概览（英文版） - 副本(1).pdf` 本轮逐路径 `test -f` 为缺失。历史记录只留下 `52e9aecf754ee133340a2cb543e684c12252dfd9fba381a4fa235edbfea5f98d` 的旧摘要及其转写；本轮无法重算旧 PDF，也未找到旧原件字节。旧转写自称 118 页、116 页图片 OCR；现存登记 PDF 的 `pdfinfo` 为 **108 页**。现存 PDF 摘要与历史记录不同且页数不同，不能称二者同版，也不能以旧转写的“副本(1)”文件名追认新 PDF 字节。

**身份、可读性、页面证据。**现存 PDF 物理第 1 页封面可见 FAO 标识、`2017 Africa Regional Overview of Food Security and Nutrition` 及副题 `The food security and nutrition–conflict nexus`；第 4 页版权/建议引文页写 FAO、Accra、2017、ISBN `978-92-5-109981-0`。`pdfinfo` 标题为 `Africa Regional Overview of Food Security and Nutrition 2017`，元数据创建于 2017-11-02；这只是文件元数据，不是独立发布日证明。正式 MD/索引记 `source_date=2017-11-16`，来自其既有官方发布活动页记录；本轮未外查该日期，PDF 内页仅足以确认 2017 年。全 108 页文本层检查：物理第 106、107 页无可提取文字且目检为空白；第 108 页封底有视觉文字但无文本层，若要完整转写需另作 OCR。核心封面、版权及图表页可直接提取文字，不能把整份 PDF 视为扫描件或宣称逐页内容已校订。

**代表主张与旧转写对照。**现存 PDF 物理第 11 页 `KEY MESSAGES` 述 2015 到 2016 年撒哈拉以南非洲营养不足率约从 20.8% 升至 22.7%，人数约从 200 million 升至 224 million；物理第 18 页印刷页码 `6` 的 `FIGURE 2` 与 `TABLE 1` 可视觉及文本定位，表中 2016 年撒哈拉以南非洲为 **22.7% / 224.3 million**，图表来源标 `FAO`。旧转写 SOURCE 的“第 19 页”出现相同 `FIGURE 2` 标题，但图轴/OCR 数字被噪声破坏；其“第 18 页”叙述约 224 million。标题与主张足以建立**同一报告主题的有界对应**，不能证明图表所有数据、页序或 PDF 版次完全一致。2016 年历史统计不可当作 2026 年非洲现况。

**权利与使用边界。**现存 PDF 第 4 页版权声明写 © FAO 2017；在适当署名且不暗示 FAO 背书的条件下，私人学习、研究、教学及非商业产品/服务可以使用其材料；翻译、改编、转售和其他商业用途需另行请求权利。封面照片也有单独署名。该页支持风险判断，不自动授予 PAISHU 商业重发、全文翻译、图表改绘或数据资产交易许可。文档为公开汇总统计，抽样页未见个人记录；版权页有公共联系地址形态，旧转写的 `email_pattern_detected` 不等于隐私放行，完整隐私筛查未做。

**七类处置候选与结论。**已有本 ID，故不是 `add`。可以为现存 FAO PDF 新建独立来源范围并对该报告**逐命题 `supplement`**，保留历史转写作为旧来源；两版不同页数/哈希宜先 `coexist` 标明身份。是否 `replace` 旧转写或全篇修订，需旧原件、可靠版本关系或逐页差异证据；现为 `unknown`。未见足以判同一统计同范围相反结论的 `conflict`，也无整篇 `no_retain` 依据。保持 `review/internal/hold`，不得激活、向量发布或对外使用旧 PDF 身份。下一证据：官方版本清单或旧原件、逐页图表/表脚注核对、2017 发布日来源回执、现时用途声明、具体复用权利及 owner 审核。

## 2. `KB-71-HEALTH-REPORT-DF9B7602C349`（欧洲及中亚）

**路径与字节。**正式 MD 是 `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/2017年欧洲及中亚粮食安全和营养状况-英文版-df9b7602c349-ffe723660793__20260917.md`，本轮实算 SHA-256 `b07601fca8c176f3845528f4e5e9399209f8cbd1eebc861923cd8256a94f093e`。旧转写 SOURCE `SRC-20260917-001-0019` 当前真 SHA-256 `b54840efdb2afa88ef7457db4f6a69919e7a82e9b1a6dae2e52a3e4ab4416306`；现存 PDF SOURCE `SRC-20260922-003/a-i8194e.pdf` 当前真 SHA-256 `76a4e51111006de22fc909e141cf156846189bfc45a1bc50f2faaecfb20e9836`，与 selection 及 `SOURCE_INDEX.md` 相符。

**旧件和现存件分离。**历史路径 `/Users/hinchamtsang/Downloads/行业文件/保健/2017年欧洲及中亚粮食安全和营养状况（英文版）.pdf` 本轮逐路径 `test -f` 为缺失。历史记录仅有 `df9b7602c349fadc5791d1cc20221d10dbe58442bbb6698bacc74ed17d365927` 摘要和 OCR 转写；本轮无法重算旧 PDF。旧转写自称 87 页、84 页图片 OCR；现存官方仓储 PDF 的 `pdfinfo` 为 **80 页**。当前来源虽同题和 ISBN，哈希/页数不等，不能追认旧原件同版。

**身份、可读性、页面证据。**现存 PDF 物理第 1 页封面可见 FAO 标识与 `2017 The State of Food Security and Nutrition in Europe and Central Asia`；第 3 页内封写 FAO、Budapest 2017；第 2 页版权页给 ISBN `978-92-5-130046-6` 与 © FAO 2017。`pdfinfo` 的 Author 为 FAO、标题与封面相符，元数据修改于 2018-12-14；修改时间不等于内容发表日。正式 MD/索引的 `source_date=2017-12-04` 是既有官方新闻发布日记录，本轮 PDF 内页只能直接确认 2017 年，未外查日精度。全 80 页文本层检查：物理第 77–79 页无可提取文字，目检为空白；其余页有文本层，部分照片/过渡页文字很少。封面、版权和图表页可直接抽字；旧 OCR 的错字与页差不能当作新版 PDF 缺页证明。

**代表主张与旧转写对照。**现存 PDF 物理第 6 页 `FOREWORD` 明定报告聚焦欧洲及中亚的 SDG 2.1 与 2.2、FIES 营养/粮食不安全指标；物理第 15 页印刷页码 `7` 的 `FIGURE 1` 标题为 2014–2016 年成年人严重粮食不安全发生率，图下注释区分 N1（成年人估计数）与 N2（所居家庭至少一名成年人粮食不安全的人口估计数）。图上 Southeastern Europe 为 **5.2%**、Caucasus 为 **5.4%**，仅适用于该图定义和年份。旧转写 SOURCE 的“第 16 页”保留同图标题、5.2/5.4、N1/N2 数列，但 OCR 把 `N1` 误成 `MN`，把 `1.7` 显示为 `17`；这证明旧文本有可复核的 OCR 风险，**不证明旧 PDF 与现存 PDF 同版**。不能把 2014–2016 年区域指标当作 2026 年现况，也不能跨地区比较时省略 FIES 人群/指标口径。

**权利与使用边界。**现存 PDF 第 2 页载 © FAO 2017，限制条件与非洲报告相近：适当署名、不暗示 FAO 背书的私人学习/研究/教学及非商业使用；翻译、改编、转售与其他商业使用应另行申请。该页另注明封面摄影版权和拍摄对象/地点；不能从报告公开可读推定商业再发布或图片复用权。抽样页为区域汇总统计，未见可识别个人记录；旧转写邮件形态命中和完整权限/隐私复核仍待处理。

**七类处置候选与结论。**已有本 ID，不选 `add`。可对有页位的新 PDF 证据作逐命题 `supplement`，旧 OCR 与新 PDF 以明确版本/载体界线 `coexist`。若拟用现存 PDF `replace` 全部旧转写，需旧原件或逐页可审的差异、附表和遗漏页审查；现阶段为 `unknown`。尚无同一范围双证据矛盾足以定 `conflict`，也无全篇 `no_retain` 依据。保持 `review/internal/hold`，不得激活、向量发布或把历史 OCR 错字直接转作事实。下一证据：旧原件或官方版次关系、完整表/图/脚注抽查、发布日回执、适用场景和权利确认、owner 对正文候选的接受。

## 本批验收边界

两项均完成本机来源身份、物理页面、代表图表及旧转写的有界比对；旧 PDF 两条精确路径均缺失，故历史摘要只作为历史记录，未复算。PDF 真 SHA、正式 MD 和旧转写真 SHA 与冻结选择一致；四索引与 r09 的路径/状态定位一致，但 `KNOWLEDGE_INDEX.md` 的两条 `last_verified_at` 与正式 MD 不一致，后续修订须按原源日期与核验日期分开处理。`5b52023...` 选择文件只冻结本批输入，报告不更新 KB、SOURCE、四索引、r09 或旧 Matrix。全文逐页语义审核、官方版本关系、商业复用授权、完整隐私筛查、2026 年适用性与检索负例均为 `not_run` 或待 owner 决定；**2/2 维持 review/internal/hold**。

<!-- PAISHU_META created_at=2026-09-28T13:29:00+08:00 updated_at=2026-09-28T13:29:00+08:00 last_verified_at=2026-09-28T13:29:00+08:00 authority_scope=project source_hash=sha256:5b52023af979ea7b0503f6ae35f713e8983036fcbb13e46dc7274223e765a085 freshness_status=blocked-review supersedes=none superseded_by=none -->

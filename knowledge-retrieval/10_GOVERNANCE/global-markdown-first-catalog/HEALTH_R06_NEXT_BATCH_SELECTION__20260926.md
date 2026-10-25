# HEALTH r06 下一有界批次：12 ID 冻结选择

- 冻结时点：2026-09-26T17:09:06+08:00；唯一 operational Primary：CIO。只承接既有全库治理 lineage，不创建第二队列；本简报 `mutation_authority=false`。
- 前态：r06 `ca77286ddad37ef80d89c2f851b3a40f00125ebb498e024e01643270f16ff4e3`；r08 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；总控 `386b281318106cc01258e0aef7ab8235a88e788d21c8707620d6056da575378b`。冻结后若任一前态或目标路径/SHA 漂移，暂停派发并通知 Root。
- 本批 12 个 review/internal 完整 ID，A/B/C 各 4 个互斥；只新写本简报、三份组报告、Primary 集成报告与后续 r07 双文件。正式 KB、登记 SOURCE、四索引、status/access、向量/数据库、Provider、Portable、Live、Current 均禁止写入。

## 排重与选择方法

- r06 `next_selection_baseline.exclude_bounded_audit_ids` 的既审 56 ID 全部排除。每项 `representative_claim_checked=null` 且 `rights_checked=null`，逐项检索 r06 登记专项报告；仅时间语义分型不算逐源事实审计。另排除已在健康一方逐项专项中命中的候选。旧 PDF 缺失不是入选理由。
- 风险优先：医疗器械/食品原料政策、上市业绩预告、人口养老金和保健食品平台统计的现时误读；难度为一方资料可达性和口径重建成本，不是完成承诺。

## 逐 ID 冻结

### 01 / A｜`KB-71-HEALTH-REPORT-9BC8F2D6D770`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/医疗保健行业-IVD行业专题-崛起中的朝阳行业-9bc8f2d6d770-0bcbc5ccb9f2__20260917.md`；实算 SHA-256 `77d4fcc452c76bc16b7968808d7f26dc89bc5120552d2f43d0e83a817394c33a`。
- 已登记 SOURCE：`SRC-20260917-001-0240`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/医疗保健行业-IVD行业专题-崛起中的朝阳行业-9bc8f2d6d770.md`；实算 SHA-256 `00facf07863f1a094127e774a13a4db76f27dc9c07724ea93bb0a2b2e4b2c469`；资产/全局索引 L250/L456；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L137：`和 构 15%药品加成逐步取消，诊断等医疗项目“此消彼长"。我们认为 IVD 行业`。入选理由：旧IVD报告将取消15%药品加成推到诊断项目受益，政策事实与投资推断须拆开。
- 先验与排重：r06 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 56 既审 ID。专项正文精确后缀命中：无；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：国务院/卫健委公立医院药品加成改革原文、IVD收费与后续政策。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 02 / A｜`KB-71-HEALTH-REPORT-D94C8BB92FA8`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/西南证券-动物保健行业专题报告-动物疫苗-表现最亮眼的农业子板块-23页-d94c8bb92fa8-76df53a0f0c3__20260917.md`；实算 SHA-256 `11a17aa27c90768bb82c4cafee6cf105dea679afa87936a0dc10f3f91b4d8add`。
- 已登记 SOURCE：`SRC-20260917-001-0447`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/西南证券-动物保健行业专题报告-动物疫苗-表现最亮眼的农业子板块-23页-d94c8bb92fa8.md`；实算 SHA-256 `d25f3fda44baba7ab4be511cde603ebc1378ad54b46a813e5403be6a0017bf12`；资产/全局索引 L457/L663；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L164：`截止至今, 相比于同期沪深 300 上涨 26.19%，农林斩渔板块整体上涨了 80.7%，好于市`。入选理由：旧动物保健股价涨幅80.7%对沪深300 26.19%属于历史证券比较，不能作当前收益保证。
- 先验与排重：r06 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 56 既审 ID。专项正文精确后缀命中：health_range_99_semantic_disposition；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：交易所/指数公司相同交易窗口价格与成分、报告原页。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 03 / A｜`KB-71-HEALTH-REPORT-85E682816E7E`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/西王食品-000639-业绩符合预期-保健品受益成本下降-业绩预告点评-85e682816e7e-a79051375492__20260917.md`；实算 SHA-256 `405d0add0ec6ce1db467157de46eb54d6c6a3ed044b0bb27c10600f34141786d`。
- 已登记 SOURCE：`SRC-20260917-001-0449`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/西王食品-000639-业绩符合预期-保健品受益成本下降-业绩预告点评-85e682816e7e.md`；实算 SHA-256 `88586642eb0ae738f2a467303dff981e4996f1c02232b5ea304d7350c9f9b7df`；资产/全局索引 L459/L665；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L164：`上半年盈利 2.0-2.1 亿元， 同比增长32.13%-38.73%， 业绩符合预期。`。入选理由：2018西王食品预告利润2.0–2.1亿元及同比32.13–38.73%是预告，不能当已审定实绩。
- 先验与排重：r06 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 56 既审 ID。专项正文精确后缀命中：无；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：公司2018半年度业绩预告和正式中报巨潮公告，区分预告与实绩。预计难度：中；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 04 / A｜`KB-71-HEALTH-REPORT-08BDA99F78EA`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/商贸零售行业-如何看华熙生物功能性食品成长空间-始于玻尿酸-不止于玻尿酸-20210123-安信证券-50页-1-1-08bda99f78ea-dfa22f6ce796__20260917.md`；实算 SHA-256 `055ebc928f054a78ef8394f1b27a2d87cd5fae6e15ded11a1d195dde21e99ec3`。
- 已登记 SOURCE：`SRC-20260917-001-0331`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/商贸零售行业-如何看华熙生物功能性食品成长空间-始于玻尿酸-不止于玻尿酸-20210123-安信证券-50页-1-1-08bda99f78ea.md`；实算 SHA-256 `e9e60a2cd5d2cd00e7134187aea317ea4208d06704ad2f47d5b27c2b7efe7db9`；资产/全局索引 L341/L547；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L128：`■2021 年 1 月国家卫生健康委批准由华熙生物申报的透明质酸钠（HA）为`。入选理由：2021透明质酸钠获新食品原料批准不等于任何HA食品疗效获批。
- 先验与排重：r06 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 56 既审 ID。专项正文精确后缀命中：无；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：卫健委2021透明质酸钠新食品原料公告及适用人群/使用量。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 05 / B｜`KB-71-HEALTH-REPORT-A4CA57CE8EF0`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/定期报告-美国养老金如何进入公募基金-1-a4ca57ce8ef0-fc2e2acf095e__20260917.md`；实算 SHA-256 `86e83ea7d7991000fbb8adfe911b2c0f82b85d7f8d9c9880f1e7ed1f1befc2c6`。
- 已登记 SOURCE：`SRC-20260917-001-0357`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/定期报告-美国养老金如何进入公募基金-1-a4ca57ce8ef0.md`；实算 SHA-256 `ec02d830a0175e31a473ba41b4eed84a60d318bda692c1760e9ab19bf78b097c`；资产/全局索引 L367/L573；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L135：`基金和混合类基金，分别占比 52%、23%、17%和 8%。我们判断，美国`。入选理由：美国养老金投资基金类别52/23/17/8分割须锁定账户/年份/资产分母，不能作现时配置建议。
- 先验与排重：r06 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 56 既审 ID。专项正文精确后缀命中：health_forecast_118_semantic_review；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：美国ICI或DOL同年DC/IRA资产原表与基金类别定义。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 06 / B｜`KB-71-HEALTH-REPORT-F0EB337DA815`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/人口系列专题报告之二-单身经济崛起-房地产养老承压-f0eb337da815-63da64472ebb__20260917.md`；实算 SHA-256 `b1637452db319ddf0f9e58155b20065cf11c1a5494463b68745ecf092cd9b44a`。
- 已登记 SOURCE：`SRC-20260917-001-0132`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/人口系列专题报告之二-单身经济崛起-房地产养老承压-f0eb337da815.md`；实算 SHA-256 `9bbe0aab77b8d6e9f4dc5b2bcd6f74d14ff295c669b8f1b307622c6ccb2c4808`；资产/全局索引 L142/L348；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L126：`当前，中国 15 岁以上未婚人数超 1.3 亿，主要城市单身率均超 50%。且中国青少年`。入选理由：中国15岁以上未婚超1.3亿与主要城市单身率超50%需核人口口径，不能作当前住房预测。
- 先验与排重：r06 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 56 既审 ID。专项正文精确后缀命中：health_range_99_semantic_disposition；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：国家统计局人口普查/婚姻登记原表与城市样本定义。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 07 / B｜`KB-71-HEALTH-REPORT-AFBEAE1117F4`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/2020国人养老准备调研报告-清华大学老龄社会研究中心-腾讯金融研究院-2020-10-81页-1-afbeae1117f4-ab3da834a965__20260917.md`；实算 SHA-256 `1d25b903fcdde7c045286b7e4f321d518b8658bfe3cbca896e561ffb8dee83ca`。
- 已登记 SOURCE：`SRC-20260917-001-0035`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/2020国人养老准备调研报告-清华大学老龄社会研究中心-腾讯金融研究院-2020-10-81页-1-afbeae1117f4.md`；实算 SHA-256 `76aed4fdce917c6ab92fe750d1945c403d862da11096608cf7d503954d75185e`；资产/全局索引 L45/L251；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L187：`1.1.1 老龄化程度快速上升 自1999年以来，我国老年人口数量不断增加。到2018年，我国65岁及以上人口达1.7亿，占总人口比例的11.94%（见图1.1）。预计到2050年前后，我国老年人口数将达到峰值4.87亿，占总人口比例达到34.9%1，也就是说届时我国每三个人中就有一位老年人。此外，随着经济的发展与医疗技术水平的提高，人的预期寿命不断提高。1999年，我国新生儿`。入选理由：2018中国65岁以上约1.7亿/11.94%是历史统计，2050达4.87亿/34.9%是预测。
- 先验与排重：r06 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 56 既审 ID。专项正文精确后缀命中：health_forecast_118_semantic_review；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：国家统计局2018人口公报与联合国/原报告预测模型。预计难度：中；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 08 / B｜`KB-71-HEALTH-REPORT-E20D804D4556`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/2019制胜中国养老金融市场-2019-5-40页-e20d804d4556-acea321d58e5__20260917.md`；实算 SHA-256 `d0a26c7702cbaa06dcc18e3b8bdf10474aa35157987f718e7fee1732d3d70e81`。
- 已登记 SOURCE：`SRC-20260917-001-0029`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/2019制胜中国养老金融市场-2019-5-40页-e20d804d4556.md`；实算 SHA-256 `3441e7b80d0915dec772aa7407299159c6e5b15d60f25eab4e9a194e9468bd5f`；资产/全局索引 L39/L245；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L221：`为 政 府 ，存 量 资 产 约 为4.4万 亿 元 ，占 比 逾7`。入选理由：2019养老金政府支柱约4.4万亿占7%等旧口径不能当现时资产结构。
- 先验与排重：r06 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 56 既审 ID。专项正文精确后缀命中：health_forecast_118_semantic_review, health_range_99_semantic_disposition；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：人社部/财政部/基金业协会同年分支柱资产原表和定义。预计难度：高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 09 / C｜`KB-71-HEALTH-REPORT-DCF9E1F05B4C`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/2018年中国营养保健品行业市场分析-市场规模不断扩大-老年人消费占据半壁江山-1-1-dcf9e1f05b4c-458201556499__20260917.md`；实算 SHA-256 `1261a004de74ed927d802f16860eb7526f32f76dfec3eca6c18fa2c2306e74ab`。
- 已登记 SOURCE：`SRC-20260917-001-0025`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/2018年中国营养保健品行业市场分析-市场规模不断扩大-老年人消费占据半壁江山-1-1-dcf9e1f05b4c.md`；实算 SHA-256 `1c18cd428629cc57655d4d6baa716217523b7492f845b48879f185fb6afb1524`；资产/全局索引 L35/L241；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L155：`2018 年，我国莒养保健品市场销售收入将接近 2900 亿元，较上年`。入选理由：2018营养保健品市场接近2900亿为初步测算，不是当前已审实绩。
- 先验与排重：r06 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 56 既审 ID。专项正文精确后缀命中：无；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：报告原发数据链、国家统计局可比产业分类与年份。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 10 / C｜`KB-71-HEALTH-REPORT-DEA062B80F05`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/飞瓜数据飞瓜品策2024年抖音滋补保健品类线上消费与行业洞察报告41页-1-1-dea062b80f05-23697de74696__20260917.md`；实算 SHA-256 `95434e78a6c1a61c5c44e50d89a5e81c450e090468278aad83d3d8cb1a58e24c`。
- 已登记 SOURCE：`SRC-20260917-001-0512`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/飞瓜数据飞瓜品策2024年抖音滋补保健品类线上消费与行业洞察报告41页-1-1-dea062b80f05.md`；实算 SHA-256 `92fa80f899532b541a17c886e1c6561b972167340398ed1f0554bcfbc50b2123`；资产/全局索引 L522/L728；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L346：`数据说明：分别选取2022-2024年商品销量大于0的商品数据，非平台全量数据，部分数据已做脱敏化处理，飞瓜数据06`。入选理由：飞瓜抖音滋补保健商品样本仅选有销量者，不是平台全量；不可外推总体增长。
- 先验与排重：r06 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 56 既审 ID。专项正文精确后缀命中：health_forecast_118_semantic_review, health_range_99_semantic_disposition；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：飞瓜原发方法页及抖音电商一方类目与全量口径。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 11 / C｜`KB-71-HEALTH-REPORT-EF34AD2FBB82`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/蝉妈妈智库-抖音电商保健食品行业研究报告-万亿级蓝海赛道抢先领跑-1-1-ef34ad2fbb82-b6b92236542b__20260917.md`；实算 SHA-256 `e2961c78174346a0a153c427ef5f10ecf880980332fa2fa66764bfab4d02b95d`。
- 已登记 SOURCE：`SRC-20260917-001-0444`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/蝉妈妈智库-抖音电商保健食品行业研究报告-万亿级蓝海赛道抢先领跑-1-1-ef34ad2fbb82.md`；实算 SHA-256 `eda813624d5a3cb77d504e177c68c9befcd6d235fbaf8fb2de144d6a4a1bbb15`；资产/全局索引 L454/L660；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L156：`今年初，抖音电商更新保健食品行业管理规范 ，放松了品牌入驻条件 。本报告以2022年1月至2023年6月为分析`。入选理由：2023抖音保健食品品牌入驻放宽政策需核平台版本与适用主体，不可作当前准入许可。
- 先验与排重：r06 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 56 既审 ID。专项正文精确后缀命中：health_range_99_semantic_disposition；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：抖音电商2023/现行官方类目入驻规则、经营资质要求。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 12 / C｜`KB-71-HEALTH-REPORT-38D92E371CE2`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/Tastewise-2019年功能性食品报告-英文-2020-12-22页-2-38d92e371ce2-a8808d6b913e__20260917.md`；实算 SHA-256 `fc61a1ba8f393310e3215e7f30bd25c9976f3e9e8ecd63c372c7bc3b3211dc7a`。
- 已登记 SOURCE：`SRC-20260917-001-0086`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/Tastewise-2019年功能性食品报告-英文-2020-12-22页-2-38d92e371ce2.md`；实算 SHA-256 `67570292d445247e5e0bea734535d43263a34bff446bd0ed80c187d0ef0d497a`；资产/全局索引 L96/L302；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L220：`In the past year we saw 23% increase in the`。入选理由：Tastewise 2019菜单/社媒功能食品增长23%是平台样本指标，非临床效益或2026市场事实。
- 先验与排重：r06 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 56 既审 ID。专项正文精确后缀命中：无；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：Tastewise原发报告和菜单/社媒样本方法、原平台数据定义。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

## 互斥写入与验收接口

- A 组只审 01–04，独占 `HEALTH_R06_NEXT12_A_SOURCE_CLAIM_AUDIT__20260926.md`；B 组只审 05–08，独占 `HEALTH_R06_NEXT12_B_SOURCE_CLAIM_AUDIT__20260926.md`；C 组只审 09–12，独占 `HEALTH_R06_NEXT12_C_SOURCE_CLAIM_AUDIT__20260926.md`。三个子执行者不得写彼此文件，不得写简报、集成或 r07；Primary 独占 `HEALTH_R06_NEXT12_INTEGRATED_ACCEPTANCE__20260926.md` 与 `HEALTH_559_EVIDENCE_COVERAGE__r07__20260926.json/.md`。
- 子报告每 ID 回传完整 ID、当前 MD/SOURCE 真 SHA、主张行、事实/预测/意见拆分、实际读到的一方 URL/页行与版次、C/E 映射、verdict/confidence/use_policy、权利风险/许可未知、未核范围。高影响主张不得 `usable`；一方取不到就 hold。Root 只作最终独立验收与总控，不与 Primary 竞争写入。
- Primary 先审子报告并修复首轮验收失败，再集成；r07 只改本 12 ID，547 个未选记录深度相等。旧版台账字节不变，字段 true 仅由报告实读支持；已审但原数字仍 null 时必须保留排重。Markdown-first、Skill 和 G10 只读验收在集成后执行。

<!-- PAISHU_META created_at=2026-09-26T17:09:06+08:00 updated_at=2026-09-26T17:09:06+08:00 last_verified_at=2026-09-26T17:09:06+08:00 authority_scope=project-governance-evidence source_hash=sha256:ca77286ddad37ef80d89c2f851b3a40f00125ebb498e024e01643270f16ff4e3 freshness_status=current supersedes=none superseded_by=none -->

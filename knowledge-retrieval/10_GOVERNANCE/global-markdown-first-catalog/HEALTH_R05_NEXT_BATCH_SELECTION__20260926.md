# HEALTH r05 下一有界批次：12 ID 冻结选择

- 冻结时点：2026-09-26T16:47:24+08:00；唯一 operational Primary：CIO。只承接既有全库治理 lineage，不创建第二队列；本简报 `mutation_authority=false`。
- 前态：r05 `8263be81ea129e0fe3ba41ee7a09e0f6b5aebe32e5a235b762a7dbfc20e73bf8`；r08 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；总控 `bfd984556a49291c8c19086c7e1d99cb0a9567e5f5e6507e1f2e2406d11e9da0`。冻结后若任一前态或目标路径/SHA 漂移，暂停派发并通知 Root。
- 本批 12 个 review/internal 完整 ID，A/B/C 各 4 个互斥；只新写本简报、三份组报告、Primary 集成报告与后续 r06 双文件。正式 KB、登记 SOURCE、四索引、status/access、向量/数据库、Provider、Portable、Live、Current 均禁止写入。

## 排重与选择方法

- r05 `next_selection_baseline.exclude_bounded_audit_ids` 的既审 44 ID 全部排除。每项 `representative_claim_checked=null` 且 `rights_checked=null`，逐项检索 r05 登记专项报告；仅时间语义分型不算逐源事实审计。另排除已在健康一方逐项专项中命中的候选。旧 PDF 缺失不是入选理由。
- 风险优先：医药/动物疫苗政策、体检统计、儿童营养和口服抗衰功效误读、养老金调查与投资回报的现时误读；难度为一方资料可达性和口径重建成本，不是完成承诺。

## 逐 ID 冻结

### 01 / A｜`KB-71-HEALTH-REPORT-2EA0B634F501`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/医疗保健-印发母婴儿童行动计划-荐6股-2ea0b634f501-86eed7e921e7__20260917.md`；实算 SHA-256 `529eeb8883dd936bcfba7da876bbb64d5e8328fe093a3a2825bd600efbf53b9e`。
- 已登记 SOURCE：`SRC-20260917-001-0227`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/医疗保健-印发母婴儿童行动计划-荐6股-2ea0b634f501.md`；实算 SHA-256 `271bc6c7f814517654e18581ad232303ecb3af07861022115a4a184adc779b27`；资产/全局索引 L237/L443；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L276：`5 月 3 日，国家卫健委发布了《关于印发母婴安全行动计划（2018-2020 年)和健`。入选理由：2018 母婴安全与健康儿童行动计划的目标是历史政策，不能作当前执行计划或临床效果。
- 先验与排重：r05 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 44 既审 ID。专项正文精确后缀命中：health_range_99_semantic_disposition；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：国家卫健委2018原通知、2021后续行动计划与相关指标发布。预计难度：中；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 02 / A｜`KB-71-HEALTH-REPORT-152729EB46AE`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/动物保健行业深度-政策催化-养殖规模化提速-口蹄疫市场苗规模扩容-1-1-152729eb46ae-0385aa072a0b__20260917.md`；实算 SHA-256 `cbf1f621a1601f657aac51000f845fa90e1ba5ceaf290cf1a6d1c218f33d0b47`。
- 已登记 SOURCE：`SRC-20260917-001-0212`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/动物保健行业深度-政策催化-养殖规模化提速-口蹄疫市场苗规模扩容-1-1-152729eb46ae.md`；实算 SHA-256 `608edaccad5962fe68cb232f52c5308d9d58b346b65929692b2ffa39b8c5b06d`；资产/全局索引 L222/L428；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L146：`相关报告 物种间的渗透率，我们预计到 2020 年口蹄疫市场规模预计达到 72.15`。入选理由：口蹄疫市场苗到2020年约72.15亿元是旧投资预测，不是疫苗效果或实绩。
- 先验与排重：r05 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 44 既审 ID。专项正文精确后缀命中：health_range_99_semantic_disposition；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：农业农村部强免与先打后补政策、当期市场原始统计。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 03 / A｜`KB-71-HEALTH-REPORT-95D639EEE62F`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/改革背景下-求变寻新-关注医药流通-康复-医疗信息化行业机会-95d639eee62f-98996272eaf6__20260917.md`；实算 SHA-256 `d1a84b129b80c9d54ddda606d9b96d2e28f1f4b97985b3f71e0056cd801b3cd6`。
- 已登记 SOURCE：`SRC-20260917-001-0385`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/改革背景下-求变寻新-关注医药流通-康复-医疗信息化行业机会-95d639eee62f.md`；实算 SHA-256 `7f424a07b08469e8d9f372c834bbbd0fdcea43119ab23b17004a61a17e290e37`；资产/全局索引 L395/L601；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L169：`药价改革与互联网处方药销售放开可能成为影响 2015 年医药板块内个股表现的最重要`。入选理由：2015药价改革与互联网处方药放开被券商预测为板块催化，不可冒充当前药品销售法规。
- 先验与排重：r05 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 44 既审 ID。专项正文精确后缀命中：health_forecast_118_semantic_review；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：国家药监局/医保局原发药价及网售处方药规则、时间线。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 04 / A｜`KB-71-HEALTH-REPORT-85B2ECAF9975`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/医疗保健行业体检行业深度-透过-年鉴-看我国医疗机构体检人次变化-20190218-太平洋证券-22页-85b2ecaf9975-c417cc5b6e3e__20260917.md`；实算 SHA-256 `cbe8d8e5383b401eb7693f0071c86fa7cc9cf66f6e440351805f4843f19d1c62`。
- 已登记 SOURCE：`SRC-20260917-001-0275`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/医疗保健行业体检行业深度-透过-年鉴-看我国医疗机构体检人次变化-20190218-太平洋证券-22页-85b2ecaf9975.md`；实算 SHA-256 `249e13a94e3d3a5ddbb5d1b349438a889d473df9ac1878a96113659f80ac2c33`；资产/全局索引 L285/L491；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L723：`2017 年在医院总体检人次中，公立医院人次占比83%，民营医院占比17%。相较2010 年公立`。入选理由：2017医院体检人次公立83%/民营17%的医院分母不可外推全国所有体检机构。
- 先验与排重：r05 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 44 既审 ID。专项正文精确后缀命中：无；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：国家卫健委2017卫生健康事业统计公报/年鉴原表与机构分类。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 05 / B｜`KB-71-HEALTH-REPORT-53462841F2ED`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/哈药益普索2024儿童膳食习惯及儿童保健品态度洞察不够吧35页-53462841f2ed-b63c35299e62__20260917.md`；实算 SHA-256 `081cc30b0e4b117bf04b9548af2913e08e9074f7e3080f2fd7e767c01f02b452`。
- 已登记 SOURCE：`SRC-20260917-001-0330`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/哈药益普索2024儿童膳食习惯及儿童保健品态度洞察不够吧35页-53462841f2ed.md`；实算 SHA-256 `5941954d8aca9f9e3e0cb5806fc93dacc94a882bea7ef1cb91722d5f3531a513`；资产/全局索引 L340/L546；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L345：`超过 90% 的妈妈都被孩子不好好吃饭所困扰，一线城市尤为明显；具体的问题则主要集中在`。入选理由：益普索儿童膳食报告逾90%妈妈困扰是样本调查态度，不能作全国儿童营养患病率。
- 先验与排重：r05 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 44 既审 ID。专项正文精确后缀命中：无；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：益普索/哈药原发报告样本方法、国家卫健委儿童营养监测。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 06 / B｜`KB-71-HEALTH-REPORT-BBF49AB39853`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/2025口服抗衰消费者趋势洞察报告-最终版-功能食品圈-库润数据-2025-35页-1-bbf49ab39853-2f9958d7f48e__20260917.md`；实算 SHA-256 `ef75bca80a51ced716f792477feac1436cdcf046b7f0612907cc6bd51872a6ad`。
- 已登记 SOURCE：`SRC-20260917-001-0069`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/2025口服抗衰消费者趋势洞察报告-最终版-功能食品圈-库润数据-2025-35页-1-bbf49ab39853.md`；实算 SHA-256 `2679bafba4640c700ae561df81b16bf022eebf1043d7f4889bb8b0261b9040dc`；资产/全局索引 L79/L285；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L281：`口服抗衰品类在主流媒体平台的声量及互动量于 2025 年 4 月出现显著增长，而 2024 年 9 月总声量的突然走高，推测可`。入选理由：2025口服抗衰社媒声量增长是平台讨论而非产品效果或临床证据。
- 先验与排重：r05 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 44 既审 ID。专项正文精确后缀命中：health_range_99_semantic_disposition；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：库润/功能食品圈原发样本和平台口径、国家药监局/卫健委功效边界。预计难度：高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 07 / B｜`KB-71-HEALTH-REPORT-F5B70452FC8B`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/2025年中国跨境进口保健品市场分析报告-1-f5b70452fc8b-861670019757__20260917.md`；实算 SHA-256 `478e367a0752240c8c6748d4349d6e174f7c0455c7070b174587eecc3579e798`。
- 已登记 SOURCE：`SRC-20260917-001-0070`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/2025年中国跨境进口保健品市场分析报告-1-f5b70452fc8b.md`；实算 SHA-256 `19e29e6153cde88c92bdf16d04ff8267bf8b053ba63c6690c289837a6aea1922`；资产/全局索引 L80/L286；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L153：`中 国 保 健 品 市 场 规 模 预 计 超 3500亿 ， 增 幅 超 10%； 渗 透 率 远 低 于 其 他 国 家 但 人 均 消 费 金 额 增 幅 却 远 超 其 他 国 家 ——中 国 保 健 品 市 场 蕴 藏 着 巨 大 的 可 挖 掘 、 可 增 长 空 间 ， 企 业 不 管`。入选理由：2025保健品市场超3500亿是预计值，非已实现规模或跨境进口实际总额。
- 先验与排重：r05 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 44 既审 ID。专项正文精确后缀命中：health_forecast_118_semantic_review, health_range_99_semantic_disposition；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：报告原发行方数据表、海关/统计局可比跨境进口口径。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 08 / B｜`KB-71-HEALTH-REPORT-D478AD002ADC`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/2024年居民养老现状消费调查报告-2024-10-19页-2-d478ad002adc-417fa7bde996__20260917.md`；实算 SHA-256 `3c2e7c2fb2ba7d3c40b9b82a325eb26ea2c22c8e37138ddd3a9953147d335e13`。
- 已登记 SOURCE：`SRC-20260917-001-0068`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/2024年居民养老现状消费调查报告-2024-10-19页-2-d478ad002adc.md`；实算 SHA-256 `d6de8c4af78876f630d74d853f0af4fcb9413cad9947860e35e143129ef7d42e`；资产/全局索引 L78/L284；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L281：`调查显示，73.72%（13852 人）老人更倾向于居家（上门）养老，`。入选理由：2024调查中73.72%倾向居家养老属于特定样本偏好，非全国老人服务覆盖率。
- 先验与排重：r05 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 44 既审 ID。专项正文精确后缀命中：无；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：报告原发机构和样本框、民政部/老龄办官方可比调查。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 09 / C｜`KB-71-HEALTH-REPORT-F13A36E2E6D6`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/复旦大学-2024年新经济时代精智人群养老新洞察报告-f13a36e2e6d6-e99a893639f3__20260917.md`；实算 SHA-256 `ec8385550aaf66c3b62177c27781b3ff0d6cd9fbe9a9851039fa8814f674db4b`。
- 已登记 SOURCE：`SRC-20260917-001-0342`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/复旦大学-2024年新经济时代精智人群养老新洞察报告-f13a36e2e6d6.md`；实算 SHA-256 `4ad3bc247b832b378bc0d63aa970ecba82184ff5a577dc5e3d96c021ebd7be1c`；资产/全局索引 L352/L558；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L158：`据国家统计局发布的数据，截至2023年底，我国65岁及以上人口2.17亿人，占全国人口15.4%，已达到中度老龄化社会的国际标准（14%）。`。入选理由：报告称2023中国65岁以上2.17亿/15.4%须核统计年末与人口口径，不作2026现值。
- 先验与排重：r05 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 44 既审 ID。专项正文精确后缀命中：health_range_99_semantic_disposition；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：国家统计局2023人口统计公报与报告原发样本。预计难度：中；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 10 / C｜`KB-71-HEALTH-REPORT-AEB0755C51D8`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/中国农村养老金融调查研究报告2022-中国养老金融50人论坛-腾讯金融研究院-aeb0755c51d8-fdbbb68f07ed__20260917.md`；实算 SHA-256 `7c138347950e834d0563163b4eaea214996c9742e7c2299dca219e95ff74cf4c`。
- 已登记 SOURCE：`SRC-20260917-001-0108`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/中国农村养老金融调查研究报告2022-中国养老金融50人论坛-腾讯金融研究院-aeb0755c51d8.md`；实算 SHA-256 `cd3a8af98126a8ad796f53a5bef4635a9d6beaf92a6bf4e9cae7c19c86c26d61`；资产/全局索引 L118/L324；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L475：`人群覆盖情况。调查结果显示，有89.92%的调查对象参加了不同种类的社会基本养老保险制度，其`。入选理由：2022农村养老调查89.92%参保是样本比例，不可外推全国农村参保率。
- 先验与排重：r05 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 44 既审 ID。专项正文精确后缀命中：health_range_99_semantic_disposition；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：CAFF50/腾讯金融研究院原发调查方法与人社部参保统计。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 11 / C｜`KB-71-HEALTH-REPORT-DEF276EB2734`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/调查推介-中国养老金融调查报告-2022-CAFF50-2022-10-61页-def276eb2734-a6f69bdb187c__20260917.md`；实算 SHA-256 `a7abe2cccc60baefd6efb4b59b44147829034ab71e055ba6b7bd7624e0a9ae63`。
- 已登记 SOURCE：`SRC-20260917-001-0477`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/调查推介-中国养老金融调查报告-2022-CAFF50-2022-10-61页-def276eb2734.md`；实算 SHA-256 `7acd21b9c04a666f5a52a78f9d1d71673f29b155a6e0f92f95ae65edad88391f`；资产/全局索引 L487/L693；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L1349：`4.94% 的调查对象明确表⽰不愿参与，这反映出我国个⼈养⽼⾦制度存在较好的市场基础。具体`。入选理由：2022养老金融调查4.94%不愿参与个人养老金是调查态度，非实际开户/缴费结果。
- 先验与排重：r05 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 44 既审 ID。专项正文精确后缀命中：无；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：CAFF50原报告问卷样本与人社部后续个人养老金开户/缴费口径。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 12 / C｜`KB-71-HEALTH-REPORT-D27AE443BBBD`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/保险行业系列深度之二-保险-养老社区-布局养老产业-抢占蓝海市场-提升保险服务覆盖度-d27ae443bbbd-858a3396e250__20260917.md`；实算 SHA-256 `48b975b7dfd0126f4ef75a5b22d91e4da2d1c9c00344b0c159e4ef75ab9deaf4`。
- 已登记 SOURCE：`SRC-20260917-001-0170`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/保险行业系列深度之二-保险-养老社区-布局养老产业-抢占蓝海市场-提升保险服务覆盖度-d27ae443bbbd.md`；实算 SHA-256 `0153631c2e388b324d0aea0521af10c6add8702abece647699a8e958cec0820c`；资产/全局索引 L180/L386；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L177：`资养老地产投资收益率稳定在较高水平， 截止2019 年 Q1， 十年年均复合投资收益率为11.7%，`。入选理由：美国养老地产十年回报11.7%不能当中国养老社区投资保证。
- 先验与排重：r05 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 44 既审 ID。专项正文精确后缀命中：无；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：原券商报告引用的美国REITs/养老社区收益原表与风险披露。预计难度：高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

## 互斥写入与验收接口

- A 组只审 01–04，独占 `HEALTH_R05_NEXT12_A_SOURCE_CLAIM_AUDIT__20260926.md`；B 组只审 05–08，独占 `HEALTH_R05_NEXT12_B_SOURCE_CLAIM_AUDIT__20260926.md`；C 组只审 09–12，独占 `HEALTH_R05_NEXT12_C_SOURCE_CLAIM_AUDIT__20260926.md`。三个子执行者不得写彼此文件，不得写简报、集成或 r06；Primary 独占 `HEALTH_R05_NEXT12_INTEGRATED_ACCEPTANCE__20260926.md` 与 `HEALTH_559_EVIDENCE_COVERAGE__r06__20260926.json/.md`。
- 子报告每 ID 回传完整 ID、当前 MD/SOURCE 真 SHA、主张行、事实/预测/意见拆分、实际读到的一方 URL/页行与版次、C/E 映射、verdict/confidence/use_policy、权利风险/许可未知、未核范围。高影响主张不得 `usable`；一方取不到就 hold。Root 只作最终独立验收与总控，不与 Primary 竞争写入。
- Primary 先审子报告并修复首轮验收失败，再集成；r06 只改本 12 ID，547 个未选记录深度相等。旧版台账字节不变，字段 true 仅由报告实读支持；已审但原数字仍 null 时必须保留排重。Markdown-first、Skill 和 G10 只读验收在集成后执行。

<!-- PAISHU_META created_at=2026-09-26T16:47:24+08:00 updated_at=2026-09-26T16:47:24+08:00 last_verified_at=2026-09-26T16:47:24+08:00 authority_scope=project-governance-evidence source_hash=sha256:8263be81ea129e0fe3ba41ee7a09e0f6b5aebe32e5a235b762a7dbfc20e73bf8 freshness_status=current supersedes=none superseded_by=none -->

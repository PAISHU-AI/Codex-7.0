# HEALTH r04 下一有界批次：9 ID 冻结选择

- 冻结时点：2026-09-26T16:21:34+08:00；唯一 operational Primary：CIO。只承接既有全库治理 lineage，不创建第二队列；本简报 `mutation_authority=false`。
- 前态：r04 `ba6ac390f71e86e600337113ee83bbe9fe610bba44b8379c407209dde726fa5d`；r08 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；总控 `ea39c6f3b7f06de9cd081c79b487b95bed910e33fe85c33cf1f8fc5a67b7b846`。冻结后若任一前态或目标路径/SHA 漂移，暂停派发并通知 Root。
- 本批 9 个 review/internal 完整 ID，A/B/C 各 3 个互斥；只新写本简报、三份组报告、Primary 集成报告与后续 r05 双文件。正式 KB、登记 SOURCE、四索引、status/access、向量/数据库、Provider、Portable、Live、Current 均禁止写入。

## 排重与选择方法

- r04 `next_selection_baseline.exclude_bounded_audit_ids` 的 Next12+Next10+Next13 共 35 ID 全部排除。每项 `representative_claim_checked=null` 且 `rights_checked=null`，逐项检索 r04 登记的专项报告；仅时间语义分型不算逐源事实审计。另排除已在健康一方逐项专项中命中的候选。旧 PDF 缺失不是入选理由。
- 风险优先：养老金政策/预测、医学市场预测、食品标签声称、人口与基金统计的现时误读；难度为一方资料可达性和口径重建成本，不是完成承诺。

## 逐 ID 冻结

### 01 / A｜`KB-71-HEALTH-REPORT-FBD789507EB0`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/中国养老金报告-第三支柱元年-安永-2023-3-22页-fbd789507eb0-57d007c31d10__20260917.md`；实算 SHA-256 `88b86a87516f781938d8a4cde164c9f5eae3aa6f5da745688f6c475c1e44b717`。
- 已登记 SOURCE：`SRC-20260917-001-0106`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/中国养老金报告-第三支柱元年-安永-2023-3-22页-fbd789507eb0.md`；实算 SHA-256 `b101e570782235e8279661d1f6951d6f96e993b3e95f23ec46e18d802a74206d`；资产/全局索引 L116/L322；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L236：`6 缴费上限 个人缴费每年上线为人民币12000元`。入选理由：2023 安永报告的个人养老金年缴费 12000 元与 3% 领取税率；政策时点可能被误作所有产品当前承诺。
- 先验与排重：r04 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 35 既审 ID。专项正文精确后缀命中：health_forecast_118_semantic_review；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：财政部/税务总局 2022 公告与人社部现行实施说明，区分缴费、投资、领取。预计难度：中；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 02 / A｜`KB-71-HEALTH-REPORT-FA4EEB656625`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/保险行业康养系列专题三-人口老龄化-持续政策扶持-商业养老保险发展是大势所趋-20210716-海通证券-36页-fa4eeb656625-a7f32dff446c__20260917.md`；实算 SHA-256 `ce50d70bcede922d036ee61be236bb3eea733215160aa45c0c3af17da0982cb3`。
- 已登记 SOURCE：`SRC-20260917-001-0166`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/保险行业康养系列专题三-人口老龄化-持续政策扶持-商业养老保险发展是大势所趋-20210716-海通证券-36页-fa4eeb656625.md`；实算 SHA-256 `088798cfafd6706bbb629f45b2c6831442edffd6b2808a026f34d49317d04a3f`；资产/全局索引 L176/L382；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L164：`前我国 65 岁以上老年人口已达 1.9 亿人，占比 13.5%，已逼近深度老龄化（14%）。`。入选理由：2021 券商援引七普 65 岁以上约 1.9 亿、13.5%，并推演 2035 结余耗尽；人口观察与基金预测不得合并。
- 先验与排重：r04 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 35 既审 ID。专项正文精确后缀命中：无；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：国家统计局七普人口表、社科院精算报告原方法与后续更新。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 03 / A｜`KB-71-HEALTH-REPORT-A4898BF39511`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/中国养老金市场白皮书-贝恩-2023-a4898bf39511-e5302ebe0609__20260917.md`；实算 SHA-256 `b8cdc3910ccb14a40f5e282096ba889bcb5a5ba84c9e6e49d420d953d039ed8b`。
- 已登记 SOURCE：`SRC-20260917-001-0105`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/中国养老金市场白皮书-贝恩-2023-a4898bf39511.md`；实算 SHA-256 `b12a35384c4b4ae9fb2dfc181dd38fac883439fd622219b1314cf1d5915b0e8d`；资产/全局索引 L115/L321；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L234：`和基本养老保险制度，基本养老金累计结余预计在2035年耗尽，养老资金匮乏问题迫在眉睫。`。入选理由：贝恩转述社科院 2035 基本养老金累计结余耗尽是情景预测，不能写成已确定的现时财政结果。
- 先验与排重：r04 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 35 既审 ID。专项正文精确后缀命中：health_forecast_118_semantic_review, health_range_99_semantic_disposition；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：社科院《中国养老金精算报告2019—2050》原模型、财政/人社当前制度口径。预计难度：高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 04 / B｜`KB-71-HEALTH-REPORT-AC1743F11B55`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/2024中国功能食品消费者洞察报告-库润数据-功能食品圈-微博健康-2024-1-43页-ac1743f11b55-a8451b2aca32__20260917.md`；实算 SHA-256 `2efb049c8dfe45e0fcbff4ec18c7b745665aea7c26b08e814557057e115b9ef8`。
- 已登记 SOURCE：`SRC-20260917-001-0066`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/2024中国功能食品消费者洞察报告-库润数据-功能食品圈-微博健康-2024-1-43页-ac1743f11b55.md`；实算 SHA-256 `f0c506f8a2917ed6429e0e6e30ade2a961b16625ca3a495d785c2773caffce03`；资产/全局索引 L76/L282；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L230：`普通功能食品：本质上仍是普通食品，按照普通食品进行监管，产品上市前无须注册或备案，除《GB28050-`。入选理由：功能食品报告称普通食品除 GB28050-2011 允许者外不得作其他功能声称；法律/标准版本和适用边界易误读。
- 先验与排重：r04 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 35 既审 ID。专项正文精确后缀命中：health_forecast_118_semantic_review；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：国家卫健委/市场监管总局现行标签标准与普通食品宣称规则。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 05 / B｜`KB-71-HEALTH-REPORT-BD3C5608CBCA`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/医疗保健行业糖尿病产业链专题报告-甜蜜链情-完美生态圈-1-bd3c5608cbca-cd1e3cf93283__20260917.md`；实算 SHA-256 `9f7f4c56200a1d86206585cbeff53b22da6d39379740d6a23bd30d7ae8cecac2`。
- 已登记 SOURCE：`SRC-20260917-001-0281`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/医疗保健行业糖尿病产业链专题报告-甜蜜链情-完美生态圈-1-bd3c5608cbca.md`；实算 SHA-256 `6d5c11e9dd6599ffe3cb25723228a0828e97e5a373f34f86ac9c7aee49bc7d14`；资产/全局索引 L291/L497；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L135：`到 2020 年国内血糖监测市场 180 亿元、降糖药 1000 亿元、胰岛素 760 亿元。`。入选理由：2015 券商对 2020 血糖监测/药物市场的 180/1000/760 亿元预测不可冒充实绩或医学疗效。
- 先验与排重：r04 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 35 既审 ID。专项正文精确后缀命中：health_forecast_118_semantic_review；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：原券商预测表与国家卫健委/药监局/一方行业统计的可比实绩。预计难度：高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 06 / B｜`KB-71-HEALTH-REPORT-D2A4AF05DC64`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/医药生物行业-招标疫苗市场化是方向-宠物市场空间大-动物保健品行业深度报告-1-d2a4af05dc64-90b5f1120307__20260917.md`；实算 SHA-256 `12ac5154ff437d9823bec8d646fbab1e5e8761410b0228b46aea37f909c822c1`。
- 已登记 SOURCE：`SRC-20260917-001-0303`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/医药生物行业-招标疫苗市场化是方向-宠物市场空间大-动物保健品行业深度报告-1-d2a4af05dc64.md`；实算 SHA-256 `0b8da9981564e1ad6a12c2558551a0e925a5b3902c0e6f7f32dd9a24ac39ef50`；资产/全局索引 L313/L519；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L152：`国外宠物市场占到整个动物保健品市场的40%,其次是经济动物。 行业平均市盈率 26 /`。入选理由：旧动物保健品报告称国外宠物占动保市场 40%，不能当中国当前宠物市场结构。
- 先验与排重：r04 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 35 既审 ID。专项正文精确后缀命中：无；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：报告原统计出处、农业农村部动物疫苗/宠物政策与可比行业定义。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 07 / C｜`KB-71-HEALTH-REPORT-B0095196DBE3`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/医疗保健行业-中国健康生活趋势概览-b0095196dbe3-0dee6e448f54__20260917.md`；实算 SHA-256 `fe0c8fbf50654eae81e174a563550141d78d4243c7edbea7420feea2b5f4b2a3`。
- 已登记 SOURCE：`SRC-20260917-001-0243`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/医疗保健行业-中国健康生活趋势概览-b0095196dbe3.md`；实算 SHA-256 `fa0bbdec74fa383e1c4b458cc7fbca1a577b8413dad52cb59b16719d0004ed5b`；资产/全局索引 L253/L459；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L202：`出为1,685元人民币， 占总支出的8.5%，相`。入选理由：旧报告把 2018 人均医疗保健消费 1685 元及 8.5%推到 2.4 万亿市场；统计期、价格和推算分母需分开。
- 先验与排重：r04 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 35 既审 ID。专项正文精确后缀命中：health_forecast_118_semantic_review；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：国家统计局 2018 居民收支公报原表及人口分母。预计难度：中；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 08 / C｜`KB-71-HEALTH-REPORT-D4BC0154DD28`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/场内基金与创新产品周报-养老FOF推出1周年-规模突破170亿元-个人投资者近7成-1-d4bc0154dd28-49432c756e8b__20260917.md`；实算 SHA-256 `9d7837d963e47fc56e0c1259d42eb6864fa4552cd3f5b9898173e32a44a26762`。
- 已登记 SOURCE：`SRC-20260917-001-0340`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/场内基金与创新产品周报-养老FOF推出1周年-规模突破170亿元-个人投资者近7成-1-d4bc0154dd28.md`；实算 SHA-256 `f2c7549510fd22c61b16b42a9ecc8562b4b724faa6213498b08cfd45c8ce1f1c`；资产/全局索引 L350/L556；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L130：`成。根据 Wind 统计数据，截止 9 月底已成立的养老目标 FOF 55 只， 合`。入选理由：2019Q3 养老FOF 55只、170亿元及投资者近七成不可作当前基金规模/回报。
- 先验与排重：r04 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 35 既审 ID。专项正文精确后缀命中：无；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：基金业协会/基金定期报告当期基金数量、规模与持有人结构。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

### 09 / C｜`KB-71-HEALTH-REPORT-AE395EC66595`

- 当前正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/医药生物行业健康养老产业深度报告-老龄化孕育巨大养老需求-政策变化引发主题投资机会-ae395ec66595-e26f3e996f96__20260917.md`；实算 SHA-256 `9b6ce5fcd52cb72928e08dbf035d4f42575a831c346d73d03085acc733ef1a38`。
- 已登记 SOURCE：`SRC-20260917-001-0305`，`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/医药生物行业健康养老产业深度报告-老龄化孕育巨大养老需求-政策变化引发主题投资机会-ae395ec66595.md`；实算 SHA-256 `fe45d2dee03f1d93d9e401b4cc46bd83c968a5aa98b992532f7cab7658496fd3`；资产/全局索引 L315/L521；角色 `review; legacy_knowledge_artifact/derived_transcription`。
- 代表主张定位：正式 MD L148：`目前国内养老模式仍以居家为主流，人数占比约为 96%，该模式对上`。入选理由：旧医药研报将居家养老占比约96%视为当时市场基础，不能当当前服务覆盖或政策定论。
- 先验与排重：r04 仅格式/登记来源字节已核，代表主张事实证据和权利仍 null；已排除 35 既审 ID。专项正文精确后缀命中：无；命中者仅时间语义分型，不是本主张的一方来源实读。
- 一方定点核查：国家卫健委/民政部当期与现行养老服务统计，核居家/社区/机构定义。预计难度：中高；失败时 `insufficient/not_assessed/hold`，不以同题新 PDF 或转载充旧同版。

## 互斥写入与验收接口

- A 组只审 01–03，独占 `HEALTH_R04_NEXT9_A_SOURCE_CLAIM_AUDIT__20260926.md`；B 组只审 04–06，独占 `HEALTH_R04_NEXT9_B_SOURCE_CLAIM_AUDIT__20260926.md`；C 组只审 07–09，独占 `HEALTH_R04_NEXT9_C_SOURCE_CLAIM_AUDIT__20260926.md`。三个子执行者不得写彼此文件，不得写简报、集成或 r05；Primary 独占 `HEALTH_R04_NEXT9_INTEGRATED_ACCEPTANCE__20260926.md` 与 `HEALTH_559_EVIDENCE_COVERAGE__r05__20260926.json/.md`。
- 子报告每 ID 回传完整 ID、当前 MD/SOURCE 真 SHA、主张行、事实/预测/意见拆分、实际读到的一方 URL/页行与版次、C/E 映射、verdict/confidence/use_policy、权利风险/许可未知、未核范围。高影响主张不得 `usable`；一方取不到就 hold。Root 只作最终独立验收与总控，不与 Primary 竞争写入。
- Primary 先审子报告并修复首轮验收失败，再集成；r05 只改本 9 ID，550 个未选记录深度相等。旧版台账字节不变，字段 true 仅由报告实读支持；已审但原数字仍 null 时必须保留排重。Markdown-first、Skill 和 G10 只读验收在集成后执行。

<!-- PAISHU_META created_at=2026-09-26T16:21:34+08:00 updated_at=2026-09-26T16:21:34+08:00 last_verified_at=2026-09-26T16:21:34+08:00 authority_scope=project-governance-evidence source_hash=sha256:ba6ac390f71e86e600337113ee83bbe9fe610bba44b8379c407209dde726fa5d freshness_status=current supersedes=none superseded_by=none -->

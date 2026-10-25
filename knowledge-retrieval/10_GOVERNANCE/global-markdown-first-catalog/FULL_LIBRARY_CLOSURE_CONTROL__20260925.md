# PAISHU 知识库全库治理与发布：前台控制台

当前控制台核对时间：2026-09-25 23:36（Asia/Shanghai）；最初全库基线为当日 04:49。唯一知识库负责人：PAISHU。本文是进度及授权边界记录，不是正式知识文档、来源登记、向量发布清单或对全部知识有效性的证明。当前派生导航快照为 [`r08`](FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.md)，精确续接 Batch38 的五份 AI 自媒体工作流待复核新版本；原版至 r07 保留历史证据。现时身份与数量仍以资产/全局四索引、`catalog.json`、原件真字节和 Markdown-first 验证器为准，不能只凭派生快照作写入或有效性判断。顶部数值取当前状态；历史增量段保留各自当时时点。

## 可视化进度

| 工作面 | 当前已验证 | 剩余工作或阻碍 | 本次可做动作 |
|---|---:|---|---|
| 当前知识身份与状态 | 763 个 `knowledge_id`：93 active、658 review、12 deprecated | 658 个 review 尚未完成逐条当前适用性核验或明确保留边界 | 分批核验、生成新版 Markdown 和索引；不得批量凭文件名日期激活 |
| 正式 Markdown 与来源 | 782 个正式 MD（763 当前、19 个历史版本）；853 个登记来源；80 个资产、320 个索引；格式验证 0 错误 | 格式通过不等于内容、版权或来源真实性通过 | 新版来源另建编号并计算真实 SHA-256；旧登记来源保持原字节 |
| SOURCE_INDEX 反向链接 | 7 份本地索引中已精确回填 680 行；剩 1 份索引共 21 行 hold | 余下占位须逐项核真实 ZIP/源文和正式知识关系，不能按文件名猜填 | 按来源归属与历史时间语义单独核定；未改变 SOURCE 原件 |
| 健康行业报告 review 子集 | 559 个 ID 已分流：533 历史 PDF 缺失、18 非 PDF 原件缺失、8 PDF 版本指纹不符 | 需要新版发布方证据、原件/版次、图表和权限核验；第三方插页 74 份为与此队列重叠的安全门，不额外相加 | 优先同题清洁候选和第一方可得报告；逐页对照，不把新版当历史原件 |
| 其他 review | 99 个 ID（658－559） | 按来源、适用性、时效、敏感性与业务价值分批处置 | 延续既有 Phase 7 优先队列，已失效的前置哈希重算 |
| 访问控制 | 1 个来源 `restricted` / 正式知识 `internal` 冲突，当前仍为 review | 需精确纠偏并防止个人联系方式外发 | 保持 local-only，不进入 internal 向量；另按冻结目标处理 |
| 活动向量投影 | `paishu-global-v4-siliconflow-qwen3-text06b` 已发布并启用 80 份；在线 G10 对账 0 Finding；另外 13 份 active 均为 confidential/local-only，当前不存在已激活却漏发的 internal 知识 | 新修订知识仍为 review，不可自动发布；历史 disabled 记录不计入 enabled | 仅对来源、适用性、权限和外部处理权利均通过的候选做精确增量发布 |

## 2026-09-25 增量核查记录（14:07，非重写上述 04:49 快照）

本日前台新增逐项核查 **11 个互不重复的 review ID**，均维持待复核、无激活或向量写入；另有此前完成的[益普索双版本 Batch 08](phase7-health-source-reconciliation/IPSOS_IMMUNITY_BEVERAGE_SOURCE_SEARCH_BATCH08.md)两项来源核查。四份[PAISHU 选题库复核](PHASE7_TOPIC_LIBRARY_FOUR_ID_REVIEW__20260925.md)只有迁移正文保真证据，未获逐条事实及品牌口径核验；两份[美世 Batch 09](phase7-health-source-reconciliation/MERCER_TWO_REPORT_SOURCE_SEARCH_BATCH09.md)仅第一方新闻稿的狭义历史事实可归因引用，旧同版 PDF 仍缺失。三份[贝恩／中信 Batch 10](phase7-health-source-reconciliation/BAIN_CITIC_SOURCE_SEARCH_BATCH10.md)找到发布方托管的三个 PDF 候选，实际页数和 SHA-256 已实算，但均不同于历史声明指纹，且外部处理权利、旧版对应关系或完整页级内容尚未闭合；因此没有登记为新 SOURCE，也没有切换正式知识版本。

其中中信／富达候选又完成了[Batch 11 页级结构对照](phase7-health-source-reconciliation/CITIC_2024_PAGE_RECONCILIATION_BATCH11.md)：官方 102 页与旧转写 103 页建立一页插入偏移映射；101 页的文字对应仅支持定位，93 页存在原生抽取替代字符，18 页做过视觉抽查，余 84 页未逐页人工语义验收。已冻结 local-only 新 SOURCE 与同 ID v1.1 `review` 摘要的候选路径、指纹和排除项，**未执行登记或版本切换**。

同一批贝恩两个 ID 又完成了[Batch 12 双 PDF 版次对照](phase7-health-source-reconciliation/BAIN_2023_VERSION_RECONCILIATION_BATCH12.md)：官网 A/B 均为 27 页，26 页的文本和 72 dpi 页面像素一致，唯独文件第 6 页／印刷页 4 的图 1 改动了四档人群的资产规模和占比。两个历史转写的图 1 均对应 A 的数字，但两个历史 PDF 声明指纹既不等于 A 也不等于 B；官网没有明示 A/B 更正或替代关系。该差异是实质性版本冲突，不能合并数字或按文件时间指定权威版；两个 ID 仍为 `review`，新增核查不增加上段 11 个互不重复 ID 的数量。

另两份尚未单项处理的 2024 健康消费知识完成[Batch 13 来源核查](phase7-health-source-reconciliation/HEALTH_CONSUMER_TWO_REPORT_SOURCE_SEARCH_BATCH13.md)：魔镜洞察官网托管的 FBIC 演讲 PDF 为 34 页、实算指纹不同于历史声明，只能作为新来源候选；哈药／益普索同题第一方完整 PDF 在本次所查范围未检出，旧转写封面还有未经书面同意不得披露或复制的明示限制。两项均 `review/hold`、local-only；不把可下载或第三方转载当作外部处理许可。

本次独立复算全库 Markdown-first 仍为 80 资产、853 来源、767 正式 MD、320 索引、0 错误；在线 G10 仍为 0 Finding、活动发布清单与 enabled 80/80 一致。**这些结构与投影对账不代表 658 份 review 已完成内容核验。**已登记 SOURCE、正式知识、四索引、访问级别、Provider、数据库和向量均未因上述批次改变。

## 2026-09-25 增量核查记录（15:03，续上述快照）

新增的[魔镜 2024 Batch 14 页级对照](phase7-health-source-reconciliation/MOJING_2024_PAGE_RECONCILIATION_BATCH14.md)确认第一方 PDF 为 34 页、实算 SHA-256 `e0da56806905c9911529d6bc3c0df73287f310ce184a3154468c0b5ec86df401`，与历史声明指纹不同；34 页的页序可对应，25 页标准化原生文字完全一致，另 9 页有差异，实际视觉抽查 10 页、余 24 页未人工视觉验收。历史第 10 页含第一方 PDF 不见的第三方下载站戳，第 14 页图表标签也需回源复核。该 ID 已计入上段 11 个，不重复加数；local-only 新来源候选编号为 `SRC-20260925-003-01`，**并未登记、切换版本、激活或发布**。

新增[第三方下载站水印 Batch 15](phase7-health-source-reconciliation/THIRD_PARTY_MIRROR_WATERMARK_BATCH15.md)逐项核查另外 5 个此前未单项处理的 review ID。各自当前正式知识及已登记的历史 SOURCE 转写均在第 10 页含 `sgpjbg.com` 下载戳；历史 PDF 原件均缺失，水印不能证明有独立广告插页，也不能充当第一方来源或授权。至此本日前台这组增量单项核查为 **16 个互不重复的 review ID**（原 11 个加本批 5 个），均未因此激活。前述益普索 Batch 08 仍单列，不重复混入此数。

[第三方痕迹安全门](phase7-health-source-reconciliation/THIRD_PARTY_INSERT_GATE.md)已在 Markdown-first 校验器中分开计数：原四种资料社群 marker 命中 **74** 份 review，新识别的同一报告页单行下载戳命中 **8** 份 review，交集 **1** 份、仅新水印 **7** 份；因此两数不可相加作为互斥事件。`active` 知识若带该下载戳会报独立错误；普通来源 URL 不报错。覆盖范围仅为已知文本形态，换行、图片或其他站点仍需人工核查。聚焦测试 16/16 通过；全库校验仍为 80 资产、853 来源、767 正式 MD、320 索引、0 错误。以上不改变 763 个当前知识身份、93/658/12 状态、已登记 SOURCE、正式知识正文、四索引或既有 80 份向量。

## 2026-09-25 增量核查记录（15:12，继续同一 ID）

[魔镜 2023 Batch 16 第一方对照](phase7-health-source-reconciliation/MOJING_2023_SOURCE_RECONCILIATION_BATCH16.md)接续 Batch 15 已计入的 `KB-71-HEALTH-REPORT-AF8B905F4891`，不增加上述 **16 个互不重复 ID**。官网同题 PDF 实算 3,181,783 字节、37 页、SHA-256 `9f35fce5151f47abb0ab1e04bd4996483d9ea4d51f10388426abfe35df4a51de`；旧历史 PDF 声明为 36 页且指纹不同，原件仍缺失。旧转写的 36 页可与官网前 36 页按页定位，31 页原生文本去空白后相同，5 页有水印或图表标签差异；官网第 37 页为品牌封底，旧转写没有保留。旧第 10 页的第三方下载戳不见于官网 PDF 的文本或该页实渲染图。官网第 36 页有未经允许不得复制传播的版权声明，因此**不能据公开下载推定新 PDF 的入库复制、对外发布或外部 Provider 处理权利**；该项仍 `review/hold`，没有登记新 SOURCE、切换知识版本、变更访问级别或写向量。本批只读复验 Markdown 校验 0 错、在线 G10 0 Finding、已发布 80/80 对账一致。

## 2026-09-25 增量核查记录（15:30，其他 review 的结构分流）

[Batch 17 非健康报告类 99 份来源分流](REVIEW_OTHER_99_SOURCE_TRIAGE_BATCH17.md)检查的是**来源可追踪性**，不是前述 16 份单项事实/适用性核验，也不把 99 份计为已激活或已关闭。99/99 当前正式知识、99/99 主 `source_ref` 和 223/223 去重关联来源均在本地、真实 SHA 与登记一致；其中主引用是二进制源载体 8、实质内容 Markdown 但原生性待判 23、引用/manifest 64、结构化派生数据 4。已选 7 个有界离线源文对照候选，全部仍是 `review`。另发现本批涉及 6 个资产、25 个 ID、179 次来源关联的本地 SOURCE_INDEX 反查栏为占位文本；**全库**是 7 份本地索引、701 行占位，不能把 179 误作全库数量。两级索引的路径、来源编号及指纹在本批所查来源上仍一致，故这是反向知识关系的粒度缺口，不是文件缺失或 SHA 冲突。现阶段不猜填、不改索引；后续须按知识 frontmatter 的 `source_ids` 生成精确回填映射并单独验收。

## 2026-09-25 增量核查记录（15:37，一份离线截图源文）

[Batch 18 获客文案框架截图保真核查](ACQUISITION_COPY_SCREENSHOT_FIDELITY_BATCH18.md)对 `KB-21-ACQUISITION-COPY-SCRIPT-FRAMEWORK-METHODOLOGY-D866ED24FCE1` 的两张登记 PNG 复算指纹并目视对照。截图支持“四层画布、五步说服链、A/B/C 内容策略”的结构，但正式知识中的七级心理迁移、完整十二拍和最小承接链等是整理扩展，不能冒充截图逐字证据。底层画布完整性、作者与再使用权、当前业务适用性仍不明；该项继续 `review/hold`、`last_verified_at=null`，未切换版本、激活或入向量。这是上段 99 份中的**一份深入核查**，与健康报告 16 份不重叠；99 份的来源完整性统计不能被理解为 99 份事实均已核验。

## 2026-09-25 增量核查记录（15:47，来源反向链接计划）

[Batch 19 本地 SOURCE_INDEX 反向链接修复计划](SOURCE_INDEX_REVERSE_LINK_REPAIR_PLAN__20260925.md)已按 7 份索引的真字节前态和所属资产全部正式知识（含历史版）计算 701 行占位关系：644 行只对应一个稳定知识 ID，28 行对应明确的多个 ID，29 行没有正式知识对应；有对应的 672 行里，671 行关联当前版本、1 行仅关联历史 v1.0。计划只将 671 行确定的当前关系列为后续可精确回填候选；29 行无对应与 1 行历史专属继续 hold，不能按文件名猜填或把历史来源说成当前来源。**本次没有修改 7 份 SOURCE_INDEX；701 行占位仍在。**Markdown 验证 0 错和在线 G10 0 Finding 只说明现行结构/投影未漂移，不表示此反向关系缺口已修复。

## 2026-09-25 增量执行记录（16:10，本地 A1 反向链接修复）

PAISHU 最新连续执行授权下，[Batch 19 执行收据](SOURCE_INDEX_REVERSE_LINK_REPAIR_RECEIPT__20260925.md)已将上述**七份本地 SOURCE_INDEX 中 671 个可确定的当前知识反向链接**机械回填。写前绑定计划现时指纹、七目标/二十一参考索引及全部正式 MD 集合摘要；在仓库外建立七份逐字节校验的临时可恢复备份。写后主线程独立逐行比对，证明只改变 671 个 `linked_knowledge_ids` 单元格，并与当前正式 MD 的 `source_ids` 反向关系 671/671 一致。29 个无正式知识对应及 1 个仅历史版本对应的占位保持不变；其余 6 条原非占位行保持不变。**现余 2 份本地索引共 30 行待判占位**，不是 701 行全修。未改 SOURCE 原件、正式 KB 正文、其他三索引、全局四索引、访问级别、数据库或向量；回退 0 次。最终全库 Markdown-first 0 错、在线 G10 0 Finding、活动向量 80/80 对账一致。此索引修复不使 658 份 review 自动获得内容、权利或现时适用性核验。

## 2026-09-25 增量执行记录（16:44，客户素材检索卡片安全修订）

[Batch 20 DOCX 保真核查](CLIENT_MATERIALS_DOCX_FIDELITY_BATCH20.md)确认四卡主要依据修订版 DOCX，而旧正式卡片外层 `review`、内层 `active` 与主 `source_ref` 指原始版形成误导。按[Batch 21 精确计划](CLIENT_MATERIALS_RAG_REVIEW_REVISION_PLAN__20260925.md)完成[本地 A1 执行收据](CLIENT_MATERIALS_RAG_REVIEW_REVISION_RECEIPT__20260925.md)：同一 `knowledge_id` 新增[ v1.1 待复核 Markdown](../../20-资产层/25-模板与组件/client-materials-intake/10_知识文档_KB/rag-cards-21df67f3f845__20260925.md)，四卡问法、同义问法、答案 12 个字段逐字保留；仅把卡内状态改为 `review`、主来源改为修订版 DOCX 并标清表格位置。旧 v1.0 和三份 SOURCE 原字节不变；资产与全局当前/版本索引、资产标签索引和知识根旧版精确排除规则已同步。新版本仍 `review/pending_review/internal`、`last_verified_at=null`，未激活或写向量。全库为 763 当前 ID、768 正式 MD、853 来源，Markdown 校验 0 错，在线 G10 0 Finding、活动 80/80；回退 0 次。

**旧全库分流台账 `FULL_CORPUS_DISPOSITION_LEDGER__20260925.json/.md` 现在仅为 04:57 历史快照，不得作为下一批写入前态。**该台账记录本 ID 的旧 `__20260917.md` 路径、旧 SHA 和原始版 DOCX 来源；当前路径为 `.../rag-cards-21df67f3f845__20260925.md`，当前真 SHA-256 `e9fc4e896b6a45dca776780dfa93bf3efa2b6572ec318130b52f092024a2c80b`，主来源为 `SRC-20260917-001-01` 修订版 DOCX。后续任何批次先读当前四索引和 `catalog.json` 重新冻结前态；旧台账只用于对照历史分类，或另行确定性重建新的全库台账。其他 762 个当前 ID 的目录记录与本次修订前一致。

## 2026-09-25 增量执行记录（17:00，全库处置台账 r02）

[Batch 22 确定性刷新器](../../../scripts/refresh_full_corpus_disposition_ledger.py)和[12 项聚焦测试](../../../tests/test_refresh_full_corpus_disposition_ledger.py)已落盘；新 [`r02` JSON](FULL_CORPUS_DISPOSITION_LEDGER__r02__20260925.json)及[说明](FULL_CORPUS_DISPOSITION_LEDGER__r02__20260925.md)保留 763 个当前 ID 与原分类，只更新客户素材卡这一 ID 的当前路径、实算 SHA 和主来源，其余 762 条记录不变。旧台账字节保留。脚本对多 ID、状态/密级变化、目标换来源、未登记来源、非目标记录变化、旧摘要篡改及双文件半成品均有拒绝或精确清理测试；12/12 通过。主线程用固定生成时间 `--verify-existing` 重算，r02 JSON/MD 与现有文件逐字节一致，规范摘要 `sha256:2ae10000312274aaeac85ba4e2402a2472cd21e63b613cebd79dd686278f8243`，输入指纹无漂移。**r02 是当前导航与分流证据，不替代每次执行前的精确目标前态、来源权利和负责人适用性核验。**

## 2026-09-25 增量执行记录（17:24，电商提示词主来源纠偏）

[Batch23 两 DOCX 核查](VIDEO_PROMPT_TWO_DOCX_FIDELITY_BATCH23.md)确认电商知识正文主要对应电商 DOCX，而 v1.0 外层主 `source_ref` 误指短剧 DOCX。按[Batch24 精确计划](ECOMMERCE_VIDEO_PROMPT_SOURCE_REF_REVISION_PLAN__20260925.md)完成[执行收据](ECOMMERCE_VIDEO_PROMPT_SOURCE_REF_REVISION_RECEIPT__20260925.md)：同一稳定 ID 新增[电商提示词 v1.1 待复核 Markdown](../../60-AI能力层/61-提示词资产/aigc-video-prompt-templates/10_知识文档_KB/ecommerce-ai-video-prompt-template-d28f81edec4a__20260925.md)，主来源指向已登记的 `SRC-20260917-001-02` 电商 DOCX；新旧 `Core knowledge` 逐字节相同。旧电商版、短剧知识、三份 SOURCE 均不改；资产与全局当前/版本索引、资产标签索引及根 marker 的旧版精确排除已同步。新版本仍 `review/pending_review/internal`、`last_verified_at=null`，没有确认模型规格/效果/权利，也未进向量。当前 763 ID、769 正式 MD、853 来源，Markdown 0 错、G10 0 Finding、活动 80/80；回退 0 次。

**`r02` 台账现在仅是 Batch24 前的历史快照，不得用于电商 ID 下一次写入前态。**它的旧路径 `.../ecommerce-ai-video-prompt-template-d28f81edec4a__20260917.md`、旧 SHA `sha256:ebe13cc5d7c22b624d2b026e4e5096439e947ecb8d62301c8b574505f0158fd2` 和短剧 DOCX 主来源已被受控版本切换替代。当前路径为 `.../ecommerce-ai-video-prompt-template-d28f81edec4a__20260925.md`，真 SHA-256 `e7223f29df3a1d522789af292139198615f34c298be7c6a843c83e3adc7fd73c`，主来源为电商 DOCX `SRC-20260917-001-02`；其余 762 个当前记录未变。下一步用确定性刷新器生成 r03 新快照，执行前仍先读当前四索引与目录重算。

## 2026-09-25 增量执行记录（17:31，全库处置台账 r03）

[刷新器](../../../scripts/refresh_full_corpus_disposition_ledger.py)已改为按文件名要求连续修订与同一业务日期，拒绝跳号、多目标和状态/密级/来源漂移；聚焦测试 **15/15** 通过。新 [`r03` JSON](FULL_CORPUS_DISPOSITION_LEDGER__r03__20260925.json)及[说明](FULL_CORPUS_DISPOSITION_LEDGER__r03__20260925.md)由 r02 确定性派生并保留旧版原字节：763 个当前 ID 中仅电商提示词 ID 的路径、真 SHA 和主来源更新，其他 762 条及分类汇总不变。主线程用固定生成时间 `--verify-existing` 逐字节复算 r03，规范摘要 `sha256:592fe97ce45166c592d0e0098a9ce980356a09505f1f6bdf6bc127f0539d2126`；七项输入文件指纹均与当前字节一致。r03 可作为当前分流导航，但每次执行仍从正式四索引与实际文件重新冻结目标前态，不能把派生台账当授权或内容有效性证明。

## 2026-09-25 增量核查记录（18:18，AI 变现两份待复核知识）

[Batch26 ZIP/PDF 双 ID 核查](AI_MONETIZATION_ZIP_PDF_TWO_ID_REVIEW_BATCH26.md)仅覆盖同资产此前未单项处理的 RAG 问答卡和质量报告；已有 Phase 7 专项的术语表不重复计数。登记 ZIP 与 35 页 PDF 的真实 SHA-256、25 个 ZIP 成员及资产内 30 条 SOURCE_INDEX 均复核一致；原 PDF 目视 5/35 页、页文本浏览 35/35 页。方法框架与问答可追溯到内部分享原稿，但这不能证明现时商业适用性、真实成交案例、对外权利或 23 张配图逐图一致。质量报告中的旧 `paishu-global-v2`、旧目录和旧 `pass` 是历史快照，不是当前 v4 发布验收。两 ID 维持 `review/pending_review/internal`、`last_verified_at=null`，没有修改正式 KB、SOURCE、四索引或向量。全库 Markdown-first 仍为 80 资产、853 来源、769 正式 MD、320 索引、0 错误；在线 G10 0 Finding、活动 80/80。下一批仅考虑受控同 ID review 新版，须先绑定当前文件及索引指纹。

## 2026-09-25 增量执行记录（18:47，AI 变现两份 review 新版）

按[Batch27 精确计划](AI_MONETIZATION_TWO_ID_REVIEW_REVISION_PLAN__20260925.md)完成[本地 A1 执行收据](AI_MONETIZATION_TWO_ID_REVIEW_REVISION_RECEIPT__20260925.md)，主线程已独立接受：RAG 卡与质量报告各新增一份同 ID v1.1 当前 Markdown，旧版保留。问答卡 12 组问答/同义问法及 Core knowledge 逐字不变，只补 ZIP 原稿行号、PDF 页码和 Q12 证据类型，并将主 `source_ref` 精确指向已登记 ZIP。质量报告把旧 `pass`、旧 `metadata.yml`/`paishu-global-v2` 和两份 Core 内旧 `PAISHU_META` 的时间语义显式隔离为历史记录。两份仍 `review/pending_review/internal`、`last_verified_at=null`，不具备自动激活或向量发布条件。

资产与全局当前/版本索引、资产标签索引及知识根旧版精确排除已同步；全局目录仅两 ID 有预期路径/主来源变化，其余 761 当前记录、sources/tags 未变。两级 SOURCE_INDEX、853 份原件、旧 MD 和活动向量均未改。现有 763 当前 ID、771 正式 MD，Markdown-first 0 错；在线 G10 0 Finding、80/80 活动投影对账；回退 0 次。r03 的这两条现为旧版快照，下一步按真实当前目录刷新新的全库处置台账，不能直接复用 r03 两条旧 SHA 作为新批次前态。

## 2026-09-25 增量执行记录（19:07，全库处置台账 r04）

按[Batch28 双 ID 刷新计划](FULL_CORPUS_DISPOSITION_LEDGER_TWO_ID_REFRESH_PLAN__20260925.md)对[确定性刷新器](../../../scripts/refresh_full_corpus_disposition_ledger.py)及其[聚焦测试](../../../tests/test_refresh_full_corpus_disposition_ledger.py)作最小本地 A1 扩展，在 r03 原字节不变的前提下**直接生成一份** [`r04` JSON](FULL_CORPUS_DISPOSITION_LEDGER__r04__20260925.json)与[说明](FULL_CORPUS_DISPOSITION_LEDGER__r04__20260925.md)，不制造虚假的单 ID 中间快照。两个指定 ID 的当前路径/真 SHA、且仅 RAG 卡的主来源发生变化；其余 761 条完整记录、类别与风险汇总不变。r04 规范摘要 `sha256:c7f0ff717a53c36f00979e8a09eab19a0828c77c1f5ddbc622c86194308e3a98`，JSON 文件 SHA-256 `565b9aea9a2b9de86b83db9dd2f055711c49422dad0f250be032a709a3c026c9`。主线程用固定生成时间 `--verify-existing` 独立逐字复算，聚焦测试 26/26 通过，原 r02/r03 单 ID Markdown 仍逐字兼容；全库 Markdown-first 771 MD/0 错、在线 G10 0 Finding/80/80。只改脚本、测试及全新 r04 双文件，未改正式知识、SOURCE、四索引、旧台账、向量或访问级别；回退 0 次，仓库外精确备份保留。r04 是导航证据，不使两份 `review` 获得现时适用性、权利或商业效果签字。

## 2026-09-25 增量核查记录（19:22，WAIC 两份知识来源归因）

[Batch29 双 ID 来源核验](WAIC_2026_INDEX_INDUSTRY_CARDS_SOURCE_REVIEW_BATCH29.md)只针对 WAIC 2026 的“知识库索引”和八张“行业与场景卡片”，不复用相邻趋势图知识的结论。已登记第三方整理 PDF 真 SHA 与 SOURCE_INDEX 相同、实际 230 页；230/230 页仅做机械文本定位，9/230 页作真实视觉抽查，PDF 文件页序与印刷页码分列。WAIC 主办方页面和主席声明只证明大会身份及宽泛议题；生数科技一方页面只能窄证一位讲者的演讲归因。八卡中的医疗效果、招聘十年趋势、“未来入口不是 App”、Robotaxi 盈利与总体“大会共同叙事”均未获足以激活的独立证据或权利许可。两 ID 维持 `review/pending_review/internal`、`source_date=null`、`last_verified_at=null`；未改 SOURCE、正式知识、四索引、活动向量或访问级别。Markdown-first 771 MD/0 错、在线 G10 0 Finding/80/80；临时渲染目录已精确清理。

## 2026-09-25 增量执行记录（19:40，WAIC 两份 review 新版）

依据[Batch30 精确计划](WAIC_2026_TWO_ID_REVIEW_REVISION_PLAN__20260925.md)与[已接受执行收据](WAIC_2026_TWO_ID_REVIEW_REVISION_RECEIPT__20260925.md)，WAIC 索引和行业卡片各新增同 ID v1.1 待复核 Markdown，旧版/原 PDF 字节保留。新版给五个术语及八卡标 PDF 文件页序、汇编署名、讲者/企业主张与 PAISHU 综合/预测的界线；总体“共同叙事”降为所核样本内判断，C02 投资、C05 App 入口、C06 医疗效果、C07 十年招聘预测明确 hold。两 ID 仍 `review/pending_review/internal`、`source_date=null`、`last_verified_at=null`，不激活、不向量发布或对外转载。资产/全局当前与版本索引、资产标签索引、根 marker 旧版精确排除已同步；catalog 763 当前 ID 仅这两条路径变化，其他 761 条与 sources/tags 不变。全库 773 正式 MD、0 错；在线 G10 0 Finding、活动 80 份无缺失；回退 0 次。r04 的两条 WAIC 路径/SHA 已是历史前态，下一步只需派生新 r05，不覆盖 r04。

## 2026-09-25 增量执行记录（19:55，全库处置台账 r05）

按[Batch31 精确计划](WAIC_2026_TWO_ID_R05_LEDGER_REFRESH_PLAN__20260925.md)，在刷新器中增加仅适用于 WAIC 两 ID/r04 真摘要的冻结双目标门，保留原 Batch28 与单 ID 历史路径；生成一对新 [`r05` JSON](FULL_CORPUS_DISPOSITION_LEDGER__r05__20260925.json)和[说明](FULL_CORPUS_DISPOSITION_LEDGER__r05__20260925.md)，旧 r04 及更早快照不改。主线程用固定生成时间 `--verify-existing` 独立逐字复算：763 个当前 ID 仅两份 WAIC 知识的路径/真 SHA 变化，其他 761 条、source_ref、source_ids、类别、状态、密级、风险汇总保持。r05 规范摘要 `sha256:40870b78195f535446010f7961206198490ad273f7794e8daed03438306ad30a`，JSON 真 SHA-256 `14361893a76bc66ff35e1c02376dff067b2efd978b37e7e82db0e629a37a4c4e`；32/32 聚焦测试及 r02/r03/r04 历史 Markdown 字节兼容通过。全库 Markdown-first 773 MD/0 错、在线 G10 0 Finding/80 清单无缺失；只改刷新脚本/测试及全新 r05 双文件，未改正式知识、SOURCE、四索引、向量或 Provider；回退 0 次，仓库外精确备份保留。台账续接不激活这两份 review，也不证明第三方汇编权利。

## 2026-09-25 增量核查与执行记录（20:22，商业方法论三份 / 企业决策一份新版）

[Batch32 三 ID 来源审查](BUSINESS_METHODS_THREE_ID_SOURCE_REVIEW_BATCH32__20260925.md)对此前未单项核过的 3 份 `review_other/internal` 方法论知识核实了登记原件真 SHA 与 SOURCE_INDEX：3/3 一致；美国能源部与微软一方网页仅窄证文中的个别历史数字、企业使命，不足以使整篇、理论归属、案例因果或转载权利获得签字。另两份“商业的本质”“第一性原理”保持 `review`，无日期或有效性猜填。

企业决策知识源文第 5 行明示 `2025-10-30`，而原正式知识及 SOURCE_INDEX 日期为 `null`；按[Batch33 精确计划](AI_DECISION_SOURCE_DATE_V11_PLAN__20260925.md)及[已验收收据](AI_DECISION_SOURCE_DATE_V11_RECEIPT__20260925.md)新增同 ID v1.1 当前待复核 MD，补录原件日期，旧 v1.0、SOURCE 及核心知识字节保留。资产/全局四索引与目录精确同步，根 marker 仅排除旧版本运行扫描。现时 763 个当前 ID 不变，正式 MD 774；Markdown-first 0 错，在线 G10 0 Finding、80/80 活动投影一致；回退 0 次。该项仍 `review/pending_review/internal`、`last_verified_at=null`，未激活、未发向量或外部 Provider。

r05 的本 ID 路径/SHA 已过时，刷新 r06 前不得把 r05 全部记录称“当前”；其他 762 个当前知识记录未变。下一批以 Batch33 收据及现时目录冻结前态，继续处理待复核来源、权利与适用性缺口，而非沿用旧快照自动激活。

## 2026-09-25 增量执行记录（20:30，全库处置台账 r06）

按 [Batch34 精确计划](AI_DECISION_R06_LEDGER_REFRESH_PLAN__20260925.md)及[执行收据](AI_DECISION_R06_LEDGER_REFRESH_RECEIPT__20260925.md)，刷新器只为 r05 真 digest 和企业决策单 ID 开启已冻结的 SOURCE_INDEX 日期变化门；其余历史路径保持原门。新 [`r06` JSON](FULL_CORPUS_DISPOSITION_LEDGER__r06__20260925.json)及[说明](FULL_CORPUS_DISPOSITION_LEDGER__r06__20260925.md)经 dry-run、apply、`--verify-existing` 逐字复算，只有该 ID 的当前路径/真 SHA 切换，其余 762 条记录未变；旧 r05 原字节保留。r06 规范摘要 `sha256:8b3163bbbd29d44aac693f34fd4156e421a2bec959ae3ecc74f21c059284a450`，JSON 真 SHA `15bd9fee2c28a32235b242efb4a07a71c0d5024c0c00499c6a6c00fe198c3629`。聚焦测试 36/36 通过，含历史 r02–r05 Markdown 逐字兼容。本次仅改刷新脚本、测试并新建 r06 双文件和治理收据，不动知识、SOURCE、四索引、向量、Provider、Portable、Live 或 Current；该 ID 仍 `review`，不因台账刷新而激活。

## 2026-09-25 增量核查与执行记录（22:42，三份自媒体工作流 / r07）

[Batch35 三 ID 来源核验](AI_SELF_MEDIA_THREE_ID_ZIP_LINEAGE_REVIEW_BATCH35__20260925.md)确认 4 个已登记 Feishu 导出 ZIP 完整，ZIP 中 4 份 MD、15 张 PNG 与已登记 SOURCE 副本 **19/19 真字节一致**；三份正式 Core 与旧编纂 KB 除边界空白外一致。这是本地复制血缘，不证明原作者、版权/肖像授权或现时有效性。三份旧 Core 混入遗留 `source_status: active`，另各有一处旧路径断链；医疗科普内容仍需逐项专业与发布场景核查，[市场监管总局等三部门《医疗广告认定指南》](https://www.samr.gov.cn/zt/ndzt/2025n/ggf/zyfb/art/2025/art_8daf3ed052d749fcbee6eb3909b29e10.html)仅作为外部治理边界，不等于本模板已违法或已合规。

依据 [Batch36 冻结计划](AI_SELF_MEDIA_THREE_ID_REVIEW_REVISION_PLAN__20260925.md)及[执行收据](AI_SELF_MEDIA_THREE_ID_REVIEW_REVISION_RECEIPT__20260925.md)，三份同 ID v1.1 当前 Markdown 已切换；旧 SOURCE/旧 v1.0 原字节保留，模板主体不变，仅剥离内层历史 YAML、修复三处断链与治理说明，并将四 ZIP source_id 加入相应知识及本地 SOURCE_INDEX 双向关联。已回填来源行 671→675、占位 30→26；其余五份同资产的旧断链还未处理。正式 MD 774→777，Markdown-first 0 错、G10 0 Finding/80 活动投影一致；三份仍 `review/pending_review/internal`、`source_date=null`、`last_verified_at=null`，没有向量写入。

按 [Batch37 精确计划](AI_SELF_MEDIA_R07_LEDGER_REFRESH_PLAN__20260925.md)和[收据](AI_SELF_MEDIA_R07_LEDGER_REFRESH_RECEIPT__20260925.md)，新 [`r07` JSON](FULL_CORPUS_DISPOSITION_LEDGER__r07__20260925.json)及[说明](FULL_CORPUS_DISPOSITION_LEDGER__r07__20260925.md)已 dry-run、apply、`--verify-existing` 逐字复算，仅三目标 current 路径/SHA/ZIP source_ids 变化，其他 760 条不变；r06 原字节保留。r07 规范摘要 `sha256:e330ad8a83e9dc233b1c0c55d32c03f75284da97f0ab527b99225a95dad61143`，JSON 真 SHA `0becf737a90d0ba2742c20ae82285b22ab1e7bc3866d094b861ca64c093d7207`；41/41 聚焦测试通过，含 r02–r07 历史 Markdown 逐字兼容。刷新派生导航不使三份 review 获得激活或外部处理权利。

## 2026-09-25 增量核查与执行记录（23:31，五份自媒体工作流 / r08）

[Batch38 五 ID 来源核验](AI_SELF_MEDIA_FIVE_ID_ZIP_LINEAGE_REVIEW_BATCH38__20260925.md)对余下五个 Feishu 导出 ZIP 和 66 个成员逐真字节核查：5/5 容器完整、66/66 成员与登记 SOURCE 副本一致；但这只证明本地血缘，不证明作者、再用权利或平台现时适用性。两份知识的主 `source_ref` 误指 PNG，五份都有旧 `current-sources.md` 断链和 Core 内遗留 `active` YAML。五项始终保持 `review/hold`，没有凭文本相似或 ZIP 一致性激活。

依据 [Batch38 冻结计划](AI_SELF_MEDIA_FIVE_ID_REVIEW_REVISION_PLAN__20260925.md)与[执行收据](AI_SELF_MEDIA_FIVE_ID_REVIEW_REVISION_RECEIPT__20260925.md)，五份同 ID v1.1 当前 Markdown 已新增并同步资产四索引、全局 KI/VI/catalog 和根 marker。旧 v1.0、五 ZIP 及全部 SOURCE 原字节保留；两处主引用修正为已登记原 MD，五 ZIP source_id 已与正式知识双向关联，断链和历史状态说明已修正。当前 SOURCE_INDEX 精确回填 680 行，剩余 21 行均在健康报告资产中继续 hold；正式 MD 777→782，Markdown-first 0 error、在线 G10 0 Finding、向量 80/80 一致。五项均仍 `review/pending_review/internal`、`source_date=null`、`last_verified_at=null`，未向 Provider 或向量发布。

按 [r08 精确计划](AI_SELF_MEDIA_R08_LEDGER_REFRESH_PLAN__20260925.md)新建 [`r08` JSON](FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json)及[说明](FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.md)：dry-run、apply、`--verify-existing` 均只显示五个目标的路径/真 SHA/ZIP 来源及两处主引用变化，其他 758 个当前 ID 与 853 个来源对象不变。r08 规范摘要 `sha256:f9f06dd30c4d335bc42df522e416c2fdcc7dcb0a6369d428bac7b1f92131d22a`，JSON 真 SHA `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；刷新器聚焦测试 41/41 通过。r07 原字节保留，r08 仅为现时导航，不授予复核、激活或外部处理权利。

## 2026-09-25 增量核查记录（23:36，一份自媒体风格研究知识）

[Batch39 一 ID 来源与权利边界核查](SELF_MEDIA_STYLE_SOURCE_AND_RIGHTS_REVIEW_BATCH39__20260925.md)实算登记 Markdown 原件 SHA 与 SOURCE_INDEX 一致，遗留 `source/`、`kb/` 与登记原件同字节，现行正式 Core 去首尾空白后亦与原件一致。原件只明示创建年份 2025，未给月日；其“研究用途”和“公开内容”自述不等于七名具名作者授权。源文同时包含以作者身份/笔名写作和“100%原文感觉”等提示词，旧治理说明明确不代表作者授权 AI 模仿或商业使用；资产 README 的旧 `not_authorized` 与正式 current review 版本存在语义混用。此 ID 保持 `review/hold`、`source_date=null`、`last_verified_at=null`，不更改正式文档、来源、四索引或活动向量；此批不重复计算至前述 5 ID 修订，也不使剩余 658 review 数量减少。

## 本轮授权的执行解释

PAISHU 允许联网取得新版报告、以新版为当前事实依据，并推进全库治理与发布。为避免“覆盖旧同版内容”破坏可追溯性，本任务把覆盖落实为**新版正式 Markdown 成为同一适用范围的当前版本**，在版本索引中显式替代旧知识版本；已登记的 `00_知识源文件_SOURCE` 原件及其历史指纹不原地覆盖、改名或删除。新版报告若改变统计期、人群、地区或论题，不强塞进旧 `knowledge_id`，而以新适用范围登记并与历史报告建立关系。单纯同题、同页数、文本相似或官网现存 PDF 不能证明历史原件字节等价。

本授权不自动证明第三方报告的再发布/外部模型处理权利，也不自动改变 `confidential` 或 `restricted` 的访问级别。正式知识进入向量前须冻结精确 external_id、内容版本/哈希、collection、Provider、允许的访问级别和备份/验收；目标或权限有漂移时停止该发布项，但继续不受影响的本地治理。

## 闭环定义与批次顺序

1. 每个当前 `knowledge_id` 获得可复核的结论：已核验并可激活、历史证据保留待复核、明确重复关系、或有正式证据支持的弃用。待复核可以是诚实的终态处置，不能伪装成已验证或已失效。
2. 每个新版报告单独登记原文件名、来源编号和实算 SHA-256；对应正式 UTF-8 Markdown 有事实范围、来源定位、冲突/缺口、权利与复核记录，四索引和全局目录同步。
3. 只发布合格 `internal` 当前知识；`confidential/restricted`、第三方插页、来源不明或使用权未判定者保持本地隔离。写入前备份并验证，写入后按正式 external_id 清单全量对账、G10 零 Finding、exact/hybrid/semantic 检索验收。
4. 首批友邦 2021 蓝皮书已完成官网 PDF 新 SOURCE 登记 `SRC-20260925-001-01`（42 页，实算 SHA-256 `8e122d7b2fa08736609e6f58f3c4f0c4aa5b35549c7e85272e1e870c94d71b18`）和 42 页 OCR/视觉质量矩阵。只采用经原页核对的有限主张，将清洁 ID `KB-71-HEALTH-REPORT-047A28960710` 切换到 2026-09-25 的 v1.1 历史调查知识摘要；旧 v1.0 仍在 VERSION_INDEX，含插页的 C9 ID 保持 review。摘要也仍是 `review/pending_review`、`last_verified_at=null`，未激活或写向量。详见该资产 `20_治理索引_GOVERNANCE/AIA_2021_SUMMARY_V11_CUTOVER_RECEIPT__20260925.md`。根 marker 仅精确排除旧 v1.0 的运行元数据扫描，不删除版本证据。
5. 此后分别推进健康报告来源批次、非健康 review 批次、权限冲突纠偏和符合条件的增量发布。每批把本表的数量重新计算，并记录未执行项的真实原因，不用“全库已发布”概括隔离知识。

## 新报告线索：不能跨适用范围顶替

[友邦官网 2025-12-11 发布页](https://www.aia.com.cn/zh-cn/aia/media/news/2025/20251211)介绍其与中央财经大学联合发布的《新时代中国养老金融高质量发展的突破路径白皮书》。该主题面向养老金融体系与突破路径，不是 2021 年大中城市中产人群养老风险调查的同版更新。页面“下载 PDF”实际得到 2 页 PDF（SHA-256 `6ddadf550f8d1c5b74212d877e6d4c46a8d93d467d2a427bb485092da9a6c98c`），是发布材料而非已核到的白皮书全文。本次仅记为独立新主题的后续寻源线索，不拿它覆盖 2021 报告正文或冒充完整报告。

<!-- PAISHU_META updated_at=2026-09-25T23:36:00+08:00 last_verified_at=2026-09-25T23:36:00+08:00 authority_scope=project source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->

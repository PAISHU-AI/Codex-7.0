# 健康行业报告 559 份正式 Markdown 格式与时效模式只读审计

- 审计日：2026-09-26（Asia/Shanghai）。
- 范围权威：`FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json`，文件实算 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。
- 精确选择：`records[]` 中 `status=review` 且 `disposition` 为 `review_health_pdf_missing`（533）、`review_health_nonpdf_missing`（18）、`review_health_pdf_mismatch`（8），共 559 个不同的当前 `knowledge_id`。路径均取其 `current_document_path`，哈希均取其 `current_document_sha256`；基目录是 `knowledge-retrieval/`。
- 方法：扫描输入严格限于上述 559 份当前正式 MD 与 r08，逐份做确定性字节、UTF-8、外层结构、内层转换壳、日期字段和正文关键词检查；另对三类共 18 份分层样本查看开头结构，对特例和异常标记做定向查看。治理标准、知识根说明和资产说明仅用于解释规则。未读取、寻找或恢复历史原始 PDF；来源缺失或错配属于 r08 的独立证据处置，不计入本报告的 Markdown 格式失败。
- 处置：`review/hold` 保持。本报告是 QA 候选清单，`mutation_authority=false`。

## 一、外层正式格式与内层转换壳分别判定

| 检查 | 全 559 份结果 | 判读 |
| --- | ---: | --- |
| 当前路径存在、正式 MD 实算 SHA 与 r08 相符 | 559/559 | 这是 MD 当前字节一致性，不能代替原件证据。 |
| UTF-8 解码；无 BOM | 559/559 | 未检出解码错误或 BOM。`�` 是已能解码的正文字符，另见 OCR 质量候选。 |
| 顶部 `---` frontmatter 闭合、23 个必需键齐全、schema/status/ID 相符 | 559/559 | 此项只做字段与结构扫描，未把内层旧 YAML 当作外层元数据。 |
| 一个 H1 及六个必需 H2 章节存在 | 559/559 | 章节为 Applicable scope、Core knowledge、Evidence and source mapping、Conflicts, uncertainty, and missing information、Usage boundary、Review record。 |
| `## Core knowledge` 起始的旧 `---` 转换头 | 558/559 | 内层可清理候选；原有 `asset_type: industry_report_conversion`、旧 `status`、旧日期及历史路径是转写证据，不覆盖外层 frontmatter。 |
| `PAISHU_SOURCE_CARD_BEGIN/END` 成对出现 | 540/559 | 仅 PDF 转写主体的来源卡；18 份非 PDF 转写无此卡，另 1 份为已整理摘要。 |
| `## 转换说明` / `## 完整转换文本` | 均为 558/559 | 与旧转换头共现，是重复导航和大段原文保留的整理候选；清理需另行评估证据保留，不能直接删。 |

唯一不带旧转换壳的 `KB-71-HEALTH-REPORT-047A28960710` 是 2026-09-25 的结构化知识摘要，保留正式外层章节；它的格式并未因缺少旧壳失败。此 ID 的正文明确记录历史 OCR 数字误读与定向复核边界，不能把警示句误判为本版正文又发生了一次 OCR 失败。其 `source_date` 仍为 `null`，`status=review`。

## 二、日期与现时适用性候选

| 只读字段或文本模式 | 数量 | 判读 |
| --- | ---: | --- |
| 外层 `source_date: null` | 553 | 如实保留未知；不能从标题、旧 `year` 或转换时的年份候选回填。 |
| 外层 `source_date` 有明确日期 | 6 | 全在 `review_health_pdf_mismatch` 类；日期已登记不等于原件 SHA 错配已解决。 |
| 外层 `last_verified_at: null` 与 `freshness_status: pending_review` | 各 559 | 尚无来源及当前适用性复核的正式通过证据。 |
| 外层 `review_due_at: 2026-09-17`，截至审计日已过 | 559 | 仅表示待复核；`effective_until` 均为 `null`，不能自动标成失效或废止。 |
| 内层 `publication_year_candidates` 非空 | 458 | 转换候选，非审定出版年份；其中可能多年份、年份精度不一。 |
| 内层 `publication_date` 非 `null` | 252 | 有的仅为四位年；不可自动提升为外层完整 `source_date`。 |
| 完整转换文本出现“预计/预期/预测/有望/将于/到/至”邻近 2010—2026 年份 | 194 | 历史预测或目标年复核候选；逐句确认语义、报告日期、对象与是否已过期。 |
| 完整转换文本命中医疗、金融、政策词表 | 344 / 418 / 435 | 分别是医疗、投资金融、监管复核队列候选；词命中不证明存在当前疗效、投资建议或现行法规主张。三组可重叠。 |

完整转换文本的预测和敏感词扫描排除了外层 metadata、旧转换头、来源卡及末尾治理章节；唯一结构化摘要没有 `## 完整转换文本`，不进入这四项正文关键词统计。历史报告中的“预计 2018 年”应按**该报告当时的预测**处理，不因日期已经过去而变成现在事实。医疗疗效、金融投资、政策法规、市场规模和占比数字都须回到可核验来源与适用时间后才可作现时陈述；本次没有逐条事实核验。

## 三、OCR 与转换质量候选

- `### 图片 OCR 文本` 出现在 468 份；该标题表示转写载体，不是错误。单靠标题或 OCR 字样不得计为质量失败。
- 2 份 MD 的正文含 Unicode 替换字符 `�`：`KB-71-HEALTH-REPORT-3FE40F44D1CC`（308 个）与 `KB-71-HEALTH-REPORT-410F13B7A1E0`（3,368 个）。字符数量是只读文本计数，提示编码/识别损失；不等于可恢复字符数、错误事实数或整文不可用。优先逐页人工判读其关键段落，必要时重新取得来源。
- 对 `KB-71-HEALTH-REPORT-0BE5052A9B5F`，粗略扫描曾将 6 处 OCR 段标题后的正文 `# ...` 误认成新 Markdown 标题，从而产生“空 OCR 段”假阳性。已排除此判据，不报告空段缺陷。机器规则必须区分 OCR 原文的 `#` 字符与真实页/章节边界。
- `KB-71-HEALTH-REPORT-047A28960710` 的 OCR 失败词句属于其已写明的历史误读与复核说明；这是风险说明，不是外层格式错误。

## 四、分层样本和可实现规则

分层开头结构抽样共 18 份：`pdf_missing` 5 份（`00AF1CA81040`、`480400226336`、`8CB313BB9B63`、`C3EEA3BE7805`、`FF7D4595A984`）；`nonpdf_missing` 5 份（`06E658DF3FCD`、`3FE40F44D1CC`、`78828578DD37`、`CFE7CCEF31FE`、`FDED17DE62CB`）；`pdf_mismatch` 全 8 份（`4798E4272FF3`、`52E9AECF754E`、`55300EC7432F`、`74E0B9706D57`、`7CA415CC1CD4`、`D2FCDB5630B4`、`DF9B7602C349`、`E6FF4F7B77EF`）。这些均以共同前缀 `KB-71-HEALTH-REPORT-` 表示完整 ID；本报告不复制正文或个人信息。

后续若实现检测器，建议固定下列规则并分别输出 `outer_format_error`、`inner_wrapper_candidate`、`temporal_review_candidate`、`ocr_quality_candidate` 四类，不把任一候选自动改状态：

1. 从指定 r08 JSON 以**状态和三个 disposition 同时过滤**，校验集合恰为 559 个不同 ID；对每个相对路径限定在 `knowledge-retrieval/` 下、无路径逃逸，读取字节并与 r08 `sha256:` 比对，UTF-8 严格解码。
2. 仅文件开头首对 `---` 是正式 frontmatter；校验 23 个必需键、`schema_version=paishu/markdown-knowledge-document-v1`、`status=review`、`knowledge_id` 对 r08、H1 与六个精确 H2。完整 YAML 语义校验应另用受信任 parser 或项目验证器；本轮字段扫描不宣称证明任意 YAML 语法均合法。
3. 在 `## Core knowledge` 到 `## Evidence and source mapping` 的边界内识别起始 `---`、`asset_type: industry_report_conversion`、`PAISHU_SOURCE_CARD_BEGIN/END` 和转换章节。内层 `status`、`publication_date`、`year`、路径及卡片文本只记录遗留壳，永不覆盖外层权威字段。未命中内层壳时先核对是否为摘要型特例。
4. 严格解析外层 ISO 日期；`review_due_at < 审计日` 标记 `pending_review` 候选，只有 `effective_until` 或权威撤销证据才能推导失效。`source_date=null` 原样保留；内层年份与正文标题只入候选队列。
5. 对“历史预测”仅扫描 `## 完整转换文本` 至 `## Evidence and source mapping` 之间，使用年号邻近预测词的正则先召回，再人工判断语义。医疗、金融、政策词表也只触发人工复核。`�` 可作为强 OCR/编码质量信号；“OCR”字样、标题和历史错误说明不能单独确诊失败。

## 五、边界与下一安全动作

机器全量扫描证明这 559 份**当前 MD 的结构与 r08 字节一致**；没有证明原 PDF/非 PDF 原件可取得、原始页图表正确、作者权利完备、历史观点仍适用或引用可对外使用。尤其 533 份 PDF 缺失、18 份非 PDF 缺失、8 份 PDF 哈希错配的证据问题继续依 r08 处置。建议负责人把旧转换壳整理、两份替换字符文档、194 份预测候选和医疗/金融/政策关键词候选导入后续人工分批复核；任何正文清理与日期回填都须先绑定当前 MD SHA、来源契约和独立审核决定。

本轮仅新增此审计报告；正式知识、SOURCE、四索引、根 marker、r08、`status`、`access_tier`、数据库、向量以及 Portable/Live/Current 均未在本子任务中修改。

<!-- PAISHU_META created_at=2026-09-26 updated_at=2026-09-26 last_verified_at=2026-09-26 authority_scope=project-governance-read-only-qa source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->

# 658 份 review Markdown：格式与时效全库审计

- 审计日：`2026-09-26`；负责人：PAISHU；只读输入，`mutation_authority=false`。
- 输入：`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json`；真实 SHA-256：`sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。
- 本 r02 更正旧版同日报告：r08 `records[]` 不承载 `source_date`；旧版所称 8 项 ledger-vs-MD drift 撤销。旧文件保留作审计历史，不应再作为当前结论。
- 逐 ID 完整格式结论、时间结论及下一处置在同名 JSON 的 `records` 658 行；本页只给聚合与缺陷 ID，不复制知识正文。
- 审计不读取已删历史 PDF 或登记 SOURCE，绝不凭格式通过刷新 `last_verified_at`、`source_date`、状态、访问级别或向量。

## 结果

| 指标 | 本轮实算 |
| --- | ---: |
| 当前 review ID | 658 |
| 外层正式 Markdown 格式通过 | 658 |
| 外层格式失败 | 0 |
| 转换壳待精确评估 | 558 |
| 复核日已过（不等于失效） | 658 |
| 正式 source_date 仍为 null | 650 |
| 正式 MD 有显式 source_date | 8 |
| r08 无 source_date 字段（不构成差异） | 658 |
| 无须语义判断即可安全自动改正式知识 | 0 |

### 时间结论与下一处置

| 类别 | 数量 |
| --- | ---: |
| `historical_report_currentness_unverified` | 559 |
| `local_owner_review_body_not_scanned` | 25 |
| `owner_applicability_review_pending` | 21 |
| `present_claims_need_current_review` | 53 |

| 下一处置 | 数量 |
| --- | ---: |
| `bounded_wrapper_cleanup_review` | 558 |
| `confidential_local_owner_review` | 25 |
| `current_claim_owner_review` | 53 |
| `historical_context_owner_review` | 1 |
| `owner_applicability_review` | 21 |

## 格式缺陷与转换残留：两个不同层级

外层失败是 UTF-8、真实 SHA、首层 frontmatter/字段/必需章节等结构错误。Core 内的旧 PDF 转写 frontmatter、来源卡、OCR 页标题及旧 `status` 是转换残留信号，不是外层字段，不能据此改当前状态或判整份 Markdown 格式失败。

| 外层问题 | 数量 |
| --- | ---: |
| 无 | 0 |

| 内层信号 | 数量 |
| --- | ---: |
| `converted_page_transcript` | 558 |
| `embedded_conversion_frontmatter` | 558 |
| `ocr_page_text_present` | 558 |
| `ocr_uncertainty_marker` | 2 |
| `paishu_source_card` | 540 |
| `third_party_insert` | 74 |

### 外层失败 ID

无；本轮不制造格式修复项。

## 时效与使用边界

- 历史健康报告是历史时点材料；其中预测、旧数据或当时政策不自动等于今天事实。本审计只做机器可识别风险分流，未进行逐句真伪或当前适用性核验。
- `review_due_at` 超期只产生待复核；只有明确 `effective_until` 或正式撤销依据才可支持失效结论。
- 正式 `source_date=null` 不由标题、文件名或内文年份自动填充；JSON 内少量结构化日期只作候选线索。r08 本来不承载该字段，来源日期应查正式 MD 与治理 catalog，而非从 r08 缺键推断。
- confidential 25 份只看字节、外层元数据和章节结构，不扫描/输出正文主张；不得送 internal 向量或 Provider。
- 转换壳剥离、OCR 修正、旧 `active` 文字清理、补章节与引用纠偏都需要精确版本/保真/权利判断，本轮 `safe_auto_fix_count=0` 表示本审计不授予自动写正式知识，而非证明全文无瑕疵。
- 既有 `pre-review-diagnostics/diagnostics.json` 未被本轮作为当前事实输入；其旧文档指纹/路径未经逐 ID 新鲜性对账。

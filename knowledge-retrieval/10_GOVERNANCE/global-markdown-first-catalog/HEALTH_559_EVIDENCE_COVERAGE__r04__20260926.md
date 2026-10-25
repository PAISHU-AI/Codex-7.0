# 健康 review 559 项证据覆盖 r04：Next13 增量接收

- 生成：2026-09-26T16:10:22+08:00（Asia/Shanghai）；只新增治理证据。
- 前版 r03 JSON 真 SHA-256 `02df9cfeb7bd1920e14a456adc62052e01499e866987da481df48a0c0e906c2f`；本版 supersedes 前版视图，保留 r03 及旧版原字节。
- 分母 559 个完整 review/internal ID；只更新 Next13 的 13 条，其余 546/546 深度相等。559/559 正式 MD、567/567 登记 SOURCE 关联真 SHA 复算。

## 审计输入和边界

- `health_next13_a`：`HEALTH_NEXT13_A_FIRST_PARTY_AUDIT__20260926.md`，真 SHA-256 `6a33ffb9c5bb0323d00e13cf694cf82c2566b151cae377f1e1e14c567f118355`。
- `health_next13_b`：`HEALTH_NEXT13_B_FIRST_PARTY_AUDIT__20260926.md`，真 SHA-256 `dd99546de290547284abb2e29237ba6a8c6ac1bfa54525f93039fce4a56a70fb`。
- `health_next13_c`：`HEALTH_NEXT13_C_FIRST_PARTY_AUDIT__20260926.md`，真 SHA-256 `6e100d0a9a335e29d655d6db92fa60c3671d49330b3b8b69f1e8c3a2cf793ec0`。
- `health_next13_i`：`HEALTH_NEXT13_INTEGRATED_ACCEPTANCE__20260926.md`，真 SHA-256 `8e91e8b8492e6dc21aafa6e3dfe5649697f79771dd491cb09f66a340f8844a52`。

权利风险已审不等于许可；一方新资料不等于旧 PDF 同字节；代表句核验不等于整文适用。13项继续 `review/internal`，`owner_accepted` 与 `current_applicability_checked` 均未升格。

## 独立字段统计

| 字段 | r03 true/false/null | r04 true/false/null |
| --- | ---: | ---: |
| `format_checked` | 559/0/0 | 559/0/0 |
| `registered_source_sha_checked` | 559/0/0 | 559/0/0 |
| `representative_claim_checked` | 43/0/516 | 49/0/510 |
| `first_party_version_checked` | 9/0/550 | 10/0/549 |
| `original_byte_match` | 0/8/551 | 0/8/551 |
| `rights_checked` | 46/0/513 | 59/0/500 |
| `current_applicability_checked` | 0/0/559 | 0/0/559 |
| `owner_accepted` | 0/0/559 | 0/0/559 |
| `temporal_signal_triaged` | 194/0/365 | 194/0/365 |

`summary.first_party_version_explicit_ids` 与逐记录 true 集合相等，共 10 项；`summary.claim_source_evidence_ids` 同样相等，共 49 项。

## Next13 逐 ID 增量

| 完整 ID | 主张外部证据 | 一方报告版次 | 权利 | 主报告定位与关键 blocker |
| --- | --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-0BE5052A9B5F` | 窄范围已核，非整文 | 原发同版未建立 | 风险已审，许可未核 | `HEALTH_NEXT13_A_FIRST_PARTY_AUDIT__20260926.md` ID L13／主张 L35,36／权利 L48；`jme_2026_data_table_unread` |
| `KB-71-HEALTH-REPORT-DF9B7602C349` | 窄范围已核，非整文 | FAO 新登记官方 PDF 已读，旧字节不符 | 风险已审，许可未核 | `HEALTH_NEXT13_A_FIRST_PARTY_AUDIT__20260926.md` ID L14／主张 L37,38／权利 L48；`new_fao_pdf_not_old_byte_match` |
| `KB-71-HEALTH-REPORT-9D3B6694B6EF` | 目标数字/模型仍 null，已审不等于未看过 | 原发同版未建立 | 风险已审，许可未核 | `HEALTH_NEXT13_A_FIRST_PARTY_AUDIT__20260926.md` ID L15／主张 L39,40／权利 L48；`euromonitor_original_table_unread` |
| `KB-71-HEALTH-REPORT-A5AD6E2C30DB` | 目标数字/模型仍 null，已审不等于未看过 | 原发同版未建立 | 风险已审，许可未核 | `HEALTH_NEXT13_A_FIRST_PARTY_AUDIT__20260926.md` ID L16／主张 L41,42／权利 L48；`msci_2024q4_healthcare_list_unread` |
| `KB-71-HEALTH-REPORT-C7D8376A4953` | 窄范围已核，非整文 | 原发同版未建立 | 风险已审，许可未核 | `HEALTH_NEXT13_A_FIRST_PARTY_AUDIT__20260926.md` ID L17／主张 L43,44／权利 L48；`current_equity_and_financial_actuals_unverified` |
| `KB-71-HEALTH-REPORT-6D0107229C59` | 窄范围已核，非整文 | 原发同版未建立 | 风险已审，许可未核 | `HEALTH_NEXT13_B_FIRST_PARTY_AUDIT__20260926.md` ID L13／主张 L34,35／权利 L46；`current_holding_and_forecasts_unverified` |
| `KB-71-HEALTH-REPORT-B2CA7032B723` | 目标数字/模型仍 null，已审不等于未看过 | 原发同版未建立 | 风险已审，许可未核 | `HEALTH_NEXT13_B_FIRST_PARTY_AUDIT__20260926.md` ID L14／主张 L36,37／权利 L46；`longzhou_upstream_forecast_model_unread` |
| `KB-71-HEALTH-REPORT-A5F526D85C1B` | 窄范围已核，非整文 | 原发同版未建立 | 风险已审，许可未核 | `HEALTH_NEXT13_B_FIRST_PARTY_AUDIT__20260926.md` ID L15／主张 L38,39／权利 L46；`original_cicc_and_product_contract_unverified` |
| `KB-71-HEALTH-REPORT-47D2F26B2E52` | 目标数字/模型仍 null，已审不等于未看过 | 原发同版未建立 | 风险已审，许可未核 | `HEALTH_NEXT13_B_FIRST_PARTY_AUDIT__20260926.md` ID L16／主张 L40,41／权利 L46；`ici_2019q2_original_table_unread` |
| `KB-71-HEALTH-REPORT-C19A65C20BCD` | 目标数字/模型仍 null，已审不等于未看过 | 原发同版未建立 | 风险已审，许可未核 | `HEALTH_NEXT13_C_FIRST_PARTY_AUDIT__20260926.md` ID L9／主张 L12,13／权利 L7；`same_date_fund_association_table_unread` |
| `KB-71-HEALTH-REPORT-63F4DA2C87CE` | 目标数字/模型仍 null，已审不等于未看过 | 原发同版未建立 | 风险已审，许可未核 | `HEALTH_NEXT13_C_FIRST_PARTY_AUDIT__20260926.md` ID L16／主张 L19,20／权利 L7；`three_pillar_source_denominators_unrebuilt` |
| `KB-71-HEALTH-REPORT-A0D3506287E3` | 窄范围已核，非整文 | 原发同版未建立 | 风险已审，许可未核 | `HEALTH_NEXT13_C_FIRST_PARTY_AUDIT__20260926.md` ID L23／主张 L26,27／权利 L7；`pwc_original_survey_sample_unread` |
| `KB-71-HEALTH-REPORT-7DB653C41435` | 目标数字/模型仍 null，已审不等于未看过 | 原发同版未建立 | 风险已审，许可未核 | `HEALTH_NEXT13_C_FIRST_PARTY_AUDIT__20260926.md` ID L30／主张 L33,34／权利 L7；`credit_suisse_original_survey_unread` |

## 排重与下一安全动作

- Next12+Next10+Next13 已做有界审计 ID 共 35 个，在 JSON 的 `next_selection_baseline.exclude_bounded_audit_ids` 明列。即使目标原表/精确数值仍 `null`，不得称“从未审过”；剩余 `representative_claim_checked=null` 是证据余量，不是未触及数量。
- FAO 0BE 的 2016 统计仅历史版；DF9 的新 FAO PDF 与旧历史字节不符。Euromonitor 历史表、北京 ESG 原发正文/MSCI 2024Q4 清单、龙舟预测模型、ICI 2019Q2 表、瑞信原调查等未读范围维持 hold。PwC 86% 是 2017 受访者预期，非现时结果。
- 优先据现存转写和实际可读的一方资料核具体主张、历史时点、权利和当前使用边界；只有具体数字、图表、OCR 或版权争议需要时再有界寻找历史原件/同版。正式修改和 Owner 接受另立授权。

<!-- PAISHU_META created_at=2026-09-26T16:10:22+08:00 updated_at=2026-09-26T16:10:22+08:00 last_verified_at=2026-09-26T16:10:22+08:00 authority_scope=project-governance-evidence source_hash=sha256:ba6ac390f71e86e600337113ee83bbe9fe610bba44b8379c407209dde726fa5d freshness_status=current supersedes=HEALTH_559_EVIDENCE_COVERAGE__r03__20260926.json@sha256:02df9cfeb7bd1920e14a456adc62052e01499e866987da481df48a0c0e906c2f superseded_by=none -->

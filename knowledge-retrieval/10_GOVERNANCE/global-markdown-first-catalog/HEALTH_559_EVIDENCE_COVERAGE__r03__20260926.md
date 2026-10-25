# 健康 review 559 项证据覆盖 r03：Next10 增量接收

- 生成：2026-09-26T15:40:13+08:00（Asia/Shanghai）；只新增治理证据。
- 前版 r02 JSON 真 SHA-256 210b217c13067c68311469b7343f7c9ea1644c308d66995a297d1b8cceb6d9e4；本版明确 supersedes 前版证据视图，保留 r02 与更旧版原字节。
- 分母仍为559个完整review/internal ID；只更新Next10的10条，其余549/549记录深度相等。559/559正式MD、567/567已登记SOURCE真实SHA逐份复算。

## 审计输入与限定范围

- A: HEALTH_NEXT10_A_SOURCE_CLAIM_AUDIT__20260926.md，真 SHA-256 49516ccf2bd218786359ae97a3a1a2e558fbe7606aab0446b3fb09b824f49663。
- B: HEALTH_NEXT10_B_SOURCE_CLAIM_AUDIT__20260926.md，真 SHA-256 ff2f97c9b765a12fa3197c4f50c1eb2b452a60e8c12f75b9dccdbd75a9673d85。
- C: HEALTH_NEXT10_C_SOURCE_CLAIM_AUDIT__20260926.md，真 SHA-256 c21d77d40b7b117d399cb08083079b56a75951ba3c2806eebbbc3be5088d7852。
- I: HEALTH_NEXT10_INTEGRATED_ACCEPTANCE__20260926.md，真 SHA-256 488a7392f1ef122e1b83f24e985b728992ec522abc90510a5c9ed732e4862182。

每个新增审计记录含报告路径、真SHA、完整ID行、C主张行、权利风险行。rights_checked=true只代表风险已审，10项rights_clearance均为null；出版者/机构原版已读只给FAO一项，且其新PDF不等于旧PDF字节。公司年报/NIFD/平安研报的第三方镜像不是原发。

## 独立字段与派生ID列表

| 字段 | r02 true/false/null | r03 true/false/null |
| --- | ---: | ---: |
| format_checked | 559/0/0 | 559/0/0 |
| registered_source_sha_checked | 559/0/0 | 559/0/0 |
| representative_claim_checked | 37/0/522 | 43/0/516 |
| first_party_version_checked | 8/0/551 | 9/0/550 |
| original_byte_match | 0/8/551 | 0/8/551 |
| rights_checked | 36/0/523 | 46/0/513 |
| current_applicability_checked | 0/0/559 | 0/0/559 |
| owner_accepted | 0/0/559 | 0/0/559 |
| temporal_signal_triaged | 194/0/365 | 194/0/365 |

summary.first_party_version_explicit_ids 与逐record true集合精确相等，共 9 项；summary.claim_source_evidence_ids 同样相等，共 43 项。

## Next10 逐ID增量

| 完整ID | 主张外部证据 | 一方版次 | 权利风险 | 主报告定位与缺口 |
| --- | --- | --- | --- | --- |
| KB-71-HEALTH-REPORT-A6154BDDC0B6 | 窄范围已核 | 原发同版未建立 | 已审、外部许可未核 | HEALTH_NEXT10_A_SOURCE_CLAIM_AUDIT__20260926.md ID行13/C行33,34/权利行44；current_operation_license_unverified |
| KB-71-HEALTH-REPORT-4725EB855D62 | 窄范围已核 | 原发同版未建立 | 已审、外部许可未核 | HEALTH_NEXT10_A_SOURCE_CLAIM_AUDIT__20260926.md ID行14/C行35,36/权利行44；current_revenue_and_leadership_unverified |
| KB-71-HEALTH-REPORT-70EA714B9AA2 | 外部基金一方资料已用于检验作者比较判断；跨基金可预测性未证 | 原发同版未建立 | 已审、外部许可未核 | HEALTH_NEXT10_A_SOURCE_CLAIM_AUDIT__20260926.md ID行15/C行37,38/权利行44；cross_fund_predictability_unverified |
| KB-71-HEALTH-REPORT-CB6F45307E9B | 目标值/预测仍null，已审不等于从未看过 | 原发同版未建立 | 已审、外部许可未核 | HEALTH_NEXT10_A_SOURCE_CLAIM_AUDIT__20260926.md ID行16/C行39,40/权利行44；gid_table_counts_unverified |
| KB-71-HEALTH-REPORT-C382882D26FF | 目标值/预测仍null，已审不等于从未看过 | 原发同版未建立 | 已审、外部许可未核 | HEALTH_NEXT10_B_SOURCE_CLAIM_AUDIT__20260926.md ID行13/C行34,35,36/权利行45；official_pdf_captcha_original_table_unreadable |
| KB-71-HEALTH-REPORT-BC1E549C72C9 | 窄范围已核 | 原发同版未建立 | 已审、外部许可未核 | HEALTH_NEXT10_B_SOURCE_CLAIM_AUDIT__20260926.md ID行14/C行37,38/权利行45；report_date_conflict_returns_unverified |
| KB-71-HEALTH-REPORT-D4C60696979D | 窄范围已核 | 原发同版未建立 | 已审、外部许可未核 | HEALTH_NEXT10_B_SOURCE_CLAIM_AUDIT__20260926.md ID行15/C行39,40,41/权利行45；replacement_rate_denominator_unverified |
| KB-71-HEALTH-REPORT-8E68544DD724 | 目标值/预测仍null，已审不等于从未看过 | 原发同版未建立 | 已审、外部许可未核 | HEALTH_NEXT10_C_SOURCE_CLAIM_AUDIT__20260926.md ID行11/C行32,33/权利行41；ocr_baseline_and_2020_actual_unverified |
| KB-71-HEALTH-REPORT-52E9AECF754E | 窄范围已核 | FAO新登记官方PDF已读，旧字节不符 | 已审、外部许可未核 | HEALTH_NEXT10_C_SOURCE_CLAIM_AUDIT__20260926.md ID行12/C行34,35/权利行41；new_official_pdf_not_old_byte_match |
| KB-71-HEALTH-REPORT-F30AAE4B1B90 | 目标值/预测仍null，已审不等于从未看过 | 原发同版未建立 | 已审、外部许可未核 | HEALTH_NEXT10_C_SOURCE_CLAIM_AUDIT__20260926.md ID行13/C行36,37/权利行41；publisher_original_and_market_base_unverified |

## 下一选批基线

本r03 JSON是下一次只读选批基线，明确排除已做有界审计的Next12+Next10合计22项；即使其中4项代表数字/表格/预测仍为null，也不得说成“从未审过”而回收。remaining_representative_claim_null=516 是证据字段余量，不是未触及ID数量。旧原件字节匹配字段不因新镜像变化；FAO已有不符维持false，其余未取得旧原件的仍null。全部正式知识仍review/internal，整文现时适用和Owner接受均未完成；任何正式资产或向量变更另立事务。

<!-- PAISHU_META created_at=2026-09-26T15:39:39+08:00 updated_at=2026-09-26T15:40:13+08:00 last_verified_at=2026-09-26T15:40:13+08:00 authority_scope=project-governance-evidence source_hash=sha256:02df9cfeb7bd1920e14a456adc62052e01499e866987da481df48a0c0e906c2f freshness_status=current supersedes=HEALTH_559_EVIDENCE_COVERAGE__r02__20260926.json@sha256:210b217c13067c68311469b7343f7c9ea1644c308d66995a297d1b8cceb6d9e4 superseded_by=none -->

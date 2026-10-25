# 健康 review 559 项证据覆盖 r02：Next12 增量接收

- 生成：2026-09-26T15:12:15+08:00（Asia/Shanghai），仅治理证据。
- 原版 JSON 真 SHA-256 c859bcbe706d85f598bbbf1c41340b9a72c2ed8ba8d563a593c23bbcf1be6e1c，本版 supersedes 原证据视图但不修改原版文件。
- 559/559 当前完整ID唯一；仅 Next12 的12项更新，547/547记录语义与原JSON深度相等；559份正式MD及567条SOURCE真实SHA逐项复算一致。

## 已验收报告与证据边界

- A: HEALTH_NEXT12_A_FIRST_PARTY_AUDIT__20260926.md；真 SHA-256 a12468a0ee76885e3747894ebd00d6a499de2444d2e51dd1765cdfe5b94718ef。
- B: HEALTH_NEXT12_B_FIRST_PARTY_AUDIT__20260926.md；真 SHA-256 41709ed656168e0b4ce6eb4e1beb911b250f213364cf85fe4098ae6260368a6d。
- C: HEALTH_NEXT12_C_FIRST_PARTY_AUDIT__20260926.md；真 SHA-256 0f6a274dc0f0af3d1bad25774c895e8ac318e8339f79b0c6b58d5f5efb1fbfcf。
- I: HEALTH_NEXT12_INTEGRATED_ACCEPTANCE__20260926.md；真 SHA-256 61946ad5632c721e171f8863efb556a5c5ee5626c61b31ae8390c11e096ae7a4。

增量记录的 audit_evidence 提供报告路径、真SHA、精确完整ID所在行、C主张行和权利段行。rights_checked=true仅表示已看权利风险，不等于版权通过；12项rights_clearance仍为null。first_party_version_checked=true的3项仅证明出版方/机构新版本已读，不证明已删除历史PDF同字节。

派生列表与逐记录布尔字段重新逐项对齐：`summary.first_party_version_explicit_ids` 精确 8 ID，`summary.claim_source_evidence_ids` 精确 37 ID；没有把余下 null 改为通过。

## 独立字段变化

| 字段 | 旧 true/false/null | r02 true/false/null |
| --- | ---: | ---: |
| format_checked | 559/0/0 | 559/0/0 |
| registered_source_sha_checked | 559/0/0 | 559/0/0 |
| representative_claim_checked | 29/0/530 | 37/0/522 |
| first_party_version_checked | 5/0/554 | 8/0/551 |
| original_byte_match | 0/8/551 | 0/8/551 |
| rights_checked | 24/0/535 | 36/0/523 |
| current_applicability_checked | 0/0/559 | 0/0/559 |
| owner_accepted | 0/0/559 | 0/0/559 |
| temporal_signal_triaged | 194/0/365 | 194/0/365 |

## Next12 逐ID边界

| 完整ID | 代表主张外部证据 | 一方版次 | 权利 | 定位 |
| --- | --- | --- | --- | --- |
| KB-71-HEALTH-REPORT-A49E639618BC | 有界核查 | 同版未建立 | 风险已审，许可未知 | HEALTH_NEXT12_A_FIRST_PARTY_AUDIT__20260926.md: ID行13、C行34,35、权利行45 |
| KB-71-HEALTH-REPORT-8CBF9789DEBC | 有界核查 | 同版未建立 | 风险已审，许可未知 | HEALTH_NEXT12_A_FIRST_PARTY_AUDIT__20260926.md: ID行14、C行36,37、权利行45 |
| KB-71-HEALTH-REPORT-7CA415CC1CD4 | 有界核查 | 官方新版本已读，旧字节不明 | 风险已审，许可未知 | HEALTH_NEXT12_A_FIRST_PARTY_AUDIT__20260926.md: ID行15、C行38,39、权利行45 |
| KB-71-HEALTH-REPORT-83D024A7FA19 | 有界核查 | 同版未建立 | 风险已审，许可未知 | HEALTH_NEXT12_A_FIRST_PARTY_AUDIT__20260926.md: ID行16、C行40,41、权利行45 |
| KB-71-HEALTH-REPORT-9567B4E1CF59 | 原数字/市场主张仍未知 | 同版未建立 | 风险已审，许可未知 | HEALTH_NEXT12_B_FIRST_PARTY_AUDIT__20260926.md: ID行13、C行35,36、权利行46 |
| KB-71-HEALTH-REPORT-3002EE0094DE | 有界核查 | 同版未建立 | 风险已审，许可未知 | HEALTH_NEXT12_B_FIRST_PARTY_AUDIT__20260926.md: ID行14、C行37,38、权利行46 |
| KB-71-HEALTH-REPORT-51805B87200B | 原数字/市场主张仍未知 | 同版未建立 | 风险已审，许可未知 | HEALTH_NEXT12_B_FIRST_PARTY_AUDIT__20260926.md: ID行15、C行39,40、权利行46 |
| KB-71-HEALTH-REPORT-CA6CB1871FFF | 有界核查 | 同版未建立 | 风险已审，许可未知 | HEALTH_NEXT12_B_FIRST_PARTY_AUDIT__20260926.md: ID行16、C行41,42、权利行46 |
| KB-71-HEALTH-REPORT-190CF04603B9 | 原数字/市场主张仍未知 | 同版未建立 | 风险已审，许可未知 | HEALTH_NEXT12_C_FIRST_PARTY_AUDIT__20260926.md: ID行11、C行35,36、权利行46 |
| KB-71-HEALTH-REPORT-8CB313BB9B63 | 有界核查 | 官方新版本已读，旧字节不明 | 风险已审，许可未知 | HEALTH_NEXT12_C_FIRST_PARTY_AUDIT__20260926.md: ID行12、C行37,38、权利行46 |
| KB-71-HEALTH-REPORT-9615906D404C | 有界核查 | 官方新版本已读，旧字节不明 | 风险已审，许可未知 | HEALTH_NEXT12_C_FIRST_PARTY_AUDIT__20260926.md: ID行13、C行39,40、权利行46 |
| KB-71-HEALTH-REPORT-B9B5BCEF99C8 | 原数字/市场主张仍未知 | 同版未建立 | 风险已审，许可未知 | HEALTH_NEXT12_C_FIRST_PARTY_AUDIT__20260926.md: ID行14、C行41,42、权利行46 |

## 下一选批基线

以本r02 JSON作为下一次只读选批基线；即使本批有4项代表主张外核字段仍为null，也须按已审批次排除，避免重复。remaining_representative_claim_null=522；这不是“从未看过”数量。全部559仍review/internal，整文当前适用和Owner接受均未完成；正式知识或索引/向量变更另行授权。

<!-- PAISHU_META created_at=2026-09-26T15:11:27+08:00 updated_at=2026-09-26T15:12:15+08:00 last_verified_at=2026-09-26T15:12:15+08:00 authority_scope=project-governance-evidence source_hash=sha256:210b217c13067c68311469b7343f7c9ea1644c308d66995a297d1b8cceb6d9e4 freshness_status=current supersedes=HEALTH_559_EVIDENCE_COVERAGE__20260926.json@sha256:c859bcbe706d85f598bbbf1c41340b9a72c2ed8ba8d563a593c23bbcf1be6e1c superseded_by=none -->

# 健康 review 559 项机器证据覆盖台账

- 最后核验：2026-09-26T14:47:47+08:00；只读核验，治理证据写入，mutation_authority=false。
- 分母：r08 中 559 个 review_health_* / internal 当前完整 ID；逐 ID 详情及来源真 SHA、报告路径/真 SHA/定位见同名 JSON。
- 本台账不是正式知识、SOURCE、许可、owner 验收或发布决策；全部 559 保持 review。

## 独立证据字段

| 字段 | true | false | null | 说明 |
| --- | ---: | ---: | ---: | --- |
| format_checked | 559 | 0 | 0 |  |
| registered_source_sha_checked | 559 | 0 | 0 | registered SOURCE byte integrity only; transcription is not original |
| representative_claim_checked | 29 | 0 | 530 | 逐 ID 代表主张与实际外部来源证据核对；非整文验收 |
| first_party_version_checked | 5 | 0 | 554 | 明确实读一方 PDF/版次并作身份比较；不等于旧原件同字节 |
| original_byte_match | 0 | 8 | 551 |  |
| rights_checked | 24 | 0 | 535 | restriction or uncertainty considered, not license |
| current_applicability_checked | 0 | 0 | 559 | whole-document current applicability |
| owner_accepted | 0 | 0 | 559 | formal owner acceptance |
| temporal_signal_triaged | 194 | 0 | 365 | 仅代表行历史预测/目标语义分型，不是事实核验 |

## 分母与边界

- 处置分布：{'review_health_pdf_missing': 533, 'review_health_nonpdf_missing': 18, 'review_health_pdf_mismatch': 8}；559/559 当前 MD SHA 与 r08 相符；r02 格式记录 559/559 与当前 SHA 相符。
- 已登记 SOURCE 关联 567 条、去重物件 564 个，本轮实算字节与本资产和全局 SOURCE_INDEX 一致；主要是派生转写，绝非缺失历史原件复原。
- 限定专项报告精确映射 106 个 ID；其中可确证代表主张来源核对 29 个、一方版次实读 5 个。代表句时间语义报告精确映射 194 个 ID，另列 temporal_signal_triaged。各类可重叠，不能相加当覆盖率；专项报告绑定也不自动等于该字段通过。
- 无法可靠解析的报告 0 份：[]。未被单项报告映射的 ID 保持 null，并列明确 blocker。
- original_byte_match 的 8 个 false 仅指 r08 明示历史 PDF 字节不符；其余 null。新同题 PDF、格式 pass、已登记转写真 SHA 均不证明原件同版、全篇适用或再用授权。
- 当前整文适用、owner accepted 均 0；rights_checked 表示读到权利限制/不确定性，不等于获得许可。

## 下一安全动作

按 JSON 每 ID 的 blocker_codes 和 next_safe_action 排序：优先依据现存转写核历史时点、关键主张、现时适用、保密与版权；只有具体数字、图表或版权争议需要时再有界寻找原件或一方同版。由 PAISHU 独立接受后才可提出状态变更。不得自动改正式 KB/SOURCE/四索引、权限、向量或服务。

<!-- PAISHU_META created_at=2026-09-26T14:46:26+08:00 updated_at=2026-09-26T14:47:47+08:00 last_verified_at=2026-09-26T14:47:47+08:00 authority_scope=project-governance-evidence source_hash=sha256:c859bcbe706d85f598bbbf1c41340b9a72c2ed8ba8d563a593c23bbcf1be6e1c freshness_status=current supersedes=none superseded_by=none -->

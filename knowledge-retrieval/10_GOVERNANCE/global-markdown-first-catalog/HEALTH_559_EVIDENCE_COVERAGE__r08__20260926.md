# 健康 559 逐 ID 证据覆盖台账 r08（2026-09-26）

本页是 [`HEALTH_559_EVIDENCE_COVERAGE__r08__20260926.json`](HEALTH_559_EVIDENCE_COVERAGE__r08__20260926.json) 的人读摘要；JSON 实算 SHA-256 `a5ce827399edc46ac63aec989f6562f2f3122ef0266baf4c3dfc45173ed5b913`。它只继承 r07 并增量登记 Next18 的有界审计，**不改变正式知识、status/access、检索、版权许可或 Owner 接受状态**。

## 前态与差异

- 前态 r07 JSON SHA `d789d1fa2aa273ebd34faddaa1c202c4d2791f475454fe71025baf13d0a03b55`，原字节保留；全库 r08 SHA `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。冻结选择 SHA `c48d516974cd86f178bb2d72692afd826c90e0548dbc705d4b2ea5eb70fa71c0`；修复验收后的 A/B/C 真 SHA 分别 `1c817c87238df56c346ce1bfd5189c1f0a173eae496f498252a7d209ac975929`、`93de12704a02e0bdc7969a14f72839e14140900e01d3e9c4b017a1f095466719`、`104aac468529355b5fe9ff2fb0a4865ef93b64d9977fd4d4c32ca1726baa966f`；CIO 集成 SHA `baae2b0fc1face9784b523a236130de166d55a9a3f3451dbe4f1f4d11f164b85`。JSON 的 `input_reports` 保存这些精确路径/哈希，逐 ID `audit_evidence` 保存报告身份行、主张行、权利行及版本界限。
- 分母 559 个 `health review/internal` 完整 ID 唯一；关联登记 SOURCE 链接 567。现存 559 MD 和 567 SOURCE 的真 SHA 已逐文件重算匹配；仅选择的 18 条 record 改变，其他 **541/541 深度相等**。旧 68 个新批次排重 ID 增至 86；18 个新 ID 不与前 68 重叠。r07 现有逐项审计覆盖计数 174 → r08 192，计数只表示有界审计，不表示通过。

| 独立证据字段 | r07 `true` | r08 `true` | 增量与边界 |
| --- | ---: | ---: | --- |
| 外层格式 `format_checked` | 559 | 559 | 无变化；格式不证事实。 |
| 登记 SOURCE SHA `registered_source_sha_checked` | 559 | 559 | 无变化；转写字节不等于原 PDF。 |
| 代表主张外部证据 `representative_claim_checked` | 70 | 77 | +7；只对报告实际读到、与代表主张拆分子命题直接相关的一方/官方正文置 `true`，不表示原命题全支持或整文有效。其余新审 11 项仍 `null`，但已审并列具体缺口。 |
| 一方报告版次 `first_party_version_checked` | 13 | 15 | +2；仅 IBM 2016 与富达 2020 原发同题报告身份/窄主张已读，旧 PDF 字节同一仍未证。 |
| 权利风险 `rights_checked` | 92 | 110 | +18；代表逐 ID 考察限制/不确定性，绝非对外转载或商业许可。 |
| 原件字节一致 `original_byte_match` | 0 true / 8 false | 同左 | 新18均未取得历史同字节结论。 |
| 整文当前适用 `current_applicability_checked` | 0 | 0 | 全部 `null`，不得将局部引用激活。 |
| Owner 正式接受 `owner_accepted` | 0 | 0 | 全部 `null`。 |
| 时间信号分型 `temporal_signal_triaged` | 194 | 194 | 无变化；不等于事实核验。 |

`representative_claim_checked=true` 新增完整 ID：`C62A22645357`、`8ABE33670872`、`B0208DF235FF`、`DD420F03264E`、`A4A504F12148`、`6F5DD5F8A1AE`、`9D0165B6C4C3`（均带 `KB-71-HEALTH-REPORT-` 前缀）。`first_party_version_checked=true` 新增 `C62A22645357`、`9D0165B6C4C3`。这两个字段的 summary ID 列表由 records 的 true 集合重建，非手工把 18 全部置真。

## 下游使用与下一安全动作

18 条 `audit_evidence` 明记有界结论与 `hold`，原版不可读或原表缺失者即使证据字段为 null 也纳入精确排重。`rights_checked=true` 与 `rights_clearance=null` 并存；`current_applicability_checked` 和 `owner_accepted` 仍为 null。高风险医学、法规、养老金、投资、营养调查不得从历史预测、受访者态度、地方目标或一方机构发布事实推出 2026 行动建议。逐 ID 最小下一动作在 JSON `next_safe_action`，详细已读 URL/页行与限制在 A/B/C 报告；原 PDF 仅在数字、图表、OCR/版本或权利争议确需时定点寻找，不作为全体统一完成门。

下一选择基线为 r08 JSON 的 `next_selection_baseline`：排除现有 86 个有界实审 ID 和任何其它精确逐源专项已审 ID，优先仍有现时误读风险且一方证据可达者；`null` 不得自动解释成“没看过”。正式 KB/SOURCE、四索引、状态/权限、数据库/向量/Provider/Portable/Live/Current 均未写入；全库 658 hold/review 的正式处置须经 PAISHU 独立判断及对应权限门。

<!-- PAISHU_META created_at=2026-09-26T18:59:30+08:00 updated_at=2026-09-26T18:59:30+08:00 last_verified_at=2026-09-26T18:59:30+08:00 authority_scope=project source_hash=sha256:a5ce827399edc46ac63aec989f6562f2f3122ef0266baf4c3dfc45173ed5b913 freshness_status=blocked-review supersedes=HEALTH_559_EVIDENCE_COVERAGE__r07__20260926.md superseded_by=none -->

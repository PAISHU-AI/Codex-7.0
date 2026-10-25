# 健康 559 逐 ID 证据覆盖台账 r11（2026-09-26）

本页对应机器台账 [`HEALTH_559_EVIDENCE_COVERAGE__r11__20260926.json`](HEALTH_559_EVIDENCE_COVERAGE__r11__20260926.json)，真实 SHA-256 `1afd16239d8c39d1848d1dda89bc937207396003c1dba3d164f85ff73ee19a7e`。前态 r10 JSON 真 SHA `f02c9825da23ea47d1abd6f60dbf9b133c7c8e261b3b5e9dd816201098bada78` 原字节保留。此轮仅增量承接 [`Next16 集成验收`](HEALTH_R10_NEXT16_INTEGRATED_ACCEPTANCE__20260926.md) SHA `3903def1f0d4ab1711172619e18d135b4a676bab89fb87e1ba33d512b93958f8` 的有界证据；不是整文现时有效或发布决定。

## 分母与严格字段差异

- 559/559 唯一 `health review/internal` ID、567 条已登记 SOURCE 关联；559 正式 MD 与 567 SOURCE 的现存 SHA-256 逐路径核对，`input_reports` 真 SHA 全部匹配。冻结 16 个目标 record 改动，非目标 **543/543 深度相等**；前批 130 个有界实审 ID 与本批交集零，链路排重升至 146。
- [冻结选择](HEALTH_R10_NEXT16_SELECTION__20260926.md) SHA `fdccab49c065e55f5a633ca5690b7195510c270467aae26985535f8a1dae2ff2`；A/B/C 互斥 5/6/5，报告 SHA 分别 `5dfccaccf866681daf9864c936eb9b3aef2ff65f5659fbc9faade7301ba4942d`、`8fc1bf7147879dfe7a30bf411ce1a679e1fcc36e03fcb51f66d9b3484073a139`、`9e7ddf82b16cc1deb861293b8ea63b718f78a96f4239c762059fc4ab3eb1b48b`。JSON 为每个目标保存报告真 SHA、完整 ID 身份行、主张/权利行及下一安全动作。

| 字段 | r10 true | r11 true | 本批边界 |
| --- | ---: | ---: | --- |
| `format_checked` | 559 | 559 | 只核外层格式。 |
| `registered_source_sha_checked` | 559 | 559 | 登记转写字节完好，不等于原件同版。 |
| `representative_claim_checked` | 95 | 104 | +9 项有某个拆分子命题的外部正文证据，可支持、限定或排除原句；不表示整句/整文通过。 |
| `first_party_version_checked` | 15 | 15 | +0；官方政策/学术摘要/公司公告或原站节选不等于已核旧报告一方同版。 |
| `rights_checked` | 154 | 170 | +16 项只审权利风险，许可仍未取得。 |
| `original_byte_match` | 0 true / 8 false | 同左 | 本批未证历史 PDF/DOCX 字节一致。 |
| `current_applicability_checked` | 0 | 0 | 559 项均未完成整文现时适用复核。 |
| `owner_accepted` | 0 | 0 | 未代 PAISHU 接受。 |
| `temporal_signal_triaged` | 194 | 194 | 时间语义分型不等于主张核源。 |

本批 `representative_claim_checked=true` 的 9 个完整 ID 后缀：`073BC7E2B200`、`10DA5FD368D6`、`141E0EA82D50`、`3AD0DC416B10`、`0C58B0738FF9`、`C5EBCE44D24C`、`FB564BB8307A`、`F7E5A3826A99`、`F2632EC42B7D`（均加 `KB-71-HEALTH-REPORT-` 前缀）。其余 7 项虽然实际做了来源/时点/权利审阅，核心数字、图表或因果没有足够外部正文，字段仍 `null`；`null` 不等于“未审”。本轮重点排除了“普通保健品等同法定保健食品”、“全国成年人 87% 临床 B2 缺乏”等失真原表述；CMS 星级、TMO 平台估算、Blackmores 中国消费者影响销售与华润三九签约仅有带时点/口径的窄历史归因，不是 2026 医疗、营养、金融决策许可。

## 下一安全动作与不变边界

16 项整卡均保持 `review/hold`。优先按 JSON 逐 ID 的 `next_safe_action` 补具体原表、图像、样本分母、后续交割/政策时点与再用许可；历史 PDF 缺失不是统一完成门，但新同题、第三方镜像和文字层 OCR 均不冒称旧同字节。旧原件字节、正式 KB/SOURCE/四索引、status/access、DB/vector/Provider/Portable/Live/Current 零改动。下一选择应从 r11 `next_selection_baseline` 排除已审 146 完整 ID 及其它精确专项；整文适用、权利许可、Owner 接受与任何正式处置另过门禁。

<!-- PAISHU_META created_at=2026-09-26T21:17:17+08:00 updated_at=2026-09-26T21:17:17+08:00 last_verified_at=2026-09-26T21:17:17+08:00 authority_scope=project source_hash=sha256:1afd16239d8c39d1848d1dda89bc937207396003c1dba3d164f85ff73ee19a7e freshness_status=blocked-review supersedes=HEALTH_559_EVIDENCE_COVERAGE__r10__20260926.md superseded_by=none -->

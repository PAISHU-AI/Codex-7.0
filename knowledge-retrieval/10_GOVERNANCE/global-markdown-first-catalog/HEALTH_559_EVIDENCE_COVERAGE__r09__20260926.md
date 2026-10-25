# 健康 559 逐 ID 证据覆盖台账 r09（2026-09-26）

本页对应机器台账 [`HEALTH_559_EVIDENCE_COVERAGE__r09__20260926.json`](HEALTH_559_EVIDENCE_COVERAGE__r09__20260926.json)，真 SHA-256 `5302fe82290c5e6201682a1e9cc5370866abcc400d61a9512ca4709fe1f8f30a`。它以 r08 JSON SHA `a5ce827399edc46ac63aec989f6562f2f3122ef0266baf4c3dfc45173ed5b913` 为前态，仅登记 Next21 有界主张/权利证据；旧 r08 原字节保留，正式 KB/SOURCE、status/access 与检索投影均未改变。

## 分母、变更与证据强度

- 分母仍是 559 个唯一 `health review/internal` ID，登记 SOURCE 关联 567 条。现时 559 份正式 MD 与 567 条 SOURCE 路径的真实 SHA-256 逐文件核对；仅冻结的 21 条 record 改变，其余 **538/538 深度相等**。前批 86 个有界实审 ID 增至 107，和本批 21 交集为零。`summary.scoped_source_audit_ids` 192→213 只计有界审计，不是通过数。
- 冻结选择 [`HEALTH_R08_NEXT21_SELECTION__20260926.md`](HEALTH_R08_NEXT21_SELECTION__20260926.md) SHA `1b9bc40b9ce277d9c53f3f80363682e7d945a042556f4e4897a2bda714d4e86c`；A/B/C 最终报告真 SHA 分别 `6e766946bc519c3689b4458f085577c28823a9439996d9b40d030eb830677d49`、`c0f392667250aeb80bb3c5b0a3c97440cd76d02c4748146a4234ccf0291981c1`、`cfb0a640c76f46265c83d8b622775d36a75da8e0348002bd75c1de4971bc960e`；CIO 集成 SHA `26b6cae852c843183fca8210e6567d58d81aa786df34fed347efeee29a704acd`。JSON 的 `input_reports` 逐一保存真路径/哈希，21 条 `audit_evidence` 有各自报告身份行、主张行与权利行定位。

| 独立字段 | r08 true | r09 true | 本批含义 |
| --- | ---: | ---: | --- |
| `format_checked` | 559 | 559 | 外层格式不等于事实审查。 |
| `registered_source_sha_checked` | 559 | 559 | 登记转写字节完好不等于原 PDF 同版。 |
| `representative_claim_checked` | 77 | 85 | +8：确实读到与该 ID 冻结主张某拆分子命题直接相关的一方/原发布正文；可支持、反驳或限定，不表示原句整体成立。其余本批 13 项虽然实审，仍为 `null/hold`。 |
| `first_party_version_checked` | 15 | 15 | +0：监管标签、原站节选、同机构后续材料、转载均不升格为已比对原历史同版报告。 |
| `rights_checked` | 110 | 131 | +21：已逐项识别版权/传播风险；`rights_clearance=null`，不是取得许可。 |
| `original_byte_match` | 0 true / 8 false | 同左 | 新 21 均未证历史 PDF 字节一致。 |
| `current_applicability_checked` | 0 | 0 | 559 项均未完成整文当前适用复核。 |
| `owner_accepted` | 0 | 0 | 未代 PAISHU 作正式接受。 |
| `temporal_signal_triaged` | 194 | 194 | 时间分型不是一方事实核验。 |

本批 `representative_claim_checked=true` 的 8 个后缀为 `3B05D2E29270`、`DC5544374768`、`3DF206B48D04`、`4B662C929A8E`、`6EA492F23F59`、`9ECB794E5281`、`C3EE45A58C74`、`A646552F26C2`，完整前缀均为 `KB-71-HEALTH-REPORT-`。但“2018 年末 401(k) 5.7 万亿美元”与 ICI 5.2 的口径冲突、集团资产冒称公募、4/18 误作 21.1% 等原句的误导性风险，在 B 报告中保留 `exclude`；该字段只说明相应外部证据已实读并用于判断。F7 图表 OCR 错乱而原图未读，严格保留 `insufficient/not_assessed/hold`；发布方文章只证报告存在，不核定散列比例。

## 使用边界与下一选择

21 项整卡整体 `hold`，不推 `active`、现行医学/政策/投资用途、对外公开或商业重用。旧 PDF 缺失不是全体统一完成门：对具体数字、图表、OCR、版次/版权争议，才按报告列出的最小动作定点寻找原发/原图/底表。JSON 的 `next_safe_action` 与 A/B/C 实读范围说明每个 ID 的未闭缺口；证据字段仍 `null` 的已审项保留报告定位和 blocker，不能称“从未看过”。

下一批须从 r09 的 `next_selection_baseline` 排除本链路 107 个有界审计 ID 和其它已有精确逐项专项，优先能改变处置的现时误读风险；不得将格式、语义初筛或新同题网页当整文验收。Root 全库总控由 Root 独占，本台账不回写 658 sweep、正式知识、四索引、数据库/向量、Provider、Portable、Live 或 Current。

<!-- PAISHU_META created_at=2026-09-26T19:27:02+08:00 updated_at=2026-09-26T19:27:02+08:00 last_verified_at=2026-09-26T19:27:02+08:00 authority_scope=project source_hash=sha256:5302fe82290c5e6201682a1e9cc5370866abcc400d61a9512ca4709fe1f8f30a freshness_status=blocked-review supersedes=HEALTH_559_EVIDENCE_COVERAGE__r08__20260926.md superseded_by=none -->

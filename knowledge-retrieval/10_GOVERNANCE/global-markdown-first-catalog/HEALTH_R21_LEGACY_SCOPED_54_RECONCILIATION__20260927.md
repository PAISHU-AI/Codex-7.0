# 健康 r21：排除清单之外的旧有界专项 54 ID 对账

- 业务日：2026-09-27（Asia/Shanghai）；负责人 PAISHU；CIO Primary；`mutation_authority=false`。机器[逐 ID 对账 JSON](HEALTH_R21_LEGACY_SCOPED_54_RECONCILIATION__20260927.json)真 SHA-256 `cd4dcd1d5518d19e5445eed45ac1672f3cf28914a03fa59b93dd46afbd346b67`，只读绑定[r21 健康前态](HEALTH_559_EVIDENCE_COVERAGE__r21__20260927.json)真 SHA `61f5fb4fc83f4d8f238f452a5e7ad6093550739d8590e87be9fb67b66ffb3b66`。本件不修改 r21、正式知识、来源或索引。
- r21 `next_selection_baseline.exclude_bounded_audit_ids` 仅有 **319**；其余 **240** 中另有 **54 个完整 ID** 在 `checks/evidence` 里已绑定旧报告：**53** 项的 scope 为 `bounded_source_or_claim_audit`，另 **1** 项为 `bounded_source_search`（`KB-71-HEALTH-REPORT-08BCCBECF95A`）。这些记录的现有核验字段和报告真实 SHA 逐项见 JSON。任何字段 true 只表示对应的**有界证据**，不是整文有效或版权/激活批准；例如只有 `rights_checked=true` 不等于代表主张已核，只有局部 `representative_claim_checked=true` 不等于再用权利已确认。

| 旧报告键／实算 SHA-256 | 排除集外 ID 数 | 该报告的限制 |
| --- | ---: | --- |
| `pension_four_report_first_party_version_rights_audit` / `079ad9c3c59a23c20e6eb65d5b071d8b47a0a1997672994dc0d0b4921d3fdb1e` | 4 | 养老金报告版本/权利的旧有界审，不是整文现时理财建议。 |
| `health_policy_12_first_party_currentness` / `351bb2351b8d76163174d0f2be2648c15266c6c3f2877a6f7f26193619aa929e` | 12 | 政策时点/窄一方边界，非全部医学与市场预测。 |
| `health_targets_17_a` / `b277eee4af2bffc15f4843c0bbfccc7dddf10100efaa2d1d1f94fb53b028f99c` | 6 | 旧目标逐项主张，不自动补权利。 |
| `health_targets_17_b` / `6a6d823ee0bcf60aa795a6dcc80d225e35f564f55a5dff448423e4b6c125b064` | 6 | 旧目标逐项主张，不自动补权利。 |
| `health_targets_17_c` / `4cd4b1fbaecfb27fe3c146caa7d95b3162c6e04cee207418add0510edae8d075` | 5 | 旧目标逐项主张，不自动补权利。 |
| `cross_firm_health_eight_id_source_audit_batch44` / `ea55bb4d9956daea190c9b4f2255c184db3ced99c1e1d105b58e1f0953c2d4f0` | 8 | 多为来源/权利/版次，不将其冒充代表主张真伪。 |
| `health_wave48_a_currentness_rights_audit` / `dbe74d1e5e643bd5a34a012c5c33246b367ff93c1911bd03450c80d126b312a3` | 6 | 时效/权利有界，不授全部正文现行有效。 |
| `health_wave48_b_currentness_rights_audit` / `0af01954d297b9f23826da717818359b9a1add4c8a9ddcd8c6f4853e31f10e08` | 6 | 时效/权利有界，不授全部正文现行有效。 |
| `health_beike_rehab_two_report_source_review_batch42` / `e596106d3e02f023c205e0ca866d757eced876092a40554b50efb0cc4715e8a7` | 1 | 仅 `bounded_source_search`，不算完成代表主张审。 |

原 r21→r22 [初选](HEALTH_R21_NEXT15_SELECTION__20260927.md)虽与319排除集零交，却有 **10 项**落在上述旧专项：`KB-71-HEALTH-REPORT-0C4725DEA3F4`、`KB-71-HEALTH-REPORT-12D974ECB08B`、`KB-71-HEALTH-REPORT-276FAF88E340`、`KB-71-HEALTH-REPORT-43C4C2B01D13`、`KB-71-HEALTH-REPORT-5EF4F7EBA94C`、`KB-71-HEALTH-REPORT-785E2BC61F42`、`KB-71-HEALTH-REPORT-7A2DB0A12023`、`KB-71-HEALTH-REPORT-8DBC00FE847D`、`KB-71-HEALTH-REPORT-C4FF31AB6D25`、`KB-71-HEALTH-REPORT-CE2463E3F8CD`。前态检验只看319排除集，未结合 record 的 `evidence`，故无法把这十项计作**本轮从未逐项审的新对象**。初选及其 A/B/C 报告原字节保留、均不纳入 r22；CIO 修订选择将仅绑定五项旧三字段均未核的新对象。

下一派生选择基线应把这 **53 个 `bounded_source_or_claim_audit` ID** 标为“旧有界专项补发现、非本轮新审”并避免再纳入普通**全新来源/主张**候选。它们的缺口仍可按证据字段做明确的**互补专项**，不能因为排重而宣称已全面闭环；唯一 `bounded_source_search` ID 单列来源检索 hold，仍可能需要未来实质主张审。这个排重建议只影响治理证据/候选规则，不更改 54 个旧 record、正式 `status/access`、`last_verified_at`、SOURCE 或向量。完整 ID、旧报告路径/真 SHA、已有字段与 scope 由 JSON 可读回验证。

<!-- PAISHU_META created_at=2026-09-27T02:44:05+08:00 updated_at=2026-09-27T02:44:15+08:00 last_verified_at=2026-09-27T02:44:15+08:00 authority_scope=project source_hash=sha256:61f5fb4fc83f4d8f238f452a5e7ad6093550739d8590e87be9fb67b66ffb3b66 freshness_status=blocked-review supersedes=none superseded_by=none -->

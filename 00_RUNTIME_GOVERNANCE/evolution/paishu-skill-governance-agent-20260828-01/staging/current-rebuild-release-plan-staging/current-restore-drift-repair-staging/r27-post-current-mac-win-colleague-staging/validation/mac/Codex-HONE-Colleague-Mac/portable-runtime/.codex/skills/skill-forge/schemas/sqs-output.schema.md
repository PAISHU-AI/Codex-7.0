# Schema · sqs-output

> **Purpose**: Defines the structured shape of SQS (Skill Quality Score) reports.
> **Consumers**: `scripts/calculate_sqs_score.py` (emits), E04 Gatekeeper + E05 CT-Scanner (consume), `templates/leadership-audit-report.md` (references).
> **Authoritative source**: this file.
> **Schema version**: 1.0

---

## §1 · Schema Definition

```yaml
sqs_report:
  # === Metadata ===
  target:
    name:        string                    # Skill name being scored
    version:     string                    # Skill version
    audit_date:  ISO 8601 date

  # === Per-Dimension Scores (D1-D10) ===
  dimensions:
    D1_authority:        { score: int 0-10, notes: string }
    D2_char_budget:      { score: int 0-10, notes: string }
    D3_ap_defense:       { score: int 0-10, notes: string }
    D4_state_engineering:{ score: int 0-10, notes: string }
    D5_register:         { score: int 0-10, notes: string }
    D6_packaging:        { score: int 0-10, notes: string }
    D7_doc_impl:         { score: int 0-10, notes: string }
    D8_dogfooding:       { score: int 0-10, notes: string }
    D9_user_journey:     { score: int 0-10, notes: string }
    D10_strategy:        { score: int 0-10, source: "script-placeholder" | "live-e10-court" }

  # === Aggregated Scores ===
  technical_subtotal:    int 0-90       # D1-D9 sum
  strategic_d10:         int 0-10       # D10
  total:                 int 0-100      # technical_subtotal + strategic_d10

  # === Verdict ===
  verdict:
    tier: "Excellent" | "Pass" | "Block" | "Rebuild"
    pass_threshold: 81
    excellence_threshold: 91
    override_rule: "card priority > score: 3+ red cards from E10 = Block regardless of total"

  # === E10 Cross-Reference ===
  e10_court_required: bool                # true for M1/M3/M4/M7
  e10_court_completed: bool
  e10_red_card_count: int

  # === D10 Note (always present) ===
  d10_note: string                        # "needs E10 court for actual D10" if script-placeholder
```

---

## §2 · Dimension Definitions

| Dimension | What it measures | Scoring source |
|-----------|------------------|----------------|
| **D1 · Authority** | Master control integrity / submodule coherence | Static (script) |
| **D2 · Char Budget** | Anthropic red-line compliance (name / description / body lines) | Static (script) |
| **D3 · AP Defense** | Anti-pattern coverage; how many APs catch how many risks | Static (script) |
| **D4 · State Engineering** | SC-01~05 test pass rate | Live (E07 tests) |
| **D5 · Register** | E09 register consistency (70/30 rule) | Static (script) |
| **D6 · Packaging** | ZIP+`.skill` compliance, AP-34 defense | Static (script) |
| **D7 · Doc-Implementation** | Promise-implementation reconciliation (no orphan TODOs) | Static (script) |
| **D8 · External Dogfooding** | Differential against Anthropic Skills Spec; depreciation freshness | Static (script + timestamp) |
| **D9 · User Journey** | Playbooks/tools/examples coverage for beginner → expert | Static (script) |
| **D10 · Strategy** | L1 Strategic Court verdict (cards + critiques) | **Live (E10)** |

---

## §3 · Verdict Tier Definitions

```
Excellent (91-100):  Production-grade. Ship with confidence.
Pass     (81-90):    Functional. Ship with logged P1 warnings.
Block    (3+ red):   Even at perfect technical score, 3+ red cards from E10 = BLOCK.
                     Strategic-tier rebuild required.
Rebuild  (<81):      Technical score insufficient; not eligible to ship.
                     Major rework needed.
```

**The override rule**: card priority > score. A Skill scoring 95/100 technical but receiving 3 red cards from E10 = BLOCK, not Pass. This rule is non-negotiable.

---

## §4 · Examples

### Valid Example · Excellent verdict

```yaml
sqs_report:
  target:
    name: skill-forge
    version: "v1.0 · Genesis Edition · 2026-05"
    audit_date: "2026-05-17"
  dimensions:
    D1_authority: { score: 10, notes: "Master single-source-of-truth holds" }
    D2_char_budget: { score: 10, notes: "All Anthropic red lines clear" }
    D3_ap_defense: { score: 10, notes: "61 APs covered, three-tier blocking" }
    D4_state_engineering: { score: 10, notes: "SC-01~05 all pass" }
    D5_register: { score: 10, notes: "Primary R1 share 78%, pollution 4%" }
    D6_packaging: { score: 10, notes: "ZIP magic + .skill suffix verified" }
    D7_doc_impl: { score: 10, notes: "Zero promise-word orphans" }
    D8_dogfooding: { score: 10, notes: "Anthropic Spec 2026-04 differential clean; last_audit_at recent" }
    D9_user_journey: { score: 10, notes: "Beginner/intermediate/expert playbooks complete" }
    D10_strategy: { score: 5, source: "script-placeholder" }
  technical_subtotal: 90
  strategic_d10: 5
  total: 95
  verdict:
    tier: "Excellent"
    pass_threshold: 81
    excellence_threshold: 91
    override_rule: "card priority > score: 3+ red cards from E10 = Block regardless of total"
  e10_court_required: true
  e10_court_completed: true
  e10_red_card_count: 0
  d10_note: "needs E10 court for actual D10"
```

### Valid Example · Block verdict (card override)

```yaml
sqs_report:
  target: { name: example-skill, version: "v1.0", audit_date: "2026-05-17" }
  dimensions:
    D1_authority: { score: 10, notes: "..." }
    D2_char_budget: { score: 10, notes: "..." }
    # ... all D1-D9 score 10 ...
    D10_strategy: { score: 4, source: "live-e10-court" }
  technical_subtotal: 90
  strategic_d10: 4
  total: 94                       # Would be Excellent by score alone
  verdict:
    tier: "Block"                 # But 3+ red cards override
    override_rule: "card priority > score"
  e10_red_card_count: 4
```

### Invalid Example

```yaml
sqs_report:
  dimensions:
    D1_authority: 8.5                # FAILS: int required, not float
    D2_char_budget: { score: 12 }    # FAILS: max is 10
    # D3-D10 missing                  # FAILS: all 10 dimensions required
  total: 85
  # verdict missing                   # FAILS: verdict block required
```

---

## §5 · Validation Rules

- All 10 dimensions MUST be present
- Each dimension score MUST be int 0-10 (no fractions, no out-of-range)
- `technical_subtotal` MUST equal sum of D1-D9
- `total` MUST equal `technical_subtotal + strategic_d10`
- `verdict.tier` MUST be one of {Excellent, Pass, Block, Rebuild}
- If `e10_red_card_count` ≥ 3 → `verdict.tier` MUST be "Block" (override rule)

---

## §6 · Schema Versioning

| Version | Date | Change |
|---------|------|--------|
| 1.0 | 2026-05 | Initial Genesis Edition schema |

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：协议层 · SQS 输出 schema · schemas/sqs-output.schema　|　回主控校准 → SKILL.md
> 契约回执：已定 SQS 输出结构 → 下一步实现评分脚本 / 看 L1 报告 schema

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 要实现/查 SQS 评分逻辑 | → [`../scripts/calculate_sqs_score.py`](../scripts/calculate_sqs_score.py) |
| L1 法庭输出 schema | → [`l1-court-report.schema.md`](./l1-court-report.schema.md) |
| 实现评分脚本 | → [`../compilers/how-to-build-scripts.md`](../compilers/how-to-build-scripts.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

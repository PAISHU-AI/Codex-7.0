# Skill Depreciation · The Time Variable Protocol

> **Role**: Defines how Skills depreciate over time and when re-audit is mandatory. Implements the time variable `t` in PASTED's Skill Asset equation.
>
> **Read order**: On-demand · loaded during M4 Diagnose mode or scheduled re-audit cycles.

---

## §1 · The Asset-Depreciation Equation

From `references/knowledge-map.md`:

```
Skill Asset(t) = [Expert Knowledge(t) − Model Prior(t)] × Routing Quality × Usage Frequency
                                      ↑
                       Both terms drift over TIME.
```

Two depreciation forces:

```
Force 1 · Expert Knowledge decays (slowly)
  - Best practices evolve (frameworks update, standards shift)
  - Domain-specific knowledge has a half-life (legal: 2-5y; tech: 6mo-2y)

Force 2 · Model Prior grows (fast)
  - Base models improve rapidly
  - What was "expert-only" becomes "model-default"
  - The gap [Expert − Model] narrows automatically with each model generation
```

A Skill that is valuable today may be redundant in 6 months — not because the Skill got worse, but because the model got better at what the Skill commits.

---

## §2 · The Depreciation Schedule

| Skill type | Re-audit cycle | Auto-deprecate at |
|------------|----------------|-------------------|
| Highly model-adjacent (writing assistants, simple analyzers) | 3 months | 6 months without audit |
| Standard methodology Skills | 6 months | 12 months without audit |
| Stable-domain Skills (legal, regulated industries) | 12 months | 24 months without audit |
| Cross-domain mechanism Skills (TWR-equipped) | 6 months | 12 months without audit |

```
"Audit" = full M4 Diagnose run resulting in SQS report.
"Auto-deprecate" = automatic D8 (External Dogfooding) penalty
                   applies, signaling the Skill is stale.
```

---

## §3 · D8 Depreciation Penalty Formula

D8 (External Dogfooding) of SQS scoring incorporates depreciation:

```
D8_base_score = 10 × (compliance_with_anthropic_spec + diff_documented) / 2

D8_freshness_multiplier:
  ≤ re-audit cycle:        1.0   (no penalty)
  re-audit to auto-deprecate: 0.7  (warning territory)
  > auto-deprecate:        0.3   (severely stale)

D8_final = D8_base × D8_freshness_multiplier
```

Example: a methodology Skill last audited 18 months ago (well past 12-mo auto-deprecate):
- D8_base = 9/10
- D8_freshness_multiplier = 0.3
- D8_final = 9 × 0.3 ≈ 3/10

This 6-point drag pulls SQS below the 81 Pass threshold even if D1-D7 + D9-D10 are perfect.

---

## §4 · The Re-Audit Workflow

When `last_audit_at` exceeds the re-audit cycle:

```
Step 1 · Trigger
  - Calendar reminder OR
  - User reports stale behavior OR
  - Model upgrade announced (e.g., Claude 4.X → 5.X)

Step 2 · Run M4 Diagnose
  - Static + Live + Independent verdict + Historical (AP-56 order)

Step 3 · Compare verdicts
  - Previous audit's SQS vs current SQS
  - Three outcomes:
    a) SQS held or improved → bump metadata.last_audit_at; no rework
    b) SQS declined by ≤ 10 → trigger M7 Precision Refinement (minor patches)
    c) SQS declined by > 10 → trigger M3 Rebuild

Step 4 · Update metadata
  - metadata.last_audit_at: current date
  - CHANGELOG.md entry: "Re-audit completed, verdict: {outcome}"
```

---

## §5 · Model-Generation Triggers (special)

A new base model release is a depreciation accelerator:

```
When Anthropic releases a new major Claude generation:
  - All Skills enter "verify within 30 days" status
  - SQS D8 freshness multiplier temporarily applies 0.85 cap regardless of audit date
  - M4 Diagnose run prioritized for Skills with high model-prior overlap

After verification:
  - If Skill remains valuable (gap still exists) → bump last_audit_at, restore D8
  - If Skill is now redundant → DEPRECATE; archive to references/CHANGELOG-archive
```

This is the AP-55 R2 ("model prior covers ≥ 80%") check applied longitudinally — what was true at v1.0 may not be true at v2.0 of the model.

---

## §6 · Deprecation Workflow

When a Skill is declared obsolete:

```
Step 1 · Mark obsolete in SKILL.md metadata
  metadata.deprecated_at: "YYYY-MM-DD"
  metadata.deprecation_reason: "Model X.Y now covers the same domain"
  metadata.suggested_alternative: "use Prompt P / model M directly"

Step 2 · Update CHANGELOG.md
  Add entry with type: "deprecated"
  Move file historical entries to references/CHANGELOG-archive.md

Step 3 · Optionally remove from production
  Keep code in repo for historical reference
  Remove from active Skill registry (Anthropic platform settings)
```

Deprecation is NOT failure — it's evidence the model improved. A Skill retired gracefully is a Skill that did its job.

---

## §7 · The Anti-Pattern: Indefinite Skills

```
AP-55 extension: a Skill that has lived > 24 months without re-audit
   AND that operates in a fast-moving domain is itself a violation.

Long-uneraudited Skills:
  - Mislead users with stale information
  - Block the platform from routing to better alternatives
  - Consume description-budget that could go to fresh Skills
```

This is why `last_audit_at` is a required field in `skill-frontmatter.schema.md` — it makes depreciation visible.

---

## §8 · Cross-Reference

| Topic | File |
|-------|------|
| Skill Asset equation | `references/knowledge-map.md` §2 |
| SQS D8 dimension | `schemas/sqs-output.schema.md` |
| Frontmatter last_audit_at | `schemas/skill-frontmatter.schema.md` |
| AP-55 dual criteria | `compilers/how-to-design-engine-count.md` §2 |
| M4 Diagnose mode | `engines/e05-ct-scanner.md` |

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：共享层 · shared/skill-depreciation　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need to run a re-audit now | → [`../checklists/m4-audit-checklist.md`](../checklists/m4-audit-checklist.md) |
| Need D8 scoring details | → [`../schemas/sqs-output.schema.md`](../schemas/sqs-output.schema.md) |
| Anti-pattern context | → [`./anti-patterns.md`](./anti-patterns.md) (AP-55 extensions) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

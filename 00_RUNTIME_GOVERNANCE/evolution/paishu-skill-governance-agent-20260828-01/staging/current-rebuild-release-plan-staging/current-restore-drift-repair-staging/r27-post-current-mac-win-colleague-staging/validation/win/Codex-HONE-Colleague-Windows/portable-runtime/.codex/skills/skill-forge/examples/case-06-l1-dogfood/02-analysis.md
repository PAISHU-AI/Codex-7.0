# Stage 02 · Analysis · The Recursive E01-E02 Walk

> This stage is NOT a normal E01-E02. For M4 Diagnose mode, E01-E02 are
> replaced by the M4 protocol's Phase 1 setup. This stage documents that
> setup.

---

## §1 · M4 Audit Setup

```
Target identification:
  Target name:    skill-forge
  Target version: v1.0 Genesis Edition
  Target path:    (the directory containing the auditor)

Auditor mode: M4 Diagnose
Auditor entry: checklists/m4-audit-checklist.md
Auditor compliance prerequisite: AP-56 isolation procedure
```

---

## §2 · The AP-56 Isolation Protocol (Dogfood-Specific)

```
Standard M4 AP-56 protocol:
  Phase 1: Static scripts (mechanical, no judgment)
  Phase 2: Live semantic + E10 court (no history reference)
  Phase 3: Independent verdict (commit in writing)
  ━━━ BARRIER ━━━
  Phase 4: Historical archive consulted

Dogfood AP-56 protocol (STRICTER):
  Phase 1: Same
  Phase 2: Same, but L1 court ROLE-PLAYS with auditor stepping back
            ("speak AS Jobs would speak about THIS Skill, not as the
              auditor wishes to speak about it")
  Phase 3: Same, but verdict committed to SEPARATE file before any
            cross-reference
  ━━━ STRICTER BARRIER ━━━
  Phase 4: History optional; if dogfood is v1.0 there's no history

Compliance trace required for dogfood:
  - verdict_changed_after_history: must be N/A (no history at v1.0)
  - role_play_discipline_maintained: must be true
  - if verdict feels too generous to target → re-run mandatory
```

---

## §3 · Information Sufficiency (Trivially 100%)

```
Auditor has 100% access to target. Every file, every decision, every
trace. Sufficiency = 100%.

This is the OPPOSITE problem from external audits (where sufficiency
might be 60-70% from incomplete docs). Dogfood sufficiency is high but
brings its own risk: TOO MUCH context creates anchoring. The auditor
knows WHY each decision was made; this can rationalize defects as
"intentional".

The mitigation: AP-56 strict protocol, plus E10 role-play discipline.
```

---

## §4 · Paradigm Identification (of the Target)

```
skill-forge's own paradigm:
  - Primary: Engineering (deterministic processing of methodology → Skill)
  - Secondary: Educational (teaches users via playbooks + cases)
  - Tertiary: Strategy (L1 court is decision-support layer)

Hybrid declaration: Engineering + Educational, with Strategy sub-register
in audit components.

This hybrid declaration was made HONESTLY here. A self-flattering audit
might call skill-forge "purely engineering" (sounds rigorous) or "purely
educational" (sounds approachable). Calling it hybrid is more accurate
even if less marketable.
```

---

## §5 · The Special Concern · Self-Audit Yellow Card Quota

```
Auditor commits BEFORE Phase 2:

  "I will produce at least 2 yellow cards from the L1 court. If after
   strict role-play L1 returns < 2 yellows, I will rerun with stricter
   prompts. All-green output is REJECTED as AP-53 failure."

This quota is dogfood-specific. External audits accept whatever L1 honestly
produces. Dogfood DEMANDS >=2 yellows because we know the framework is
v1.0 and cannot be flawless.

Written commitment goes in a separate file before Phase 2 begins.
```

---

## §6 · Engine Pipeline (M4 Mode)

```
For M4 Diagnose, the active engine pipeline is:
  E05 CT-Scanner (in dogfood: scanning self)
  E10 Strategic Court (in dogfood: critiquing self)
  scripts/self_audit.py (already shown to fail 1/7 due to AP-35 false
                          positives — known issue, see retrospective)
  scripts/calculate_sqs_score.py (already shown to produce 83/100 prelim)

These run, then verdict committed, then this case studies the result.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-06-l1-dogfood/02-analysis　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| The actual run | → [`./03-execution.md`](./03-execution.md) |
| Skip to verdict | → [`./05-evaluation.md`](./05-evaluation.md) |
| Return to case | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

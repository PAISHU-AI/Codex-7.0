# Strategy-Type Paradigm Template

> Paradigm-specific guidance for Skills providing decision-support: tradeoff analysis, recommendation, scenario modeling.

---

## §1 · When to Pick Strategy Paradigm

```
Choose Strategy when:
  ✓ Output is reasoning + recommendation (not a finished artifact)
  ✓ User retains final decision; Skill informs it
  ✓ Quality judged by argument rigor + completeness of tradeoffs considered
  ✓ Inversion thinking is valuable ("what would make this fail?")

Don't pick Strategy when:
  ✗ Output is a finished artifact to use directly → Creative or Engineering
  ✗ Decision is trivial and Skill just announces it → Engineering
  ✗ User wants teaching, not advising → Educational
```

---

## §2 · Primary Register

```
Primary: R2 (Strategy)
Secondary acceptable: R1 (Engineering) for precise sub-points only — up to 20%

Pollution-word concerns:
  - R1 invaders: rigid precision where uncertainty should be acknowledged
    ("the answer is exactly..." in a domain with genuine ambiguity)
  - R3 invaders: dramatic flourishes ("imagine if...") in decision context
  - R5 invaders: salesmanship ("the obvious choice", "you'll love this")

Conditional/probabilistic phrasing is ACCEPTED in R2: "likely", "tends to",
"in most contexts". This is not hedging weakness; it's calibration.
```

See `references/register-glossary.md` §R2.

---

## §3 · Recommended Engine Pattern

```
Standard 7-engine A2 Strategy:
  E1 Frame Problem           (E01 + problem decomposition)
  E2 Generate Options         (enumerate alternatives)
  E3 Score Tradeoffs          (multi-dimension evaluation)
  E4 Inversion Check          (what could make each option fail)
  E5 Recommend                (with tradeoffs declared)
  E6 Audit Logic              (E05 CT-Scanner role)
  E7 L1 Court                 (E10 — Munger seat critical)

The defining engine is "Inversion Check" — Strategy Skills must
explicitly consider failure modes, not just successful paths.
```

---

## §4 · The Munger-Seat Centrality

Strategy Skills are uniquely dependent on the **Munger seat** of L1 court:

```
Munger asks: "What would make this recommendation BAD?"
              "What scenarios destroy this approach?"
              "What's the unconsidered downside?"

A Strategy Skill that survives only Jobs / Bezos / Naval praise is incomplete.
Munger's inversion is where Strategy Skills earn their keep.

Honest-reservation rule (AP-53) is therefore stricter for Strategy:
  At least one YELLOW from Munger seat is the minimum honest output.
  All-green Munger = AP-53 fired; re-run with sharper inversion.
```

---

## §5 · Strategy-Specific Anti-Patterns

| AP | Risk | Defense |
|----|------|---------|
| AP-53 (P0) | Mutual praise audit; one-sided tradeoff (no inversion) | E4 Inversion Check mandatory; Munger strict |
| AP-13 (P0) | Recommendation without evidence | Citation requirement in tradeoff scoring |
| Strategy-specific | Premature recommendation (skipping options enumeration) | E2 Generate Options must produce ≥ 3 alternatives |
| Strategy-specific | One-sided tradeoffs (only listing pros, not cons) | Score matrix requires both axes |

---

## §6 · The Three-Options Minimum Rule

```
A Strategy recommendation that compares only Option A vs Option B is
binary thinking — usually a sign that one option was foregone before
serious consideration.

Minimum 3 options. The third option may be:
  - "Don't act yet; gather more signal"
  - "Adopt the simplest version of A"
  - "Hybrid approach combining A and B"
  - A genuinely third alternative the user hadn't considered

Three options force genuine tradeoff thinking. Two options often collapse
into "I already decided; let me justify."
```

---

## §7 · Strategy Skill Examples

```
case-03: Architecture decision recorder (A2, 7 engines, R2 primary)

See examples/case-library.md for detailed walkthrough.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：模板层 · templates/strategy-type/README　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| L1 court Munger-seat details | → [`../../engines/e10-strategic-court.md`](../../engines/e10-strategic-court.md) |
| R2 register details | → [`../../references/register-glossary.md`](../../references/register-glossary.md) |
| Universal base skeleton | → [`../architectural-skill-base/README.md`](../architectural-skill-base/README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

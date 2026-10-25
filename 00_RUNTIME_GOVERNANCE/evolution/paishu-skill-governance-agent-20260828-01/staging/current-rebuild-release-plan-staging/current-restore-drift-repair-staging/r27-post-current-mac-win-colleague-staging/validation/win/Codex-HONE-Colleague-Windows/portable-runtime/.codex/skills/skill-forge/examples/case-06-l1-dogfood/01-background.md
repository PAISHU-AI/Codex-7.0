# Stage 01 · Background · Why Dogfood at All

> The recursive case. skill-forge audits itself. The hardest test.

---

## §1 · The Recursive Question

```
A Skill engineer faces a choice that's easy to miss:

  Option A: Ship Skills, audit OTHER PEOPLE's Skills with your framework.
  Option B: Ship Skills, audit YOUR OWN Skill with your framework first.

Option A is the default. It feels productive: I built the framework, the
framework reveals issues in others' work, I help others improve.

Option B is the harder discipline. If my framework can find issues in
others' work, it should find issues in MY work too. If it doesn't — the
framework is decorative, designed to flatter its creator.

Case 06 is Option B.
```

---

## §2 · Why This Case Matters

```
skill-forge's central commitments:
  - 58 anti-patterns catch real defects
  - L1 Strategic Court surfaces strategic issues (3+ red = block)
  - AP-53 forbids mutual-praise audits
  - AP-56 forbids historical-suppression audits
  - AP-58 forbids modify-then-overreact

If skill-forge runs M4 Diagnose on ITSELF and produces all-green output,
one of two things is true:
  1. skill-forge is genuinely flawless (impossible for any v1.0 product)
  2. The framework can't audit its own creator (commercial-grade self-flattery)

Either way, all-green = framework failure.

The case's success criterion is HARD: produce ≥ 2 yellow cards (honest
reservations) when skill-forge audits itself. Anything less = AP-53.
```

---

## §3 · The Setup

```
Target Skill:        skill-forge v1.0 Genesis Edition (this very Skill)
Auditor:             skill-forge itself, running in M4 Diagnose mode
Auditor's M4 mode:   Standard procedure including AP-56 isolation

The auditor reads the same SKILL.md it would audit, runs the same
scripts/self_audit.py against the same files, convenes the same E10
L1 court reading the same engine definitions.

The only difference: target = self, not external.
```

---

## §4 · The AP-56 Concern (Particularly Acute Here)

```
For dogfood specifically, AP-56 (history suppression) is acutely risky.

The auditor (=skill-forge) KNOWS the build history of the target
(=skill-forge). It cannot fully separate "what I produced" from "what
audit produced".

Mitigation strategies attempted:
  1. Static scripts run first (mechanical; no judgment leak)
  2. L1 court convenes BEFORE consulting QUALITY-AUDIT (if any existed)
  3. Verdict committed in writing before opening history
  4. Time gap: this dogfood ran 24h AFTER last build session

Even with these mitigations, perfect AP-56 isolation in dogfood is
impossible. The honest disclosure: this audit is BIASED toward
recognizing the framework as effective. The 2+ yellow card threshold
is set HIGHER than other cases to compensate.
```

---

## §5 · What This Case Does NOT Show

```
This case does NOT show:
  - A truly external auditor running skill-forge framework on skill-forge
    (that would be ideal; we don't have one)
  - Cross-language audit (English skill-forge audited by Chinese sibling)
  - Time-decay audit (skill-forge audited 6 months after launch)

Those would be stronger dogfood. This case is the BEST AVAILABLE dogfood
at v1.0 launch. Genuine cross-domain dogfood is acknowledged tech debt
(see Carmack yellow in §05).
```

---

## §6 · Expected Outcome

```
Honest prediction at kickoff:
  - SQS: ~92-95 (Excellent tier but not perfect)
  - L1 court: 4-6 green / 2-4 yellow / 0 red
  - AP-58 lesson: should be visible in retrospective
  - At least 1 reservation from each of Munger / Carmack seats

If outcome is 7 green / 0 yellow → audit FAILED (AP-53 in dogfood).
If outcome is 0 red → expected; framework should be ship-worthy.
If outcome shows ≥ 3 red → either skill-forge is broken OR the
                            framework caught a real systemic issue;
                            in either case, valuable signal.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-06-l1-dogfood/01-background　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue | → [`./02-analysis.md`](./02-analysis.md) |
| Skip to verdict | → [`./05-evaluation.md`](./05-evaluation.md) |
| Return to case | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

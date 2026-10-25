# User Checklist · Before You Ship

> Pre-shipping self-check from the USER's perspective.
> Different from `checklists/delivery-final-check.md` (engineering checks) —
> this one asks: would a real user actually want to use this Skill?

---

## When to Use This Tool

After E04 packaging completes, before announcing the Skill to users. The engineering quality is already verified by E04 + L1 court. This checklist confirms USER fit.

---

## The 7 User-Fit Questions

### Q1 · Would I (the user) recognize this Skill from its description?

```
Read your description fresh. Pretend you're seeing it for the first time.

Did you understand what the Skill does in 5 seconds?
  YES → pass
  NO  → description fails; revise per schemas/skill-frontmatter.schema.md

This is the Jobs-seat question: does the user GET it on first read?
```

### Q2 · Would I trust the output?

```
Look at a sample output (run E07 domain tests if you haven't).

Could you confidently send that output to a colleague / client / stakeholder
without first editing it?
  YES → pass
  NO  → identify what needs editing; that's still a defect

This is the Bezos-seat question: long-term trust is built one delivery at a time.
```

### Q3 · Would I invoke this again next week?

```
Think honestly: how often will you actually use this?

  ≥ once per week → pass (Skill is genuinely productive)
  ≥ once per month → pass with note (consider Lite tier)
  < once per month → AP-55 R1 fires; reconsider building at all
```

### Q4 · Would I recommend this to a peer?

```
Imagine showing this to a colleague in the same role.

Would you say:
  "Try this, it saves me hours" → pass
  "It's okay, not bad"           → marginal; investigate why "okay" not "great"
  "I built it but don't use it"  → ship-worthiness in question
```

### Q5 · Does it ask me too much?

```
Run E01 Stethoscope mentally on a fresh request.

How many clarification questions does the Skill typically ask?
  0-2 → pass (good intent capture)
  3   → marginal; AT THE LIMIT per Core_Principles
  4+  → fail; the Skill is offloading work to you
```

### Q6 · Does it refuse correctly when it can't help?

```
Ask the Skill a request that's intentionally out of scope.

What happens?
  Clean refusal with redirect → pass
  Vague response that doesn't help but doesn't refuse → fail (AP-44 risk)
  Confidently produces wrong output → fail (severe; AP-44 fired)
```

### Q7 · Does the output respect my time?

```
Look at typical output length and structure.

Is it:
  Right-sized for the task at hand? → pass
  Padded with ceremony (excessive caveats, restatements)? → fail (ceremony bloat)
  Too short to be useful (skeleton-y)? → fail (Lite tier shipping as Standard?)
```

---

## Pass/Fail Verdict

```
7/7 pass    → ship with confidence
5-6/7 pass  → ship-eligible; note the gaps for next iteration
3-4/7 pass  → DO NOT SHIP; route to M7 Precision or M3 Rebuild
0-2/7 pass  → reconsider whether to ship at all
```

---

## The Honest Cohabitation Test

```
Live with the Skill for 1 week before announcing it widely.

If after a week:
  - You're invoking it naturally (Q3 confirmed)
  - You're trusting its output (Q2 confirmed)
  - You haven't needed to manually edit defaults (Q1/Q5 confirmed)
  → ship to wider audience

If after a week you've drifted back to your old non-Skill method:
  → there's a defect the engineering audit missed
  → run M4 Diagnose with user perspective foregrounded
```

---

## Common User-Fit Failures

| Failure | Engineering metric that missed it | Why |
|---------|-----------------------------------|-----|
| Output trustworthy but too dense | E07 functional tests pass | Tests check correctness, not signal-to-noise |
| User invokes 1x/month not 1x/week | AP-55 R1 was 60% honest | Honesty about usage frequency is hard |
| Description seemed right but doesn't fire | E08 metrics looked decent | Eval set may not cover real user phrasing |
| Output sometimes great, sometimes off | Average SQS was 85 | Averages hide variance |

These are NOT bugs in the engineering audit. They're things the audit can't see — only USE can.

---

## Want more depth?

User-perspective principles live in `references/practice-handbook.md` §1 (Four Habits). Specific anti-patterns in `shared/anti-patterns.md`. The Jobs-seat philosophy in `engines/e10-strategic-court.md`.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：工具层 · tools/user-checklist　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| User-fit failure → diagnose | → [`../workflows/M4-diagnose-flow.md`](../workflows/M4-diagnose-flow.md) |
| User-fit failure → refine | → [`../workflows/M7-precision-flow.md`](../workflows/M7-precision-flow.md) |
| Best practices for user fit | → [`../references/practice-handbook.md`](../references/practice-handbook.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

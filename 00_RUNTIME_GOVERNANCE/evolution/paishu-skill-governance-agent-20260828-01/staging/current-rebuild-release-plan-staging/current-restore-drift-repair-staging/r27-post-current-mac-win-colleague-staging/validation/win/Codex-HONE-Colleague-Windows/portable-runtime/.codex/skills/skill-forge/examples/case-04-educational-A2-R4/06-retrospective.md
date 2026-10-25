# Stage 06 · Retrospective

> Honest reflection on the onboarding tutor build.

---

## §1 · Reservations

### Reservation 1 · I'd build level-specific paths FIRST, not retrofit

```
What we did: Built one universal engine pipeline; added junior/intermediate/
             senior calibration as a parameter.

What I'd do: Build 3 parallel paths from the start. Sharing engines forced
             the "multiple-choice insulting to seniors" surprise mid-build.
             Pre-existing 3 paths would have caught format mismatch earlier.

Cost: ~45 minutes retrofitting format-per-level.

Lesson: When a Skill MUST serve different audiences differently, build the
        audience-fork early. Retrofitting differentiation is harder than
        designing it in.
```

### Reservation 2 · I missed that 8% prefer pure-buddy

```
What we did: Assumed every hire would prefer Skill-augmented onboarding.

Reality: 8% of hires preferred no-Skill, pure-human onboarding. Introverts;
         comfort with one-on-one; cultural preferences.

What I'd do: Build "routing question" upfront: "Do you prefer to learn
             alongside an AI tutor, or in conversation with a person?"

This isn't a bug; it's user diversity the Skill didn't anticipate.

Cost: 1 quarter of deployment to discover (no immediate cost).
Lesson: When designing tools that change workflow, ASK about preference,
        don't assume universality.
```

### Reservation 3 · Exercises feel like quizzes, not problems

```
What we did: Exercises were closed-ended ("answer this multiple choice").

What Naval-seat caught: True learning friction is PROBLEM-SOLVING, not
                         testing.

What I'd do: Restructure exercises as small problems:
             - "Given this constraint, design X."
             - "If Y broke, how would you diagnose it?"

These are HARDER for the Skill to grade automatically. They require human
review. But they're how engineers actually learn.

Cost: Designing problem-style exercises is ~3x effort. Worth it.
Lesson: Educational Skills can drift toward easy-to-grade content. Push
        toward learning-effective content even when it's grading-harder.
```

---

## §2 · Surprises

### Surprise · Buddy capacity isn't free

```
Expected: Escalation to buddy when comprehension fails. Simple.
Reality:  Buddies are overloaded. The Skill's escalation occasionally
          waited 2-3 days for buddy response. Hire lost momentum.

Munger-seat surfaced this at L1. Real defect. v1.1 will add fallback:
  - First escalation: assigned buddy
  - 24h timeout: secondary buddy
  - 48h timeout: manager intervention
```

### Surprise · Senior hires WANT inversion-style checks

```
Expected: Inversion-check format would feel adversarial to seniors.
Reality:  Seniors REQUESTED inversion-style as default. ("That's how I'd
          check my own juniors.")

This was the easiest engineering win: the format change made senior
sessions strictly better with minimal effort.
```

---

## §3 · Near-Miss APs

```
AP-44 (force-output despite insufficiency):
  Almost let Skill produce content without level assessment when user
  rushed it. Iron rule held; level question asked. Worth the friction.

AP-49 (register drift):
  First draft of E03 had a few "exciting!" injections in concept blocks.
  R5 leakage. Caught by pollution scan. Removed.
```

---

## §4 · Net Outcome

```
Time:       ~3.5 hours build + ~1 hour audit + packaging
Final SQS:  95/100 Excellent
Deployment: 1 quarter live; 8 hires onboarded

Results vs prior:
  - Average onboarding time: 14 days → 9 days (35% reduction)
  - "Forgot half the material" follow-ups: down ~60%
  - Buddy time required: down ~50%

Worth it: yes. ROI within first 3 hires. Long-tail value from documented
          comprehension patterns (data for v1.1 improvements).
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-04-educational-A2-R4/06-retrospective　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue to hybrid case | → [`../case-05-creative-A3-R5/README.md`](../case-05-creative-A3-R5/README.md) |
| Compare with Strategy | → [`../case-03-strategy-A2-R3/06-retrospective.md`](../case-03-strategy-A2-R3/06-retrospective.md) |
| Return to case | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

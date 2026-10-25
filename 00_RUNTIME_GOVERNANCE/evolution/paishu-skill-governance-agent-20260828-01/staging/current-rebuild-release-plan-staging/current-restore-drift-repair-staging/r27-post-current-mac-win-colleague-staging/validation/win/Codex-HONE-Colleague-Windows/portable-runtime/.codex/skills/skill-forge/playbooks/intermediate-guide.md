# Intermediate Guide · From First Skill to Polished Production

> Role: Walks you from "shipped first Skill" to "production-grade Skill scoring SQS ≥ 81".
> Prerequisites: completed [`./beginner-guide.md`](./beginner-guide.md); shipped ≥ 1 Skill.
> Expected duration: 2-3 hours per Skill polish cycle.

---

## §1 · Where You Are

You're in this guide if:
- You've shipped at least one A2 Skill via beginner-guide
- It's working but you want it to be better
- You've experienced an L1 court yellow card that turned out to matter
- You want to add audit / register / dogfooding to your craft

---

## §2 · Where You're Going

```
End state:
  ✓ Skill scores SQS ≥ 81 (Pass threshold)
  ✓ L1 court has at least 1 honest yellow (AP-53 defense applied)
  ✓ Register coherence (R1-R5) explicitly chosen and enforced
  ✓ Anti-pattern P0 scan clean (0 P0 violations)
  ✓ You can explain WHY each engine is structured as it is, not just WHAT it does
```

---

## §3 · The Journey Map

```
Step 1 → Step 2 → Step 3 → Step 4 → Step 5 → Step 6 → END
M4        Address    Register   AP scan   M7         L1 strict
diagnose  yellows    coherence  pass      precision  re-audit
                                          refinement
```

---

## §4 · Per-Step Walkthrough

### Step 1 · M4 Diagnose your shipped Skill

**What you'll do**: run M4 on your shipped Skill. Get an honest assessment with AP-56 isolation.

**Why it matters**: you can't polish without first knowing what's rough. The static + live + verdict (before history) sequence ensures honest assessment.

**Reference**: `workflows/M4-diagnose-flow.md` for the full protocol with AP-56 barrier.

**Common mistake**: skipping M4 and going straight to "fix what feels wrong". That's reactive (AP-58 pendulum risk). M4 first, then surgical fixes.

**Time estimate**: 30 minutes.

### Step 2 · Address the yellow cards

**What you'll do**: take the L1 court yellow cards from M4. For each yellow, decide: fix, defer, or accept.

**Why it matters**: yellows are signal. Ignoring them is AP-53 deferred to next iteration. Triaging them is engineering discipline.

**Reference**: `references/practice-handbook.md` §4 "Communication with Users".

**Common mistake**: trying to flip all yellows to green in one pass. Don't — that's AP-58 (overreaction). Pick the 2-3 highest-value yellows. Defer the rest with documentation.

**Time estimate**: 30-60 minutes depending on yellow count.

```
For each yellow:
  Q: Is this a real defect or a stylistic preference of a court seat?
  Q: If real, can it be fixed in <20 line changes (M7 scope)?
  Q: If yes → queue for Step 5 M7 work
  Q: If no  → document in CHANGELOG as known tech debt
```

### Step 3 · Explicit register coherence

**What you'll do**: pick the primary register for your Skill (R1-R5). Load that chapter from `references/register-glossary.md`. Run E09 against your produced text.

**Why it matters**: AP-49 (register drift) is subtle. A Skill that mixes R1 engineering with R5 commercial intensifiers is a Skill nobody trusts.

**Reference**: `references/register-glossary.md` (load only your chapter).

**Common mistake**: assuming your Skill is "tone-neutral". There's no such thing. Your Skill has a register whether you chose one or not. Choose deliberately.

**Time estimate**: 20-30 minutes.

```
Decision flow:
  Engineering / API / code / data    → R1
  Decision support / strategy / ADR  → R2
  Creative / writing / generation    → R3
  Teaching / onboarding / tutorial   → R4
  Marketing / sales / persuasion     → R5 (rare; usually subordinate)
```

### Step 4 · Anti-pattern P0 scan

**What you'll do**: run `checklists/ap-scan-checklist.md`. Walk through all 61 anti-patterns by tier. P0 must be 25/25 clear before shipping production-grade.

**Why it matters**: P0 is the delivery-blocking quartet. Anything P0 will cost users badly. Catch them here, not in production.

**Reference**: `shared/anti-patterns.md` for full definitions; `checklists/ap-scan-checklist.md` for systematic walkthrough.

**Common mistake**: rushing the AP scan. Each AP takes seconds to evaluate; the full 61 takes ~20 minutes. Spending less time = false negatives.

**Time estimate**: 20-30 minutes.

### Step 5 · M7 Precision refinement

**What you'll do**: apply the fixes from Step 2 (yellows) + Step 4 (P0 violations) via M7. Small, surgical patches.

**Why it matters**: M7 enforces scope discipline (≤ 20 lines across ≤ 5 files). If your refinements exceed M7 scope → switch to M3 Rebuild, don't bloat M7.

**Reference**: `workflows/M7-precision-flow.md` for full protocol including AP-58 cooldown.

**Common mistake**: while-I'm-here additions ("let me also touch this engine while M7 is running"). AP-58 watches for this; 3+ structural changes triggers cooldown.

**Time estimate**: 30-90 minutes depending on patch count.

### Step 6 · L1 strict re-audit

**What you'll do**: re-run E10 L1 court in strict mode. The strict-mode check is harsher (mobile seat domain-specific, AP-53 trip wire tighter).

**Why it matters**: confirms the M7 fixes actually moved the needle and didn't introduce new issues.

**Reference**: `engines/e10-strategic-court.md` for strict-mode details.

**Common mistake**: declaring victory when strict mode returns 6 green 1 yellow. That's actually the IDEAL output (honest reservation preserved). All-green strict-mode is AP-53 territory — re-run.

**Time estimate**: 20-30 minutes.

---

## §5 · Verification

```
You've completed this guide successfully if:

  ☐ M4 Diagnose ran with AP-56 isolation (verdict committed before history)
  ☐ Yellow cards from M4 are: fixed (M7) OR deferred (documented) OR accepted (justified)
  ☐ Primary register explicitly chosen; E09 pollution scan clear
  ☐ All 25 P0 anti-patterns: 25/25 clear
  ☐ M7 changes within scope (no AP-58 cooldown triggered)
  ☐ Strict-mode L1 returns ≥ 1 yellow (honesty floor) and 0 red
  ☐ Final SQS ≥ 81
```

If any fail → identify which step needs revisiting.

---

## §6 · Next Tier

```
When you're ready for more:
  → expert-guide.md (cross-domain mechanisms, A3 tier, dogfood cases)

The right time to move to expert:
  - You've polished 3+ Skills to ≥ 81 SQS
  - You're encountering cross-domain requirements (external APIs, multi-platform)
  - You want to handle TWR / mechanisms / multi-mode complexity
  - You're considering producing case studies (examples/case-XX-*)
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：手册层 · playbooks/intermediate-guide　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Ready for cross-domain + A3 | → [`./expert-guide.md`](./expert-guide.md) |
| Stuck on M4 isolation | → [`../workflows/M4-diagnose-flow.md`](../workflows/M4-diagnose-flow.md) |
| M7 cooldown triggered | → [`../workflows/M7-precision-flow.md`](../workflows/M7-precision-flow.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

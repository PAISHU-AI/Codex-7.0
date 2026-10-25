# Beginner Guide · From Zero to First Working Skill

> Role: Walks first-time users through producing their first A2 Skill.
> Prerequisites: have read [`./decide-or-not.md`](./decide-or-not.md) and decided YES.
> Expected duration: 60-90 minutes for first Skill.

---

## §1 · Where You Are

You're in this guide if:
- You've never produced a Skill with skill-forge
- You have raw material (Prompt / SOP / methodology) but no architectural form
- You want a working A2 Skill on the other side, not just understanding

---

## §2 · Where You're Going

```
End state of this guide:
  ✓ One A2-tier Skill that loads and triggers correctly
  ✓ SQS score ≥ 70 (Lite acceptable) or ≥ 81 (Standard preferred)
  ✓ At least 1 round of L1 court completed (if M1 Standard or above)
  ✓ Packaged as .skill file
  ✓ You understand what each engine did in your case
```

The goal isn't a perfect Skill — it's a SHIPPED Skill that you understand. Refinement happens later (intermediate-guide.md).

---

## §3 · The Journey Map

```
Step 1 → Step 2 → Step 3 → Step 4 → Step 5 → END
Gather    Phrase    Run M1    Review    Apply
material  request   build     output    & ship
```

---

## §4 · Per-Step Walkthrough

### Step 1 · Gather your raw material

**What you'll do**: collect everything you have about the methodology / process / task you want to systematize. Don't edit it; just gather.

**Why it matters**: skill-forge's E01 Stethoscope captures expert knowledge from raw material. The richer your material, the less you'll be asked to clarify.

**Reference**: see `engines/e01-stethoscope.md` for what E01 looks for.

**Common mistake**: editing the material to "make it look clean" first. Don't — that erases the messiness that contains expert knowledge.

**Time estimate**: 10-20 minutes.

```
What counts as raw material:
  ✓ Prompts you've used and refined
  ✓ SOPs / runbooks / playbooks (your team's or your own)
  ✓ Methodology docs / framework notes
  ✓ Email threads where you explained "how I do X"
  ✓ Slack conversations with your "thought process"
  ✓ Hand-written notes from when you solved this last
  ✓ Existing tools / templates you keep using
```

### Step 2 · Phrase your request

**What you'll do**: write a single, clear sentence to skill-forge stating what you want.

**Why it matters**: a well-phrased request reduces clarification rounds. Vague requests trigger E01 to ask 1-3 questions; specific requests can skip clarification.

**Reference**: see `references/faq.md` "What tier should I target?" for typical phrasings.

**Common mistake**: over-specifying — listing every detail. Don't. Specify the WHAT; let E02 decide the HOW.

**Time estimate**: 5 minutes.

```
Good phrasings:
  ✓ "Create an A2 Skill that helps me write productivity blog posts in my voice"
  ✓ "Build a Skill that turns this customer-support SOP into an architectural form"
  ✓ "Forge a Skill for code-review feedback based on this methodology"

Avoid:
  ✗ "Help me with content"  (too vague)
  ✗ "Build me a Skill with E1=intent, E2=parsing, E3=generation..." (over-specifying)
  ✗ "Just make something good" (no direction)
```

### Step 3 · Run M1 Create

**What you'll do**: paste your raw material + your request to skill-forge. Let it run.

**Why it matters**: M1 is the most-used mode. The pipeline runs E01 → E02 → AP-55 check → E03 → E09 → E10 court → E04 packaging.

**Reference**: see `workflows/M1-create-flow.md` for the full diagram.

**Common mistake**: interrupting mid-pipeline to redirect. Let M1 finish; redirect via M7 Precision afterward if needed.

**Time estimate**: 15-60 minutes depending on tier.

```
What to expect during M1:
  - 0-3 clarification questions from E01 (none if material is rich)
  - AP-55 dual-criteria reasoning shown (you may see "downgrading from 7 to 5 engines")
  - L1 Strategic Court output: 7 seats with cards (mostly green, possibly 1 yellow)
  - Final SQS score (typical first-time: 75-85)
  - .skill file produced
```

### Step 4 · Review the output

**What you'll do**: open the `.skill` (it's a ZIP — extract or list contents). Read SKILL.md. Skim 1-2 engine files. Check the L1 court report.

**Why it matters**: understanding what was built is the only way to know whether to ship.

**Reference**: `tools/user-checklist.md` runs the 7-question user-fit check.

**Common mistake**: shipping without reading the L1 court output. The yellow cards are the most-valuable signal.

**Time estimate**: 10-15 minutes.

```
What to look for:
  ✓ Description (in frontmatter): does it match what you intended?
  ✓ Engine files: do their roles make sense to you?
  ✓ L1 court: are the yellow cards real issues you can live with?
  ✓ SQS score: above your acceptance threshold?
```

### Step 5 · Apply and ship

**What you'll do**: run `tools/user-checklist.md` 7 questions. If satisfied, register the Skill (per Anthropic platform docs).

**Why it matters**: shipping = closing the loop. A Skill in your dist/ folder that's never registered isn't a Skill — it's a file.

**Reference**: see `tools/quick-start-card.md` "What You'll Get" for the file inventory.

**Common mistake**: deferring "I'll ship it later" indefinitely. Ship today; iterate next week.

**Time estimate**: 5-10 minutes.

---

## §5 · Verification

```
You've completed this guide successfully if:

  ☐ You have a .skill file on disk
  ☐ scripts/self_audit.py reports passing (or fails with documented reasons)
  ☐ scripts/calculate_sqs_score.py shows SQS ≥ 70 (Lite) or ≥ 81 (Standard)
  ☐ L1 Strategic Court report exists (M1 Standard+ required)
  ☐ tools/user-checklist.md returns 5+/7 pass
  ☐ You can explain what each engine in your Skill does
```

If any fail → identify which step in §4 needs revisiting.

---

## §6 · Next Tier

```
When you're ready for more:
  → intermediate-guide.md (polishing toward production grade)
  → expert-guide.md (cross-domain mechanisms, multi-mode systems)

The right time to move to intermediate:
  - You've shipped 2-3 Skills
  - You've experienced an L1 court yellow that mattered
  - You want to add register / audit / dogfooding to your work
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：手册层 · playbooks/beginner-guide　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Ready for polish + audit | → [`./intermediate-guide.md`](./intermediate-guide.md) |
| Stuck on specific step | → [`../references/faq.md`](../references/faq.md) |
| Need quick reference | → [`../tools/quick-start-card.md`](../tools/quick-start-card.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

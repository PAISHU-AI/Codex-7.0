# M7 Precision Refinement Workflow · Surgical Small Changes

> **Role**: Detail workflow for M7 Precision Refinement mode. Surgical changes to a working Skill. **MUST enforce AP-58 cooldown protocol** when structural changes accumulate.
>
> **Read order**: On-demand · loaded when M7 is the active mode.

---

## §1 · Mode Overview

M7 is the smallest-blast-radius mode. Used when:
- M4 returned "Conditional Pass" (yellow cards, not red)
- Specific identified defects need scalpel-precision fixes
- AP-58 risk needs explicit management (the previous M7 left pendulum residue)

```
Working Skill → M7 → Refined working Skill
              (small patches, no structural rebuild)
```

If changes are larger than scalpel-scope → M3 Rebuild is appropriate instead. Don't use M7 for sweeping changes; that's M3's job.

---

## §2 · The Main Diagram (with AP-58 Cooldown)

```mermaid
graph TD
  Start([User Request:<br/>refine/polish skill]) --> CD{AP-58 cooldown<br/>check}
  CD -->|>=3 changes<br/>in 7 days| Cool[24h cooldown<br/>required]
  CD -->|safe| E06[E06 Microscope<br/>scalpel scope]
  Cool --> Justify[Reverse-justify<br/>each prior change]
  Justify --> ConfirmU{User confirms<br/>still wants M7?}
  ConfirmU -->|yes| E06
  ConfirmU -->|no| Defer[Defer M7]

  E06 --> Diff[Build diff vs current<br/>scope = small]
  Diff --> Apply[Apply patches]
  Apply --> E04_Re[E04 Gates re-run<br/>on changed paths only]
  E04_Re -->|pass| Ship([Refined .skill])
  E04_Re -->|fail| Revert[Revert; investigate]

  classDef cooldown stroke:#a00,stroke-width:2px
  class CD,Cool,Justify cooldown
```

---

## §3 · The AP-58 Cooldown Protocol

```
DEFINITION:
  AP-58 = modify-then-overreact pendulum.
  Triggered when ≥ 3 STRUCTURAL changes occur in a 7-day window
  without intervening stabilization.

WHAT COUNTS as structural change:
  - Engine count changed
  - Paradigm changed
  - Major routing logic rewritten
  - SKILL.md description rewritten
  - New required-tier file added/removed
  - Anti-pattern list significantly expanded/contracted

WHAT DOES NOT COUNT:
  - Typo fixes
  - Sentence rewording
  - Cross-reference target adjustments
  - Single anti-pattern entry refined

When AP-58 fires:
  1. HALT current M7 request
  2. Pause for 24 hours minimum
  3. Reverse-justify EACH prior change in writing
  4. If justification fails for any change → REVERT that change first
  5. After cooldown: user re-confirms M7 is still desired
  6. Proceed only with explicit confirmation
```

---

## §4 · Node-by-Node Narration

### CD · AP-58 cooldown check
Runs FIRST. Examines CHANGELOG.md for recent structural changes:
- Count changes within the last 7 days
- If ≥ 3 → cooldown branch
- If <3 → proceed to scalpel scope

This is a procedural barrier; AI cannot rationalize past it.

### Cooldown branch (when AP-58 fires)
- 24h delay (real wall-clock; not "until next session")
- Each of the 3+ prior changes gets reverse-justification:
  - "Why was this change made?"
  - "Did it solve the problem it claimed to?"
  - "Did it create new problems?"
- Changes failing justification get REVERTED before M7 proceeds

### E06 Microscope (scalpel)
Operates with strict scope discipline:
- Single defect at a time
- Smallest patch that resolves the defect
- No "while I'm here, let me also..." (that's AP-58 territory)
- Each patch independently committed

### Diff vs current
Before applying:
- Compute exact line-level diff
- Confirm diff is small (typical M7: <20 lines changed across <5 files)
- If diff exceeds threshold → switch to M3 Rebuild

### Apply patches
Apply one at a time. Between patches:
- Re-run scripts/self_audit.py to confirm no regressions
- Re-run scripts/calculate_sqs_score.py to confirm no D-dimension drops

### E04 Gates re-run (changed paths only)
Don't re-run full E04 if only 3 files changed. Run gates on changed paths + global P0 scan. Reduces audit cost while preserving safety.

---

## §5 · The "Should This Be M7 or M3?" Decision

```
Is the change set:
  - ≤ 20 lines across ≤ 5 files? → M7
  - 21-100 lines across 6-15 files? → still M7 maybe; consult risk
  - > 100 lines OR > 15 files? → M3 instead

Is any change structural (per §3 definition)?
  - 1-2 structural → M7 if within 7-day budget; cooldown if not
  - 3+ structural → AP-58 cooldown REQUIRED, then maybe M3

When in doubt, M3. M7's safety relies on small scope; M3's safety
relies on full re-audit. A "large M7" loses both.
```

---

## §6 · Failure Modes

| Failure | Recovery |
|---------|----------|
| Cooldown skipped | Forbidden; restart with cooldown enforced |
| Justification of prior changes fails | Revert that change before proceeding |
| Patch breaks D-dimension score | Revert; investigate root cause |
| Diff exceeded threshold mid-patch | Switch to M3 Rebuild |
| E04 changed-path scan misses regression | Run full E04 next time; investigate gap |

---

## §7 · Output Milestones

```
After AP-58 check (no cooldown) → Proceed indicator
After cooldown (if triggered)   → Justified-prior-changes log + user re-confirmation
After E06 scope                 → Defect-to-patch mapping (1:1)
After diff verification         → Size confirmation (within M7 threshold)
After patch application         → Updated files + regression-free verdict
After E04 re-run                → Pass on changed paths + global P0 clear

Deliverable: same Skill, refined; new patch-level version (v1.0.1, etc.)
CHANGELOG entry: type "modified", target list, AP-58 cooldown trace if applicable
```

---

## §8 · The Restraint Discipline

```
M7's value comes from its restraint.

The temptation: "while I'm refining this engine, I'll also touch this
adjacent engine that I noticed isn't quite right..."

The reality: that adjacent engine is a separate refinement. Combining
them creates ambiguity about WHAT actually solved the original
defect, and increases the 7-day structural-change counter toward
AP-58 trigger.

M7's discipline: one defect, one patch, one CHANGELOG entry. Then stop.
If more remains: queue for the next M7, or upgrade to M3 if accumulating.
```

This is the discipline AP-58 enforces. Without it, M7 becomes M3 with worse safety.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：流程层 · workflows/M7-precision-flow　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Patches accumulated — switch to rebuild | → [`./M3-rebuild-flow.md`](./M3-rebuild-flow.md) |
| Pre-M7 diagnosis needed | → [`./M4-diagnose-flow.md`](./M4-diagnose-flow.md) |
| AP-58 deep definition | → [`../shared/anti-patterns.md`](../shared/anti-patterns.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

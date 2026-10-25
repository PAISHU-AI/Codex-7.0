# M3 Rebuild Workflow · Reconstructing an Existing Skill

> **Role**: Detail workflow for M3 Rebuild mode. Re-casts an existing Skill from scratch, preserving lineage but rewriting architecture.
>
> **Read order**: On-demand · loaded when M3 is the active mode.

---

## §1 · Mode Overview

M3 is the heaviest mode. Used when:
- An existing Skill is structurally broken (M5 Debug insufficient)
- Cross-lineage re-cast required (e.g., translate to different language; switch paradigm)
- L1 court returned 3+ red cards on a prior version
- AP-55 over-architecting needs structural undo

```
Existing Skill (broken / outdated / paradigm-shift) → M3 → New Skill (.skill)
                                                          (lineage preserved)
```

---

## §2 · The Main Diagram

```mermaid
graph TD
  Start([User Request:<br/>rebuild/recast skill]) --> Diagnose[Optional pre-M4<br/>understand defects]
  Diagnose --> E01[E01 Stethoscope<br/>re-capture intent + lineage]
  E01 --> Lineage[Lineage preservation:<br/>extract expert knowledge<br/>from existing Skill]
  Lineage --> E02[E02 Surveyor<br/>new paradigm + engine count]
  E02 --> AP55{AP-55 dual<br/>criteria}
  AP55 -->|pass| E03[E03 5-Pass<br/>fresh production]
  AP55 -->|downgrade| E03

  E03 --> Diff[Diff vs original<br/>knowledge-preservation check]
  Diff -->|gaps found| Restore[Restore dropped<br/>expert content]
  Restore --> E03
  Diff -->|complete| E09[E09 Register]

  E09 --> Court[E10 L1 Court<br/>strict mode]
  Court --> Gates[E04 Gates<br/>+ packaging]
  Gates --> Ship([New .skill])

  classDef heavy fill:#ffe
  class Lineage,Diff,Restore heavy
```

---

## §3 · Node-by-Node Narration

### Optional pre-M4 Diagnose
M3 typically runs after M4. The M4 verdict identifies WHY rebuild is needed. Skipping pre-M4 risks rebuilding without understanding what was wrong — the new version may inherit old defects.

### E01 Stethoscope (lineage-aware)
Beyond standard Q1-Q4, M3 adds:
- What worked in the original Skill (preserve)
- What failed (avoid recurrence)
- What the new paradigm should solve that the original did not

### Lineage Preservation
Critical M3-specific step. Extract from the original:
- Expert-exclusive knowledge inventory (must port forward 100%)
- Successful design decisions (anchors)
- Honest-reservation history (don't repeat past mistakes)

This is THE step where M3 differs from M1. Skipping it = AP-58 over-correction risk (throwing out good with bad).

### E02 Surveyor (with re-cast option)
Same as M1, but:
- May select a DIFFERENT paradigm if the original was wrong
- Engine count may decrease (AP-55 cleanup) or increase (genuine new requirement)
- Tier may shift (often Pro for serious rebuilds)

### E03 5-Pass + Diff check
Standard 5-Pass production, with one added safeguard:
- After each pass, compare output against original's expert-knowledge inventory
- If items missing → restore before proceeding
- This prevents zero-compression failures during rebuild

### E10 Strict Mode
L1 court runs in strict mode for M3 (vs default mode for M1):
- Mobile seat MUST be domain-specific (not default Carmack)
- AP-53 trip wire even tighter (no "first version always wins" sympathy)
- AP-58 check: were structural changes justified, or pendulum?

---

## §4 · Decision Points

| Decision node | M3-specific concern |
|---------------|---------------------|
| Paradigm shift? | Original was Creative; rebuild as Strategy — requires explicit justification |
| Engine count change? | If decreasing → AP-55 (good); if increasing → must justify (AP-58 risk) |
| Diff completeness | Did we preserve everything? Zero items dropped from expert inventory? |
| AP-58 cooldown | If M3 happens within 7 days of last M3/M7 → mandatory 24h cooldown first |

---

## §5 · The AP-58 Cooldown Trigger

```mermaid
graph TD
  M3Start([M3 request received]) --> Check{Last structural<br/>change date?}
  Check -->|>7 days ago| Proceed[Proceed normally]
  Check -->|<=7 days| Count{Structural changes<br/>in last 7 days?}
  Count -->|<3| Proceed
  Count -->|>=3| Cooldown[24h cooldown<br/>required]
  Cooldown --> Justify[Write reverse<br/>justification]
  Justify --> Review{User confirms?}
  Review -->|yes| Proceed
  Review -->|no| Defer[Defer M3]

  classDef warn stroke:#a00,stroke-width:2px
  class Cooldown,Justify warn
```

3+ structural changes in 7 days = pendulum behavior. 24h cooldown + written justification of EACH change forces sober reconsideration.

---

## §6 · Failure Modes

| Failure | Recovery |
|---------|----------|
| Lineage preservation gap | Halt; re-do expert-knowledge extraction |
| Diff check shows dropped content | Restore; re-run E03 affected Pass |
| L1 strict mode 3+ red | M3 itself failed; reconsider whether to abandon original Skill entirely |
| AP-58 cooldown skipped | Forbidden; revert and wait |
| Paradigm shift not justified | Document reasoning; if can't justify → keep original paradigm |

---

## §7 · Output Milestones

```
After E01 → Intent dossier WITH lineage notes
After Lineage step → Expert-knowledge inventory from original Skill
After E03 → New files written; diff vs original validated
After E09 → Register applied
After E10 strict → L1 verdict (typically harsher than M1)
After E04 → Packaged .skill; CHANGELOG entry records re-cast

QUALITY-AUDIT entry: M3 reason + paradigm shift (if any) + lineage trace
CHANGELOG entry: type "modified" at architecture level, plus "added" for new structure
```

---

## §8 · The skill-forge Case

skill-forge itself was produced via M3 from skill-builder-agent. The case is documented in `examples/case-06-l1-dogfood/` (Phase 7). This demonstrates that M3 can produce a new Skill (skill-forge English) while preserving lineage (skill-builder-agent Chinese sibling) — both archives coexist.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：流程层 · workflows/M3-rebuild-flow　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Pre-M3 diagnosis needed | → [`./M4-diagnose-flow.md`](./M4-diagnose-flow.md) |
| AP-58 cooldown details | → [`./M7-precision-flow.md`](./M7-precision-flow.md) |
| Lineage example | → `examples/case-06-l1-dogfood/` (Phase 7) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

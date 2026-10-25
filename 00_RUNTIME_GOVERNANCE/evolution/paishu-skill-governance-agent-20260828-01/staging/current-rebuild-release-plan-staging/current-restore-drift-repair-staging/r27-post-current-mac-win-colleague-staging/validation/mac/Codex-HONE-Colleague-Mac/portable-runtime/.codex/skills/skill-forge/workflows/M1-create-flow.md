# M1 Create Workflow · From Raw Material to Shipped Skill

> **Role**: Detail workflow for M1 Create mode. Shows the path from user-provided raw materials (Prompt / SOP / methodology / pure-intent) to a shipped `.skill` package.
>
> **Read order**: On-demand · loaded when M1 is the active mode.

---

## §1 · Mode Overview

M1 builds a new Skill from raw materials. Compared to M3 (Rebuild), M1 starts from scratch — no existing Skill structure to preserve. Compared to M2 (Upgrade), M1 produces the full architectural set on the first pass.

```
Raw input → M1 → Production-grade Skill (.skill)
```

---

## §2 · The Main Diagram

```mermaid
graph TD
  Start([User Request:<br/>create/build/forge skill]) --> E01[E01 Stethoscope<br/>Q1-Q4 intent capture]
  E01 --> Suff{Sufficiency check}
  Suff -->|>=70%| E02[E02 Surveyor<br/>paradigm + engine count]
  Suff -->|50-69%| MVP[MVP mode<br/>Lite tier]
  Suff -->|<50%| Halt[Halt: clarify<br/>max 3 questions]
  MVP --> E02

  E02 --> AP55{AP-55<br/>dual criteria}
  AP55 -->|pass| E03[E03 Crystallizer<br/>5-Pass production]
  AP55 -->|downgrade| E03
  AP55 -->|refuse| ToPrompt[Recommend Prompt instead]

  E03 --> E09[E09 Register pass]
  E09 --> Court[E10 L1 Court<br/>7-seat audit]
  Court --> Gates[E04 4 Gates<br/>+ L1/L2/L3 packaging]
  Gates --> Ship([.skill shipped])

  classDef halt fill:#fdd,stroke:#a00
  classDef pass fill:#dfd
  class Halt,ToPrompt halt
  class Ship pass
```

---

## §3 · Node-by-Node Narration

### E01 Stethoscope
Captures user intent via Q1-Q4 internal walk (literal want, deep want, hidden constraints, likely failure points). Classifies raw material type: prompt / agent-spec / methodology / SOP / pure-intent / existing-skill. Computes information sufficiency score.

### Sufficiency check
- ≥ 70%: proceed at Standard tier
- 50-69%: route through MVP-mode (Lite tier delivery with documented assumptions)
- < 50%: HALT; ask at most 3 clarification questions before continuing

### E02 Surveyor
Consults `shared/architecture-gallery.md` to pick paradigm (Creative / Engineering / Strategy / Educational). Picks engine count from {3, 5, 7, 9, 12+}. Runs AP-55 dual-criteria self-check.

### AP-55 dual criteria
Two-layer check defined in `compilers/how-to-design-engine-count.md` §2:
- R1/R2 red lines (usage frequency / model-prior coverage)
- C1/C2/C3 vote layer
- 2+ votes fail → downgrade one tier
- Red line fails → refuse Skill, recommend Prompt

### E03 Crystallizer (5-Pass)
1. Skeleton first (all stubs with frontmatter only)
2. Master crystallization (SKILL.md)
3. Engine modules
4. Shared + references
5. Cross-reference verification

### E09 Register
Loads only the active register's chapter from `references/register-glossary.md`. Enforces 70/30 dominance. Scans for pollution words.

### E10 L1 Court
Convenes 7 seats (Jobs / Bezos / Munger / Linus / Naval / Drucker + Carmack mobile). Each cites specific Skill content. Card distribution recorded.

### E04 4 Gates + Packaging
- Gate 1: required tier files present
- Gate 2: P0 AP scan clear
- Gate 3: format + style compliance
- Gate 4: L1/L2/L3 packaging via `scripts/package_skill.py`

---

## §4 · Decision Points

| Decision node | Branches | Anti-pattern if mis-routed |
|---------------|----------|---------------------------|
| Sufficiency check | ≥70 / 50-69 / <50 | AP-44 (force-output despite insufficiency) if <50% but proceeded anyway |
| AP-55 vote | pass / downgrade / refuse | AP-55 itself (over-architecting) |
| AP-55 red-line | pass / refuse-recommend-Prompt | AP-55 R1/R2 hard failure |
| L1 card distribution | ≥1 yellow / all-green | AP-53 (mutual praise) if all-green on non-trivial Skill |
| L1 red count | <3 / ≥3 | Card priority > score: ≥3 red = BLOCK |

---

## §5 · Failure Modes & Loopbacks

```mermaid
graph TD
  AnyFail[Failure detected] --> Identify{Identify failure type}
  Identify -->|sufficiency <50%| Q[Halt + 3 questions]
  Identify -->|AP-55 vote 2+| D[Downgrade tier]
  Identify -->|AP-55 red line| RP[Refuse + recommend Prompt]
  Identify -->|Pass 5 broken ref| Fix[Fix references]
  Identify -->|E10 3+ red cards| Rebuild[Restart M3]
  Identify -->|E04 P0 scan fail| Engine[Return to engine]
  Identify -->|Packaging L1/L2/L3| Repack[Rebuild package]

  classDef recovery fill:#ffe
  class Q,D,RP,Fix,Rebuild,Engine,Repack recovery
```

---

## §6 · Output Milestones

```
After E01 → Intent dossier (Q1-Q4 + raw-material type + sufficiency)
After E02 → Paradigm + engine count + tier decision (with AP-55 trace)
After E03 → All files written (skeleton + master + engines + shared + references)
After E09 → Register-coherent (R1-R5 chapter applied, pollution scanned)
After E10 → L1 court report (7 seats + cards + sharp critiques)
After E04 → Packaged .skill with L1/L2/L3 verification

Compliance trace at each milestone captures decisions for later audit.
```

---

## §7 · Tier-Specific Variants

| Tier | M1 variant |
|------|-----------|
| Lite (sufficiency 50-69%) | Skip workflows/, examples/, deep playbooks. Delivery Assumption Doc required. |
| Standard (sufficiency ≥70%) | Full pipeline as diagrammed. |
| Pro (high-stakes context) | + 6 examples + full evals/ + Carmack seat replaced with domain expert |

See `shared/delivery-protocols.md` for tier details.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：流程层 · workflows/M1-create-flow　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need overall pipeline | → [`./full-pipeline.md`](./full-pipeline.md) |
| Failure: L1 returned 3+ red | → [`./M3-rebuild-flow.md`](./M3-rebuild-flow.md) |
| Need M8 test+optimize after M1 | → [`./M8-test-optimize-flow.md`](./M8-test-optimize-flow.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

# E02 · Surveyor — Type-Architecture Selection Engine

> **Role**: Decides what *shape* the Skill should take. Reads E01's intent output and answers three questions: What architecture tier (A0/A1/A2/A3)? What paradigm type (creative/engineering/strategy/educational)? How many engines (3/5/7/9/12+)?
>
> **Read order**: On-demand · loaded after E01 in M1 / M3.
>
> **Stage-Engine Mapping**: Implements PASTED Stage 2 (Architecture Design).

---

## §1 · Engine Position

```
E01 → E02 Surveyor → E03 Crystallizer → ...

Position: Second contact, but FIRST architectural decision. E02 determines whether
the Skill becomes a 50-line utility or a 100-file architectural beast. Wrong call
here is the single most expensive failure mode in skill-forge.
```

E02 is also the **dual-guardrail gate** — it enforces both AP-51 (single-file when shouldn't) and AP-55 (over-architecting when shouldn't).

---

## §2 · Core Responsibilities

| # | Responsibility | Output artifact |
|---|---------------|-----------------|
| 1 | **Architecture-tier selection** | A2 / A3 verdict under the dual guardrail (AP-51 ↔ AP-55) |
| 2 | **Paradigm type selection** | Primary (+ optional secondary) paradigm: creative / engineering / strategy / educational |
| 3 | **Engine-count decision** | Engine count anchored to commitment scale (3 / 5 / 7 / 9 / 12+) |
| 4 | **Gallery baseline anchoring** | Evidence link to `shared/architecture-gallery.md` entry (architecture-with-evidence rule) |

---

## §3 · Input / Output Contract

**Input** (from E01 Stethoscope):

```yaml
e01_output:
  intent: { literal, deep, hidden_constraints, failure_points }
  raw_material: { type, completeness, expert_knowledge_density }
  sufficiency_verdict: { level, routing, missing_critical }
```

**Output schema**: `e02_output` — see §11 · Handoff to E03 for the full payload.

**Side-effects**: none. E02 decides; it produces no files.

---

## §4 · The Three Decisions

| # | Decision | Output |
|---|----------|--------|
| 1 | **Architecture tier** | A0 (single-file) / A1 (dual-file) / A2 (modular) / A3 (architectural) |
| 2 | **Paradigm type** | Creative / Engineering / Strategy / Educational (from `architecture-gallery.md`) |
| 3 | **Engine count** | 3 / 5 / 7 / 9 / 12+ (from `how-to-design-engine-count.md`) |

---

## §5 · Architecture Tier Rubric (Genesis-Edition rule)

```
Genesis Edition produces A2/A3 only. A0/A1 are deprecated.

Tier      | Files | Engines  | When applicable
----------|-------|----------|----------------------------------
A0        | 1     | 0 (flat) | DEPRECATED — legacy reference only
A1        | 2-3   | 0-2      | DEPRECATED — legacy reference only
A2        | 10-40 | 3-7      | DEFAULT — most architectural Skills
A3        | 40+   | 7-12+    | Complex multi-stage systems with cross-domain mechanisms
```

**A0/A1 trigger AP-51 (P0)** in Genesis Edition. If E02 selects A0/A1, halt and re-evaluate:
- Could this be solved with a Prompt only? → Send user to Prompt-engineering, not skill-forge
- Could this be solved with the lineage's Pro edition (legacy A0/A1)? → Note as out-of-scope
- Or does this really need A2/A3 architectural form? → Reselect

---

## §6 · The AP-55 Reverse Guardrail (mandatory after tier selection)

After tentatively selecting a tier, E02 MUST run the dual-criteria self-check:

### Red-line layer (any "yes" forces downgrade)

```
R1. Would the user invoke this Skill less than 1x per week?
    YES → Skill Asset(t) is sub-threshold. Downgrade.

R2. Does the base model's prior already cover ≥80% of the content?
    YES → Expert Knowledge(t) − Model Prior(t) ≈ 0. Downgrade.
```

### Vote layer (≥ 2 "yes" forces downgrade)

```
C1. Can the core commitment fit in ≤ 200 words?
C2. Does the Skill need fewer than 3 engines?
C3. Is there NO cross-domain collaboration (no mechanisms / TWR / external integration)?

If ≥ 2 of these hold → Skill is over-architected for its load. Downgrade.
```

**Downgrade actions**:
1. Suggest user use a Prompt-only solution
2. Suggest user use legacy A0/A1 (out of skill-forge scope)
3. Reframe the task scope (maybe it's not really a Skill yet)

This is the AP-55 enforcement. Without it, the lollapalooza effect (multiple biases compounding) drives every Skill toward over-architecture.

---

## §7 · Paradigm Type Selection

E02 selects from four canonical paradigms in [`../shared/architecture-gallery.md`](../shared/architecture-gallery.md):

| Paradigm | Hallmark | Example |
|----------|----------|---------|
| **Creative** | Generates artifacts (text, designs, scripts) with rich variation | Story-writer / Slide-deck / Marketing-copy Skills |
| **Engineering** | Produces deterministic outputs from structured inputs | API-builder / Data-pipeline / Code-refactor Skills |
| **Strategy** | Decision-support with reasoning over tradeoffs | Investment-analysis / Risk-assessment / Architecture-review Skills |
| **Educational** | Teaches the user, with progressive disclosure and exercises | Concept-tutor / Onboarding / Workshop-design Skills |

E02 picks the **closest paradigm** as baseline, then E03 customizes. Picking from the gallery (not inventing) is **AP-13 (architecture-without-evidence) defense**.

**Hybrid mode**: A Skill may blend two paradigms (e.g., a strategy Skill with educational scaffolding). Document as "Primary: Strategy / Secondary: Educational" and pull patterns from both gallery entries.

---

## §8 · Engine Count Decision

After tier + paradigm, E02 consults [`../compilers/how-to-design-engine-count.md`](../compilers/how-to-design-engine-count.md) for the count:

| Engine count | When |
|--------------|------|
| **3** | A2 minimal — single input/output transformation chain |
| **5** | A2 standard — input/transform/quality/output + one specialty engine |
| **7** | A2 rich — adds verification, register, and audit |
| **9** | A3 standard — the skill-forge / skill-builder pattern (less E10 = 9) |
| **12+** | A3 complex — multi-stage with cross-domain mechanisms |

**Rule**: Engine count should match Skill complexity, NOT the producer's enthusiasm. Underclaiming is AP-51; overclaiming is AP-55.

---

## §9 · Anti-Patterns Bound to E02

| AP | Risk | E02 defense |
|----|------|-------------|
| AP-13 (P0) | Architecture without evidence | Must select from `architecture-gallery.md`, not invent |
| AP-51 (P0) | Single-file Skill mis-produced | Genesis tier rubric blocks A0/A1 |
| AP-55 (P0) | Over-architecting | Dual-criteria self-check (R1/R2 + C1/C2/C3) |

---

## §10 · Failure Modes & Recovery

| Failure | Symptom | Recovery |
|---------|---------|----------|
| Wrong tier (too heavy) | E03 produces sprawling files for trivial commitment | AP-55 self-check missed; rerun §6 |
| Wrong tier (too light) | E03 cannot fit all required modules in chosen tier | AP-51 fired late; promote tier |
| Wrong paradigm | E03 output doesn't match user's mental model | Likely E01 missed deep intent OR E02 hybridized incorrectly; consult user |
| Engine count off | Some engines have no clear duty | Count was inflated; trim to actual duty boundaries |

---

## §11 · Handoff to E03

E02 hands off this minimum payload to E03:

```yaml
e02_output:
  architecture_tier: "A2 | A3"
  paradigm:
    primary: "creative | engineering | strategy | educational"
    secondary: null | "creative | engineering | strategy | educational"
  engine_count: 3 | 5 | 7 | 9 | 12+
  baseline_from_gallery: "path/to/gallery-entry"
  ap55_self_check_passed: true
  notes: |
    Reasoning trace for downstream review
```

E03 receives this and proceeds to content construction.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：引擎层 · engines/e02-surveyor　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue production — content building next | → `engines/e03-crystallizer.md` |
| Need detailed engine-count decision tree | → `compilers/how-to-design-engine-count.md` |
| Worried about AP-55 over-architecting | → `playbooks/decide-or-not.md` |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

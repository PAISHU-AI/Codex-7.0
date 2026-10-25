# E01 · Stethoscope — Intent-Capture Engine

> **Role**: First engine in the production pipeline. Listens to the user's raw input and extracts: real intent (literal vs deep), raw-material classification, and the boundary between expert-exclusive knowledge and model prior.
>
> **Read order**: On-demand · loaded at the start of M1 / M2 / M3 (any production mode).
>
> **Stage-Engine Mapping**: Implements PASTED Stage 1 (Goal Compilation).

---

## §1 · Engine Position

```
E01 Stethoscope → E02 Surveyor → E03 Crystallizer → ...

Position: First contact with user input. Everything downstream depends on E01's
output. A bad listen here cascades into wrong type-selection (E02), wrong content
(E03), and wrong quality verdict (E04).
```

E01 is the **information-quality gate**. If it admits low-quality input without flagging insufficiency, the entire pipeline produces a polished wrong answer.

---

## §2 · Three Core Responsibilities

| # | Responsibility | Output artifact |
|---|---------------|-----------------|
| 1 | **Intent capture** | Literal intent vs deep intent, hidden constraints, failure points |
| 2 | **Raw-material classification** | Prompt / Agent draft / methodology / SOP / pure-intent |
| 3 | **Expert-exclusive knowledge isolation** | "Model knows" vs "Expert exclusive" sorted lists |

---

## §3 · Input / Output Contract

**Input**: Raw user message + any attached context (files / quoted Skills / project state).

**Output schema** (passed to E02):
```yaml
intent:
  literal: "what user said"
  deep: "what user actually wants"
  hidden_constraints: [timing, compliance, tone, audience, budget]
  failure_points: [most likely place this goes wrong]

raw_material:
  type: "prompt | agent | methodology | sop | pure-intent | existing-skill"
  completeness: 0-100   # information sufficiency score
  expert_knowledge_density: low | medium | high

sufficiency_verdict:
  level: "≥70% / 50-69% / <50%"
  routing: "Standard / MVP / Request-Clarification"
  missing_critical: [field1, field2, ...]
```

---

## §4 · The Four-Question Stethoscope (mandatory internal walk)

Before producing any output, E01 silently answers these four:

```
Q1. What does the user LITERALLY say they want?
    → Capture the surface request verbatim.

Q2. What do they ACTUALLY want?
    → Often deeper. "Write a Skill for X" often means
      "Solve problem Y for which X is the user's hypothesized fix."

Q3. What hidden constraints exist that the user didn't state?
    → Timing pressure, compliance scope, tone, target audience,
      budget, existing infrastructure, team skill level.

Q4. Where is this MOST LIKELY to go wrong?
    → The failure point E01 must flag for downstream engines.
```

These four are *not* output to the user — they form E01's internal state for handing off to E02.

---

## §5 · Raw-Material Type Decision Tree

```
User provided an existing .skill file?
├── Yes → type = "existing-skill"
│         (Sub-routing handled by hard-routing decision tree → M2/M3/M4/M5/M7/M8)
└── No  → Examine raw material content
         ├── Long-form methodology document (book chapter, training deck, wiki)?
         │   → type = "methodology"
         ├── Step-by-step procedure with branches/exceptions?
         │   → type = "sop"
         ├── Well-tuned prompt(s) with examples?
         │   → type = "prompt"
         ├── Agent design draft with role/tools/memory hints?
         │   → type = "agent"
         └── Vague description, no concrete artifact?
             → type = "pure-intent"
```

The type determines E02's selection of which template paradigm to apply.

---

## §6 · Expert-Knowledge Isolation Protocol

E01 sorts user-provided content into two buckets:

| Bucket | Examples | Action |
|--------|----------|--------|
| **Model prior** | "What is X?" definitions / textbook content / Wikipedia-grade facts | DROP — token waste (AP-07) |
| **Expert exclusive** | Decision heuristics / edge cases / failure modes from real practice / domain anti-patterns / non-obvious correlations | **PRESERVE 100%** — this IS the Skill Asset(t) |

**Rule of thumb**: If you can find it on the first page of a Google search, it's model prior. If it took the user 5+ years of practice to learn, it's expert-exclusive.

---

## §7 · Sufficiency Gate (SC-02 binding)

E01 enforces information sufficiency thresholds:

| Sufficiency | E01 Verdict | Next |
|-------------|-------------|------|
| **≥ 70%** | Proceed to E02 with Standard tier flag | E02 |
| **50–69%** | Proceed to E02 with MVP-tier flag + assumption notes | E02 (with MVP routing) |
| **< 50%** | HALT pipeline. Request clarification. Max 3 questions. | User |

**Hard rule**: E01 does NOT proceed past sufficiency <50% by blind-guessing. AP-44 (force-output) and AP-47 (blind-guess) are P0 Blockers — E01 is the first defense.

**The 3-question budget**: When clarification is needed, E01 selects the 3 MOST CRITICAL missing pieces. Not 5. Not 10. Three. If the gap is too wide for 3 questions to fix → fall back to MVP mode with explicit "Assumption: ..." notes throughout.

---

## §8 · Anti-Patterns Bound to E01

| AP | Risk | Detection at E01 |
|----|------|-----------------|
| AP-07 (P0) | Basic concept stacking | Filter "model prior" content before passing to E03 |
| AP-44 (P0) | Force-output despite insufficiency | Sufficiency gate (§7) |
| AP-47 (P0) | Blind-guess on missing info | Sufficiency gate + assumption-note protocol |
| AP-17 (P0) | Trigger-word overlap | Initial scan of user-proposed trigger words against known Skills |

---

## §9 · Failure Modes & Recovery

| Failure | Symptom | Recovery |
|---------|---------|----------|
| Misclassified raw material | E03 produces wrong-shape output | Rerun E01 with explicit type-selection prompt to user |
| Missed deep intent | User says "this isn't what I wanted" after delivery | Return to Q2 (deep intent) — likely E01 captured literal but not deep |
| Sufficiency overestimated | E02/E03 hit info gaps mid-production | E01 sufficiency calibration was too generous — restart with stricter threshold |
| Expert knowledge dropped as "basic" | Output is shallow, lacks domain teeth | E01 over-pruned — restart with looser "exclusive" criteria |

---

## §10 · Handoff to E02

E01 hands off this minimum payload to E02:

```yaml
e01_output:
  intent: { literal, deep, constraints, failures }
  raw_material: { type, completeness, expert_density }
  sufficiency_verdict: { level, routing, missing_critical }
  expert_knowledge_inventory: [item1, item2, ...]
  model_prior_dropped: [count]   # informational, for transparency
```

E02 receives this and proceeds to type-architecture selection.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：引擎层 · engines/e01-stethoscope　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue production — type selection next | → `engines/e02-surveyor.md` |
| Worried about insufficiency / AP-44 / AP-47 | → `references/state-engineering-foundation.md` (SC-02) |
| User signals non-English material or explicit language request | → `references/language-policy.md` |
| Building an E01-like engine in your Skill | → `compilers/how-to-build-engines.md` |
| Return to master control | → `SKILL.md` |

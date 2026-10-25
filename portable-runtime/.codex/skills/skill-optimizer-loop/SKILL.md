---
name: skill-optimizer-loop
description: >-
  Optimize one Skill or agent-instruction document against scored tasks using a
  reproducible SkillOpt-style loop: rollout, failure diagnosis, bounded edits, strict
  held-out improvement, and meta review. Use when tasks, evals, traces, or before/after
  scores exist and the user wants evidence-driven tuning of SKILL.md, AGENTS.md,
  CLAUDE.md, or a system prompt. Requires a frozen evaluation manifest and rejects flat,
  noisy, or regression-masking candidates. Use professional-skill-factory for architecture, packaging,
  or structural redesign without runnable evals. Do not use as the owner for repeated-work
  Skill lifecycle or paishu-ceo-agent evolution matched by CEO_SCOPE_V1; that scope enters
  paishu-ceo-agent only, whose internal Skill Factory already absorbs these mechanisms.
metadata:
  version: "v1.2 · 2026-07-15"
  author: PAISHU
  compatibility: "Claude Code / Claude.ai / API / Codex / Cursor"
  upstream_compliance: "Anthropic Skills Spec 2026-04 · SkillOpt methodology (Microsoft, per source)"
  last_audit_at: "2026-07-15"
  lineage: "Forged from SkillOpt methodology via skill-forge M1"
---

# Skill-Optimizer-Loop · Train Your Skill Doc Like a Weight

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  The Skill doc is the only mutable external state.
  So treat it as a weight and run the loop:

    rollout → reflection → edit → gate → meta
    (do tasks)(diagnose)(±≤4 rules)(verify)(consolidate)

  Iron rule: NO edit is accepted without
  (1) a scoring criterion and (2) a held-out check.
  "Feels better" is not a score.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

> **Single Source of Truth**: this file owns mode routing, the loop contract, and the iron rules. Submodules carry detail and never contradict it. Body kept ≤ 400 lines. **Author**: PAISHU | **License**: see `LICENSE`.

---

## Three Beliefs

| # | Belief |
|---|--------|
| ① | You don't write a good Skill doc — you *grow* one. Rules earn their place by surviving a held-out check. |
| ② | Hand-written rules are guesses. A guess without a validation set is a guess you never get to correct. |
| ③ | Restraint beats aggression. Change ≤4 rules at a time so the gate can tell which change actually helped. |

---

## Core Vision

| Dimension | Content |
|-----------|---------|
| Problem solved | People hand-write agent docs and never learn which rules help, hurt, or are missing. This makes that learnable. |
| Target users | Anyone maintaining a Skill / CLAUDE.md / Agents.md / system prompt that an agent repeatedly fails against. |
| Mission | Turn doc-writing from a one-shot guess into a measured, reversible optimization loop. |
| Values | Specificity > generality / Operational rules > exhortations / Measured > intuited / Bounded > sweeping / Keep what survives. |
| Positioning | A2 standard, 5 engines. Single-domain (text editing of one doc). No external API/mechanism. |

---

## Architecture Overview

```text
skill-optimizer-loop/
├── SKILL.md (this file)        Master control + loop contract + iron rules
├── README.md / LICENSE
├── engines/
│   ├── e01-rollout.md          Run the doc on tasks; collect structured failures
│   ├── e02-reflection.md       Diagnose failure patterns → edit directions ("gradient")
│   ├── e03-bounded-edit.md     add/delete/replace ≤4 rules; decay over rounds
│   ├── e04-validation-gate.md  Re-run; accept iff score rises; keep a rejected-edit log
│   └── e05-meta-review.md      Cross-round slow consolidation + protected rules + report
├── references/
│   ├── methodology.md          SkillOpt → manual loop mapping + theory + limits
│   └── loading-router.md       Which file to read for which mode
├── shared/
│   ├── anti-patterns.md        14 anti-patterns (AP-01~14) with detectors
│   └── packaging-protocol.md   .skill packaging note
├── checklists/final-check.md   Pre-delivery gate
├── schemas/optimization-log.schema.md   The round-by-round log format
├── scripts/validate_optimization_log.py Machine-check a JSON optimization log
├── tests/test_validate_optimization_log.py  Positive/negative regression tests
└── examples/                       Worked case + validator fixtures
```

---

## External Mode Gate

| External request | Internal mode |
|------------------|---------------|
| "Optimize / fix my skill doc, here are tasks + how to score them" | **FULL-LOOP** |
| "Just tell me why my agent keeps failing (here are traces)" | **DIAGNOSE** |
| "Here's a diagnosis — propose the edits" | **EDIT** |
| "Here's a candidate edit + before/after scores — should I accept it?" | **GATE** |
| Info insufficient (no tasks, no scoring) but user insists | **QUICK** + explicit assumption notes |

> **Gate iron rule**: This Skill optimizes *one doc against measurable tasks*. If there is no scoring criterion, do not pretend to optimize — either help define a criterion, or drop to QUICK heuristic mode and say so.

---

## Boundary · vs professional-skill-factory (routing disambiguation)

Before this table, apply the `CEO_SCOPE_V1` gate. If the request is repeated-work
review plus a governed create/improve/validate/promote lifecycle, or it changes
`paishu-ceo-agent`, route only to `paishu-ceo-agent` (`SKILL_FACTORY` or
`EVOLVE_AGENT`). Do not load this Skill as a second owner inside that Agent run.
This Skill remains for an explicit, measurable optimization of one non-CEO
instruction document.

Both skills answer "improve / diagnose my skill". They are NOT interchangeable:

| Signal in request | Route to |
|-------------------|----------|
| Tasks + scores / traces / "my agent keeps failing **on these cases**" / eval-driven tuning of doc **content** | **this Skill** |
| Architecture, routing, file structure, packaging, "build / rebuild / compile a skill", no runnable tasks | **professional-skill-factory** |
| Structural defects discovered *during* a loop (broken routing, missing modules) | Pause loop → hand off to professional-skill-factory → resume loop on the rebuilt doc |

One sentence: **professional-skill-factory shapes the Skill structure; this Skill tunes one document against a score.** When neither tasks nor scoring exist AND the complaint is structural, do not run QUICK here — route to professional-skill-factory.

---

## Progressive Loading Strategy

Read this file first, then only the mode-specific engine path in `references/loading-router.md`.
Load `shared/anti-patterns.md` before proposing or accepting edits, and load
`checklists/final-check.md` only before delivery. Do not preload every engine for
DIAGNOSE, EDIT, GATE, or QUICK mode.

---

## Five-Mode Master Table

| Mode | Trigger | Core Goal |
|------|---------|-----------|
| **FULL-LOOP** | Doc + tasks + scoring available | Run all 5 engines for N rounds → optimized doc + log |
| **DIAGNOSE** | User has failure traces | E02 only → failure-pattern report + candidate edit directions |
| **EDIT** | User has a diagnosis | E03 only → bounded edit set (≤4) with rationale |
| **GATE** | User has a candidate edit + before/after scores | E04 only → accept/reject verdict + rejected-edit log entry |
| **QUICK** | Sufficiency < 70%, user insists | One heuristic pass (≤2 edits, ungated) + assumptions + roadmap to FULL-LOOP |

> **Sufficiency, defined**: doc provided = 40 pts · runnable tasks (≥5) = 30 pts · scoring criterion = 30 pts. < 70% means at least one of tasks/scoring is missing — the gate cannot run honestly.

---

## Hard Routing Decision Tree

```text
Task received →
1. Is there an existing doc to improve?
   ├─ No  → this Skill doesn't apply; suggest writing a v0 draft first.
   └─ Yes →
       2. Are there real tasks AND a scoring criterion (exact-match / rubric / pass-fail)?
          ├─ Yes → user wants full optimization?      → FULL-LOOP
          │        only diagnose from traces?         → DIAGNOSE
          │        only propose edits from diagnosis? → EDIT
          │        only judge one candidate edit?     → GATE
          └─ No  → can we define a scoring criterion now?
                   ├─ Yes → define it, then FULL-LOOP
                   └─ No  → QUICK (heuristic, clearly labeled) + warn re: AP-08
```

---

## Engine Loading Map (per mode)

| Mode | Engines |
|------|---------|
| **FULL-LOOP** | E01 → E02 → E03 → E04 → (repeat) → E05 |
| **DIAGNOSE** | E02 |
| **EDIT** | E03 |
| **GATE** | E04 |
| **QUICK** | E02(light) → E03(≤2 edits) |

---

## The Loop Contract (immutable)

1. **Bounded edits** — at most 4 rule-level changes per round (add/delete/replace), with a soft decay toward fewer in later rounds. Sweeping rewrites are AP-01.
2. **Strict validation gate** — every candidate edit is re-run on the frozen held-out manifest. Accept only when the primary score improves by more than the predeclared `minimum_effect` and no protected metric regresses. A tie is a reject. No score → no acceptance (AP-03/AP-11/AP-13).
3. **Rejected-edit log** — rejected edits are never silently dropped; they go into a log so E02 won't re-propose them (AP-04).
4. **Meta protection** — E05 cross-round consolidations are protected; a later step edit cannot overwrite them (AP-05).
5. **Operational rules only** — every rule names a concrete action/condition; "be careful / think harder" is AP-02.
6. **Differential content** — encode what the model gets wrong, not what it already knows; no doc-bloat (AP-07).
7. **Stop conditions (closure)** — a FULL-LOOP run MUST declare a round budget up front (default: 5). Stop early when **2 consecutive rounds produce zero accepted edits**, or the held-out gain over the last 2 accepted rounds is below the stated noise floor (default: < 2% absolute). Ending a run without naming which stop condition fired is AP-09.
8. **Held-out hygiene** — gating repeatedly on one held-out slice leaks it. After **3 gated rounds** on the same slice, rotate/refresh it; for Pro tier, reserve a **never-gated test slice** and report the final doc's score on it once, at the end. Track `heldout_reuse_count` in the log (AP-10).
9. **QUICK exception** — in QUICK mode the edit cap tightens from 4 to **2** (heuristic edits carry no gate, so the step must be smaller).
10. **Reproducible evaluation** — before baseline, freeze task IDs and split membership, evaluator/rubric version, harness/model configuration, random seeds, and source-doc SHA-256 in an evaluation manifest. Candidate and baseline must use the same manifest; log candidate hashes and artifact paths (AP-12).
11. **Noise-aware decisions** — deterministic evals use `minimum_effect > 0`. Stochastic or rubric-based evals require repeated baseline/candidate runs with paired seeds and a threshold above measured noise. An inconclusive result is a reject, not an accept (AP-11).
12. **Regression floors** — declare protected metrics and critical task IDs before editing. Aggregate improvement cannot compensate for a protected-metric drop or a new critical-task failure (AP-13).
13. **Observable evidence only** — collect outputs, tool calls, action summaries, errors, and scores. Never require hidden chain-of-thought or private reasoning traces (AP-14).

---

## Module Lookup Card

| I want to... | Consult... |
|--------------|-----------|
| Understand the SkillOpt→manual mapping + limits | `references/methodology.md` |
| Run tasks and collect failures | `engines/e01-rollout.md` |
| Diagnose why it's failing | `engines/e02-reflection.md` |
| Propose bounded edits | `engines/e03-bounded-edit.md` |
| Decide accept/reject an edit | `engines/e04-validation-gate.md` |
| Consolidate across rounds | `engines/e05-meta-review.md` |
| See the 14 anti-patterns | `shared/anti-patterns.md` |
| Log format for rounds | `schemas/optimization-log.schema.md` |
| Validate a JSON optimization log | `scripts/validate_optimization_log.py` |
| See a worked example | `examples/case-01-spreadsheet.md` |
| Final gate before shipping | `checklists/final-check.md` |
| Package as `.skill` | `shared/packaging-protocol.md` |

---

## Delivery Protocol

| Tier | Conditions | Output |
|------|-----------|--------|
| **Lite** | No tasks / no scoring (QUICK) | Heuristic edit suggestions + explicit assumptions + warning |
| **Standard** | Doc + tasks + scoring (default) | Optimized doc + round-by-round log + accept/reject record |
| **Pro** | Multi-round + held-out test set | Standard + meta-review report + protected-rule set + overfit check |

---

## Quality Iron Rules · Final Check

1. A scoring criterion exists and is stated (exact-match / rubric / pass-fail). No criterion → only QUICK is legal.
2. Each accepted round changed ≤ 4 rules (AP-01 scan).
3. Every accepted edit exceeded `minimum_effect`; ties, noise-level gains, and inconclusive results were rejected (AP-03/AP-11 scan).
4. Rejected edits are logged, not discarded (AP-04 scan).
5. Every rule in the final doc is operational, not exhortative (AP-02 scan).
6. No model-prior basics padded into the doc (AP-07 scan).
7. Open-ended task with no automatable score → flagged with AP-08 warning, not silently "optimized".
8. Meta/slow consolidations are marked protected and were not overwritten by step edits (AP-05 scan).
9. The optimization log conforms to `schemas/optimization-log.schema.md`.
10. Final doc stays tight (target: ranges seen in practice are ~400–2000 tokens); bloat flagged.
11. Author + license footer present on produced artifacts.
12. If the user asked for an automated run with code, the SkillOpt limitation (needs automatable eval) was stated.
13. The run declared a round budget and named which stop condition ended it (AP-09 scan).
14. Held-out slice reuse ≤ 3 gated rounds, or rotation/refresh recorded; Pro tier reports a never-gated test slice (AP-10 scan).
15. Evaluation manifest records task IDs/splits, evaluator and harness versions, model config, seeds, and source/candidate hashes (AP-12 scan).
16. Protected metrics and critical tasks did not regress (AP-13 scan).
17. Evidence contains observable traces only, never hidden chain-of-thought requests (AP-14 scan).
18. `python3 scripts/validate_optimization_log.py <log.json>` passes for Standard/Pro delivery.

---

## Version Info & Initialization

| Field | Value |
|-------|-------|
| Version | v1.2 · 2026-07-15 |
| Engines | 5 (E01~E05) |
| Modes | 5 (FULL-LOOP / DIAGNOSE / EDIT / GATE / QUICK) |
| Anti-patterns | 14 (AP-01~14) |
| Author | PAISHU |

```
skill-optimizer-loop ready.
Treat the doc as a weight. Run the loop. Gate every edit.
No score, no acceptance.
Awaiting: your doc + your tasks + your scoring criterion.
No tasks/score + structural complaint? → that is professional-skill-factory territory.
```

---

## 📍 Next-Read Recommendations

| Your Context | Next File |
|--------------|-----------|
| New to the method — need the theory + limits | → `references/methodology.md` |
| Ready to run a full optimization | → `engines/e01-rollout.md` |
| Just want to diagnose failures | → `engines/e02-reflection.md` |
| Worried about anti-patterns | → `shared/anti-patterns.md` |

---

**PAISHU** | **Copyright © 2026 by PAISHU. All rights reserved.**

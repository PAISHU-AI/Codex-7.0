# How to Build Examples · Deep-Teaching-Case Compilation Spec

> **Role**: Recipe for compiling `examples/case-XX-*/` — the **deep teaching case** layer. Where templates are blank scaffolds and playbooks are process guides, examples are **fully-worked artifacts** showing the entire production journey end-to-end.
>
> **Read order**: On-demand · loaded when user wants to see a concrete worked case for type-selection / learning / calibration.

---

## §1 · What an Example IS

```
A case = ONE fully-worked Skill production journey, documented in six stages

  ✓ Real (or realistic) domain
  ✓ Complete artifacts at end (not skeletons)
  ✓ The PROCESS exposed at each stage (not just the result)
  ✓ Including the wrong turns + recoveries
  ✓ Including the audit + L1 court + retrospective

  ✗ Templates                       → templates/
  ✗ Process guides                  → playbooks/
  ✗ Quick-reference cards           → tools/
```

The defining test: **can the user read this and understand WHY decisions were made, not just what was produced?**

---

## §2 · The Six-Stage Structure (mandatory)

Every case MUST have these six stages in a dedicated subdirectory:

```
examples/case-XX-{domain}-{paradigm}-{tier}/
├── README.md                         ← Case metadata + entry point
├── 01-background.md                  ← Context: domain, user, constraints
├── 02-analysis.md                    ← E01-E02 walk (intent + type selection)
├── 03-execution.md                   ← E03-E09 production walk
├── 04-deliverables/                  ← Actual files produced
│   └── (the produced Skill artifacts)
├── 05-evaluation.md                  ← E07 tests + L1 court + SQS scoring
└── 06-retrospective.md               ← What we'd do differently
```

The six stages match the natural Skill production lifecycle — case studies are pedagogical reconstructions of that lifecycle.

---

## §3 · Per-Stage File Patterns

### `README.md` (case root)

```markdown
# Case XX · {Title}

> **Domain**: {real or realistic domain}
> **Paradigm**: {creative | engineering | strategy | educational}
> **Tier**: A2 or A3
> **Engine count**: 3 / 5 / 7 / 9 / 12+
> **What you'll learn**: [1-2 sentences]

## Navigation
1. [01-background.md](./01-background.md) — Why this Skill exists
2. [02-analysis.md](./02-analysis.md) — E01-E02 walk
3. [03-execution.md](./03-execution.md) — E03-E09 production
4. [04-deliverables/](./04-deliverables/) — Final artifacts
5. [05-evaluation.md](./05-evaluation.md) — Tests + court + score
6. [06-retrospective.md](./06-retrospective.md) — Lessons learned

[Version + License + Next-Read]
```

### `01-background.md` (Context)

What goes here:
- The real (or realistic) scenario that motivated the Skill
- Who the user is, what they're trying to accomplish
- Constraints (time / domain / regulatory / cultural)
- What raw material the user brought (Prompt? SOP? Methodology?)

### `02-analysis.md` (E01-E02 walk)

What goes here:
- E01 intent capture: Q1-Q4 internal walk shown explicitly
- Raw-material classification reasoning
- Information sufficiency verdict
- E02 type selection: gallery consultation + decision
- AP-55 dual-criteria walk: each R/C answered with reasoning
- Final engine count + tier decision

### `03-execution.md` (E03-E09 production)

What goes here:
- Master control crystallization (E03 Stage 3a)
- Module file production (E03 Stage 3b)
- Routing system construction (E03 Stage 3c)
- Register pass (E09)
- Any mid-production AP triggers and how they were resolved
- NOT the actual files — those go in `04-deliverables/`

### `04-deliverables/` (Artifacts)

Contains:
- The actually-produced Skill files (or representative subset)
- Should be REAL files, not placeholders
- Pattern: subset that shows the most important architectural decisions

For a small case: 5-10 files. For a complex case: 15-30 files.

### `05-evaluation.md` (Tests + court + score)

What goes here:
- E07 test results (SC-01~05 stress tests + domain tests)
- E10 L1 Strategic Court report (7-seat output)
- SQS scoring (D1-D10)
- Verdict: Pass / Conditional / Block / Rebuild

### `06-retrospective.md` (Lessons)

What goes here:
- What we'd do differently if starting over
- Surprises encountered (good or bad)
- Anti-patterns we almost triggered
- Decisions we second-guessed

Retrospectives are the most valuable stage pedagogically — they expose tacit knowledge.

---

## §4 · The Honest-Retrospective Rule

```
If a case's 06-retrospective.md is all glowing praise → it's a fake case.

Real production journeys have:
  - Decisions made under uncertainty
  - Trade-offs accepted with regret
  - Things noticed in hindsight that weren't visible at the time

If your retrospective lacks at least one "if I started over, I'd ..." → 
  you're producing case studies for marketing, not pedagogy.
  Discard and redo.
```

This rule mirrors AP-53 (L1 mutual-praise audit) at the case-study level. Cases without honest reservations have no teaching value.

---

## §5 · The Suggested 6 Cases for Genesis Edition

```
examples/
├── case-01-creative-A2-R3            ← Creative paradigm, A2 tier, R3 register
├── case-02-engineering-A3-R2         ← Engineering paradigm, A3 tier, R2 register
├── case-03-strategy-A2-R3            ← Strategy paradigm
├── case-04-educational-A2-R4         ← Educational paradigm
├── case-05-creative-A3-R5            ← Creative paradigm at A3 (rare; teaches when to scale)
└── case-06-l1-dogfood                ← skill-forge auditing itself (recursive case)
```

Case-06 is special — it's the **dogfood case**, showing skill-forge running L1 court on its own design. This is the AP-58 lesson made teachable.

---

## §6 · Length Guidelines

| Case file | Target lines |
|-----------|--------------|
| README.md (case root) | 50-80 |
| 01-background.md | 60-120 |
| 02-analysis.md | 100-180 |
| 03-execution.md | 120-220 |
| 04-deliverables/ (each artifact) | varies — they're real files |
| 05-evaluation.md | 100-180 |
| 06-retrospective.md | 80-150 |

A complete case totals **500-1000 lines** of pedagogical content plus the deliverable artifacts. Cases are intentionally long — they're meant to be deeply read, not glanced.

---

## §7 · The examples/INDEX.md Pattern

```markdown
# Examples Index

> Six deep-teaching cases for skill-forge.

## §1 · Case Selection Guide

| Goal | Read |
|------|------|
| Understand creative-paradigm Skill | case-01 |
| Understand engineering-paradigm A3 | case-02 |
| See strategy-paradigm structure | case-03 |
| See educational-paradigm tier | case-04 |
| See when A3 is justified for creative | case-05 |
| See skill-forge auditing itself | case-06 |

## §2 · Reading Order Recommendations
[For learners: case-01 first; for experts: case-06]

[Version + License + Next-Read]
```

---

## §8 · Common Failures

| Failure | Fix |
|---------|-----|
| Case has only 04-deliverables, no 02-analysis or 06-retro | Add missing stages — the PROCESS is the teaching content |
| Retrospective is all praise | AP-53 case-level violation; redo with honest reservations |
| Deliverables are placeholders | Replace with real artifacts; cases require concreteness |
| README missing | Add per §3 pattern |
| Case lacks AP-XX trigger story (everything went smoothly) | Either pick a more realistic case OR document a "near-trigger" event |

---

## §9 · Self-Check Before Handoff

```
☐ Case has all 6 stages
☐ README.md at case root with metadata
☐ 02-analysis shows E01-E02 internal walk explicitly
☐ 03-execution shows E03-E09 production journey
☐ 04-deliverables contains real artifacts
☐ 05-evaluation includes E07 + E10 + SQS
☐ 06-retrospective has ≥ 1 honest reservation
☐ Length within targets
☐ Each stage file has 📍 Next-Read → next stage
```

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/how-to-build-examples　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Building dev-time eval assets (not user-facing) | → `compilers/how-to-build-evals.md` |
| Need case-study schema | → `schemas/case-study.schema.md` (Phase 4) |
| Building beginner-friendly examples | → `compilers/how-to-build-playbooks.md` (use playbook instead?) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

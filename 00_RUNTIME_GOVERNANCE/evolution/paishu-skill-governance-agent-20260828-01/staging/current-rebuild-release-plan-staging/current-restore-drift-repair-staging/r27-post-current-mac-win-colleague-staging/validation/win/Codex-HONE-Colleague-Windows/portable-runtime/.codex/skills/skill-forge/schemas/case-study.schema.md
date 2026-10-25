# Schema · case-study

> **Purpose**: Defines the six-stage structure of every teaching case in `examples/case-XX-*/`.
> **Consumers**: `examples/case-XX-*/*` (must conform), `compilers/how-to-build-examples.md` (references), `examples/INDEX.md` (references).
> **Authoritative source**: this file.
> **Schema version**: 1.0

---

## §1 · Schema Definition

```yaml
case_study:
  # === Identification ===
  case_id: string                                # "case-XX-{domain}-{paradigm}-{tier}"
  case_root_path: string                         # "examples/{case_id}/"

  # === Metadata ===
  metadata:
    title:           string                      # Human-readable case title
    paradigm:        "creative" | "engineering" | "strategy" | "educational"
    secondary_paradigm: null | <same enum>       # If hybrid
    tier:            "A2" | "A3"
    engine_count:    3 | 5 | 7 | 9 | 12+
    domain:          string                      # The real (or realistic) domain
    target_user:     string                      # Whom this case demonstrates Skills for

  # === Six Stages (mandatory) ===
  stages:
    "01_background":
      path: "01-background.md"
      role: "Set context: domain, user, constraints, raw material"
      length_target: "60-120 lines"

    "02_analysis":
      path: "02-analysis.md"
      role: "E01-E02 walk: intent capture + type selection + AP-55 dual criteria"
      length_target: "100-180 lines"

    "03_execution":
      path: "03-execution.md"
      role: "E03-E09 production walk: master crystallization, module building, routing, register pass"
      length_target: "120-220 lines"

    "04_deliverables":
      path: "04-deliverables/"
      role: "Actual artifacts produced (real files, not skeletons)"
      file_count_target: "5-30 files"

    "05_evaluation":
      path: "05-evaluation.md"
      role: "E07 tests + E10 L1 court + SQS scoring + verdict"
      length_target: "100-180 lines"

    "06_retrospective":
      path: "06-retrospective.md"
      role: "Honest reflection: what to do differently, surprises, near-misses"
      length_target: "80-150 lines"

  # === Required Root File ===
  case_index: "README.md"                        # Located at case_root_path

  # === Honest Retrospective Compliance ===
  honest_retrospective:
    has_at_least_one_reservation: bool           # MUST be true (AP-53 case-level defense)
    reservations: [string]                       # Specific items the author would do differently
```

---

## §2 · Stage Definitions

### Stage 01 · Background

Sets the scene. Contains:
- Who is the user (persona, context, constraints)
- What raw material did they bring (Prompt / SOP / methodology / pure-intent)
- Timing / regulatory / cultural constraints
- Why a Skill (vs other solutions like a Prompt) is justified

### Stage 02 · Analysis

E01-E02 walk shown explicitly. Contains:
- E01 four-question internal walk (Q1-Q4)
- Raw-material classification
- Information sufficiency verdict
- E02 paradigm selection from `shared/architecture-gallery.md`
- AP-55 dual-criteria self-check (R1/R2 + C1/C2/C3 each answered)
- Final tier and engine count decision with reasoning

### Stage 03 · Execution

E03-E09 production walk. Contains:
- Master control crystallization (E03 Stage 3a)
- Module file production (E03 Stage 3b)
- Routing system construction (E03 Stage 3c)
- Register coherence pass (E09)
- Any mid-production AP triggers and how they were resolved
- (Does NOT contain the actual files — those live in `04_deliverables/`)

### Stage 04 · Deliverables

Real artifacts. Contains:
- Subset of files actually produced
- For small cases: 5-10 files (key architectural decisions visible)
- For complex cases: 15-30 files
- Pattern: include `SKILL.md` + 1-2 engines + at least 1 anti-pattern file + 1 example output

### Stage 05 · Evaluation

E07 + E10 + SQS results. Contains:
- E07 test results (SC-01~05 stress tests + domain tests)
- E10 L1 Strategic Court report (7-seat output)
- SQS scoring (D1-D10)
- Verdict: Pass / Conditional / Block / Rebuild

### Stage 06 · Retrospective

Honest reflection. Contains:
- "If I started over, I'd ..." — at least ONE item required
- Surprises encountered (good or bad)
- Near-miss anti-pattern triggers
- Decisions second-guessed in hindsight

**Honest reservation rule**: a 06-retrospective with no reservations = AP-53 case-level violation; case rejected.

---

## §3 · Case Identifier Convention

```
case-XX-{domain}-{paradigm}-{tier}

Examples:
  case-01-creative-A2-R3       Creative paradigm, A2 tier, R3 register
  case-02-engineering-A3-R2    Engineering paradigm, A3 tier
  case-06-l1-dogfood           Self-recursive case (skill-forge auditing itself)
```

`XX` is a 2-digit zero-padded number. Cases are numbered in creation order, not by tier or paradigm.

---

## §4 · Examples

### Valid Example

```yaml
case_study:
  case_id: "case-01-creative-A2-R3"
  case_root_path: "examples/case-01-creative-A2-R3/"

  metadata:
    title: "Productivity Blog Skill"
    paradigm: "creative"
    secondary_paradigm: null
    tier: "A2"
    engine_count: 5
    domain: "Content creation — productivity / self-improvement blog posts"
    target_user: "Solo content creator who writes 1-2 posts per week"

  stages:
    "01_background": { path: "01-background.md", role: "...", length_target: "60-120 lines" }
    "02_analysis":   { path: "02-analysis.md", role: "...", length_target: "100-180 lines" }
    "03_execution":  { path: "03-execution.md", role: "...", length_target: "120-220 lines" }
    "04_deliverables": { path: "04-deliverables/", role: "...", file_count_target: "5-10 files" }
    "05_evaluation": { path: "05-evaluation.md", role: "...", length_target: "100-180 lines" }
    "06_retrospective": { path: "06-retrospective.md", role: "...", length_target: "80-150 lines" }

  case_index: "README.md"

  honest_retrospective:
    has_at_least_one_reservation: true
    reservations:
      - "Would have started with E07 stress testing earlier — found a SC-03 sycophancy fail late"
      - "Initial AP-55 check was too lenient; ended up with 5 engines when 3 would have sufficed for this commitment"
```

### Invalid Example

```yaml
case_study:
  case_id: "the-skill-case"                       # FAILS: doesn't match case-XX-... convention

  stages:
    "01_background": { path: "01.md" }            # FAILS: required role + length_target missing
    # 02-06 missing                                # FAILS: all six stages required

  honest_retrospective:
    has_at_least_one_reservation: false           # FAILS: AP-53 case-level violation
    reservations: []
```

---

## §5 · Validation Rules

- `case_id` MUST match pattern `^case-\d{2}-.+$`
- All 6 stages MUST be present
- `case_index` (README.md at case root) MUST exist
- `honest_retrospective.has_at_least_one_reservation` MUST be true
- `honest_retrospective.reservations` MUST contain ≥ 1 specific item
- Each stage's actual file MUST be within the length_target range (validators may warn if outside)
- `04_deliverables/` MUST contain real files, not placeholders

---

## §6 · The Six Suggested Cases for Genesis Edition

```
case-01-creative-A2-R3       Creative paradigm baseline
case-02-engineering-A3-R2    Engineering A3 demonstration
case-03-strategy-A2-R3       Strategy paradigm
case-04-educational-A2-R4    Educational paradigm
case-05-creative-A3-R5       When A3 is justified for creative (rare; teaches scaling)
case-06-l1-dogfood           skill-forge auditing itself (recursive case)
```

Case-06 is special: it demonstrates the tool running L1 court on its own design — the AP-58 lesson made teachable.

---

## §7 · Schema Versioning

| Version | Date | Change |
|---------|------|--------|
| 1.0 | 2026-05 | Initial Genesis Edition schema |

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：协议层 · schemas/case-study.schema　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Building a case study | → [`../compilers/how-to-build-examples.md`](../compilers/how-to-build-examples.md) |
| Honest-reservation rule deep | → [`../shared/anti-patterns.md`](../shared/anti-patterns.md) (AP-53 case-level) |
| L1 court for case evaluation | → [`l1-court-report.schema.md`](./l1-court-report.schema.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

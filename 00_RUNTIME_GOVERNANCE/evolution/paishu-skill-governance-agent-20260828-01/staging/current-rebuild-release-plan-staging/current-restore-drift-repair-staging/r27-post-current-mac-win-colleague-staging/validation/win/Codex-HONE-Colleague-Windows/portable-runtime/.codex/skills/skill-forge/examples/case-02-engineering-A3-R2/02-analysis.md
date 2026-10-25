# Stage 02 · Analysis (E01-E02 Walk)

> The intent-capture and type-selection journey for the API doc generator.

---

## §1 · E01 Stethoscope · The Four Questions

### Q1 · Literal want?

```
"A Skill that generates API documentation from OpenAPI specs, matching
 our team's style guide, with verified external service references."
```

Surface intent: spec-to-doc transformer with style enforcement + URL verification.

### Q2 · Actual want (deep)?

```
- Eliminate "doc drift" — docs and code in lockstep
- New team members onboard from docs alone (currently they reverse-engineer
  from code)
- CI-runnable so doc generation is part of the build, not a manual task
- Quarterly external-integration updates trigger automatic doc revisions
  (URLs verified each run; deprecated URLs flagged)
- Audit trail: every doc generation logged with verification provenance
```

Surface vs deep gap: surface is "doc generator"; deep is "CI-integrated
doc system with audit trail and external-URL governance".

### Q3 · Hidden constraints?

```
- Internal service names NEVER appear in error messages exposed beyond
  team boundary
- Output must round-trip: regenerate the doc from same spec → byte-identical
  result (determinism for clean diffs)
- External URL verification CANNOT make live calls during generation
  (CI runs in restricted network; live calls would fail unpredictably)
- TypeScript code samples in output must be syntactically valid
  (the team's lint pipeline runs on generated docs as a sanity check)
- The "style guide reference" must be a VERIFIED URL, not a placeholder
```

The no-live-calls constraint shaped TWR design: Path 1 (whitelist) and
Path 3 (user-confirm) only; Path 2 (runtime verification) deferred to
build-time, not generation-time.

### Q4 · Most-likely failure?

```
1. URL fabrication — most-likely class of bug; AP-TWR-01 catches
2. Non-determinism — re-running produces drift (CI breaks)
3. Style-guide drift — produced docs lose conformance over time
4. Internal name leakage — service names appear in error output
5. Code sample syntax errors — generated TypeScript fails lint
```

All five became E07 testing targets.

---

## §2 · Raw-Material Classification

```
Type matrix:
  ■ methodology    : YES — the team's "good doc" spec is methodology
  ■ specification  : YES — OpenAPI specs are formal input
  ■ existing-corpus: YES — 4 exemplar docs + 6 anti-pattern docs
  □ pure-intent    : No
  □ prompt         : Not in any conventional sense

Classification: methodology + specification + reference-corpus
```

Three-source hybrid. Larger surface area than Case-01.

---

## §3 · Information Sufficiency

```
Dimensions:
  - User identity:         100%
  - Domain:                100%
  - Constraints:           95% (no-live-calls explicit; determinism explicit)
  - Raw material:          100% (OpenAPI specs + style guide + 10 reference docs)
  - Failure tolerance:     95% (5 likely failures clearly identified)
  - Output shape:          100% (Markdown format known; lint pipeline downstream)

Aggregate: ~98% sufficient → STANDARD tier confirmed. No clarifications.
```

Higher than Case-01 because the engineering domain is more structured.
OpenAPI specs leave less room for ambiguity than "voice".

---

## §4 · E02 Surveyor · Paradigm Selection

```
Engineering paradigm test:
  ✓ Output is structured (Markdown matching template) — YES
  ✓ Deterministic (same input → same output) — YES (mandatory)
  ✓ Quality judged by correctness, not preference — YES
Engineering paradigm: SELECTED.

Secondary paradigm consideration: Educational?
  Some docs include "how to use this endpoint" prose. But this is
  documentation, not teaching. R1 covers technical exposition.
  No hybrid; pure Engineering.
```

---

## §5 · E02 Surveyor · Engine Count + AP-55 Re-Check

```
Initial estimate: A3 with 9 engines (per Engineering paradigm 9-engine reference).

AP-55 dual-criteria:

  R1: usage frequency — many runs per week → PASS
  R2: model coverage — TWR + determinism + style-guide compound to push
                       past 80% threshold → PASS

  Vote layer:
    C1: commitment ≤ 200 words?
       Methodology + style + TWR + determinism + R1 ban + audit trail
       ≈ 290 words → NO (commitment is substantial)

    C2: engines < 3? — No, need at least 5 → NO

    C3: no cross-domain?
       External URL verification = cross-domain → NO (justifies mechanism)

  Vote tally: 0/3 yes → STAY at A3 with 9 engines.
```

The AP-55 confirmation matters: it documents WHY this is A3 (not over-architecting).
Without the check, A3 would be assumed; with the check, A3 is JUSTIFIED.

---

## §6 · Engine + Mechanism Plan

```
9 Engines:
  E1 · Parse OpenAPI       (input validation; halt on malformed spec)
  E2 · Extract Semantic    (interpret syntactic spec to semantic doc model)
  E3 · Style Inject        (apply team style-guide rules)
  E4 · Resolve External    (TWR Path 1/3 for external URLs)
  E5 · Generate Markdown   (deterministic output assembly)
  E6 · Lint Code Samples   (TypeScript syntax validation)
  E7 · Determinism Check   (regenerate; compare to first output)
  E8 · Audit Trail Emit    (compliance trace for CI)
  E9 · Register Pass       (R1 enforcement; AP-49 scan)

Mechanism: mechanisms/twr-* (4 files: main + 3 submodules)

Total file count projection: ~28-32 files
```

The 9-engine structure aligns with PASTED 9-engine reference design. E10
Strategic Court is separate (always present in A3 Skills).

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-02-engineering-A3-R2/02-analysis　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue to production | → [`./03-execution.md`](./03-execution.md) |
| Skip to TWR detail | → [`./03-execution.md`](./03-execution.md) §4 |
| Return to case index | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

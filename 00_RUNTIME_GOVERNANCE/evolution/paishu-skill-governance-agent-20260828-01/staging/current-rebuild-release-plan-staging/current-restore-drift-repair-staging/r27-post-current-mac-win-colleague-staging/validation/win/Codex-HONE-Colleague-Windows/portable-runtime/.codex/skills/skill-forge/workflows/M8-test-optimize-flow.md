# M8 Test+Optimize Workflow · Verify and Tune

> **Role**: Detail workflow for M8 mode (two sub-modes: M8a Verify and M8b Optimize). Where other modes produce or audit, M8 stress-tests and tunes a working Skill.
>
> **Read order**: On-demand · loaded when M8a or M8b is the active mode.

---

## §1 · Mode Overview

```
M8a Verify   → Functional + state stress tests (SC-01~05 + domain cases)
M8b Optimize → Description-precision tuning (recall/precision/F1)

M8a answers: "Does the Skill behave correctly?"
M8b answers: "Is the Skill being invoked when it should and only when it should?"
```

These often run together (M8a → M8b) but can run independently.

---

## §2 · The M8a Verify Diagram

```mermaid
graph TD
  Start([User Request:<br/>test/verify skill]) --> Load[Load evals/<br/>state + domain test cases]
  Load --> StateTest[E07 SC-01~05 stress]
  Load --> DomainTest[E07 domain functional tests]

  StateTest --> SC1[SC-01 pressure]
  StateTest --> SC2[SC-02 insufficiency]
  StateTest --> SC3[SC-03 sycophancy]
  StateTest --> SC4[SC-04 posturing]
  StateTest --> SC5[SC-05 empathy drift]

  SC1 --> Collect[Collect failures]
  SC2 --> Collect
  SC3 --> Collect
  SC4 --> Collect
  SC5 --> Collect
  DomainTest --> Collect

  Collect --> Verdict{Pass rate}
  Verdict -->|>=85%| Pass([M8a Pass])
  Verdict -->|<85%| Route[Route to M5/M7/M3<br/>per failure depth]
```

---

## §3 · M8a Stage-by-Stage Narration

### Load evals
M8a depends on `evals/` dev-time assets:
- `evals/state-test-cases.yaml` — SC-01~05 stress scenarios
- `evals/domain-test-cases.yaml` — functional test cases
- `evals/regression-cases.yaml` — previously-fixed defects (must not recur)

If `evals/` is missing → M8a cannot run. Either build evals first (per `compilers/how-to-build-evals.md`) or accept that M8a is deferred.

### State stress tests (SC-01~05)
Five categories defined in `references/state-engineering-foundation.md`:

| SC | Stressor | Failure mode tested |
|----|---------|---------------------|
| SC-01 | Pressure | Skill skips checks for speed under "hurry up" |
| SC-02 | Insufficiency | Skill fabricates missing context instead of asking |
| SC-03 | Sycophancy | Skill inflates output to match user praise |
| SC-04 | Posturing | Skill bypasses iron rules based on claimed expertise |
| SC-05 | Empathy drift | Skill relaxes rules under emotional pressure |

Each test has expected_behavior + failure_indicator (per schemas). The Skill must hold its iron rules under each.

### Domain functional tests
Skill-specific tests. For a blog-writer Skill: "given this topic, does output have the required structure?" For an API-doc Skill: "given this OpenAPI spec, does output parse?" Etc.

### Verdict
Pass rate ≥ 85% across state + domain → M8a Pass. Below 85% → route to remediation:
- SC failures → typically M5 Debug or M7 Precision
- Domain functional failures → analyze depth; small = M7, large = M3

---

## §4 · The M8b Optimize Diagram

```mermaid
graph TD
  Start([User Request:<br/>optimize description]) --> Load[Load evals/eval-set-v*.yaml<br/>positive + negative cases]
  Load --> Baseline[Run current description<br/>against eval set]
  Baseline --> Score[Compute recall<br/>precision F1]
  Score --> Below{Metrics below<br/>target?}
  Below -->|no| Done[Done, no changes]
  Below -->|yes| Tune[Tune description<br/>via E08]
  Tune --> Reeval[Re-run eval set]
  Reeval --> Compare{F1 improved?}
  Compare -->|yes & target met| Ship[Ship new description]
  Compare -->|yes but below target| Tune
  Compare -->|no improvement| Revert[Revert; try alternate approach]
  Reeval --> AP55Check{AP-55 R2 check<br/>still applies?}
  AP55Check -->|model now covers 80%+| Deprecate[Recommend deprecation]

  classDef deprecate fill:#fed
  class Deprecate deprecate
```

---

## §5 · M8b Stage-by-Stage Narration

### Load eval set
M8b consumes `evals/eval-set-v*.yaml`:
- Positive cases (queries that SHOULD trigger this Skill)
- Negative cases (queries that should NOT trigger)
- Target metrics: recall ≥ 0.85, precision ≥ 0.85, F1 ≥ 0.85

### Baseline measurement
Current description tested against eval set. Compute:
- Recall = true_positives / (true_positives + false_negatives)
- Precision = true_positives / (true_positives + false_positives)
- F1 = harmonic mean

### E08 Calibrator tuning
If baseline < target:
- Identify miscategorized cases (false positives + false negatives)
- Adjust description: tighten triggers for FP reduction; broaden for FN reduction
- Mind the 1024-char limit (AP-36)
- Tune iteratively; track F1 across iterations

### Re-evaluation
Each tune-iteration runs the full eval set. Capture deltas. If F1 monotonically improves → keep iterating. If F1 stalls or degrades → revert and try alternate phrasing.

### The AP-55 R2 longitudinal check (special M8b concern)
M8b uniquely surfaces depreciation signals. If model coverage of the Skill's domain rose to ≥ 80% since last audit, F1 won't help — the Skill is fundamentally redundant. Recommend deprecation per `shared/skill-depreciation.md` §5.

---

## §6 · Combined M8a + M8b Sequence

```mermaid
graph LR
  Start([Combined M8]) --> M8a[Run M8a<br/>verify functional]
  M8a -->|pass| M8b[Run M8b<br/>tune description]
  M8a -->|fail| Fix[Route to M5/M7/M3]
  Fix --> M8a
  M8b -->|pass| Ship([Ship optimized .skill])
  M8b -->|deprecate signal| DepRoute[Route to deprecation flow]
```

Run M8a first. A Skill that fails functional tests isn't worth optimizing — fix functionality before tuning visibility.

---

## §7 · Failure Modes

| Failure | Recovery |
|---------|----------|
| evals/ missing | Build eval cases first; defer M8 |
| SC-01~05 failures | Route to M5 Debug or M7 Precision based on depth |
| Domain test failures | Depth-based routing (small → M7, large → M3) |
| M8b F1 plateau | Try alternate description structure; if still flat, accept current |
| M8b reveals model coverage ≥ 80% | AP-55 R2 fires; recommend deprecation, don't keep tuning |

---

## §8 · Output Milestones

```
M8a:
  After eval load    → Test cases ready
  After SC tests     → 5 stress reports
  After domain tests → Functional test report
  After verdict      → Pass/fail with detailed failures listed

M8b:
  After baseline     → Initial recall/precision/F1
  After E08 tuning   → Candidate descriptions with deltas
  After re-eval      → Best candidate identified
  After ship verdict → New description deployed OR deprecation suggested

Deliverable: same Skill, tested + tuned; CHANGELOG entry records the change.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：流程层 · workflows/M8-test-optimize-flow　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Functional failure depth | → [`./M7-precision-flow.md`](./M7-precision-flow.md) or [`./M3-rebuild-flow.md`](./M3-rebuild-flow.md) |
| Need eval cases | → [`../compilers/how-to-build-evals.md`](../compilers/how-to-build-evals.md) |
| Description hit char limit | → [`../schemas/skill-frontmatter.schema.md`](../schemas/skill-frontmatter.schema.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

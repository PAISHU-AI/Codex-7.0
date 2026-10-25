# Anti-Patterns · AP-01 ~ AP-14

> Each has a detector. P0 = delivery blocker; P1 = strong warning.

| AP | Tier | Name | Detector | Fix |
|----|------|------|----------|-----|
| **AP-01** | P0 | Unbounded rewrite | A round changed > 4 rules, or "rewrite the whole doc" | Cap at 4 ops; split across rounds |
| **AP-02** | P0 | Vague / exhortative rule | Rule contains "carefully / think harder / be thorough / make sure" with no concrete action | Rewrite as action+condition |
| **AP-03** | P0 | No validation set | An edit accepted with no scoring criterion / no held-out comparison | Define a score; gate before accepting |
| **AP-04** | P1 | Discarded failure memory | Rejected edits dropped; same edit re-proposed later | Keep a rejected-edit log; E02 reads it |
| **AP-05** | P1 | Meta override | A step edit overwrote a protected consolidation | Mark meta rules protected; forbid overwrite |
| **AP-06** | P0 | Overfit / no held-out | Edits gated on the same tasks used to derive them | Split train/held-out; gate on held-out |
| **AP-07** | P1 | Doc bloat | Doc padded with model-prior basics the model already knows | Keep only differential content |
| **AP-08** | P0 | Open-ended, no eval | Loop "run" on a task with no automatable/reliable score | Switch to QUICK + warn; don't fake a gate |
| **AP-09** | P1 | No stop condition | FULL-LOOP run with no round budget and no named termination rule; run "just keeps going" | Declare budget (default 5); stop on 2 dry rounds or sub-noise-floor gains |
| **AP-10** | P1 | Held-out leakage | Same held-out slice gated > 3 rounds without rotation; final score reported on a slice that drove accept/reject decisions | Rotate slice after 3 gated rounds; Pro: report once on a never-gated test slice |
| **AP-11** | P0 | Flat/noisy acceptance | Candidate is accepted on a tie, a gain at or below measured noise, or an inconclusive rubric result | Predeclare `minimum_effect`; require strict gain above it; reject inconclusive results |
| **AP-12** | P0 | Non-reproducible evaluation | Task split, evaluator, harness/model config, seeds, or document hashes are missing or changed between baseline and candidate | Freeze one evaluation manifest and record SHA-256 identifiers |
| **AP-13** | P0 | Aggregate masks regression | Aggregate score rises while a protected metric drops or a critical task newly fails | Declare regression floors and critical tasks before editing; any violation rejects the candidate |
| **AP-14** | P0 | Hidden reasoning capture | Rollout asks for private chain-of-thought instead of observable execution evidence | Record outputs, tool/action summaries, errors, and scores only |

## Blocker rule
Any P0 present → freeze delivery, fix, re-check. The most common silent failure is **AP-03** (accepting edits because they "feel" better). A flat or noisy score is also a rejection under **AP-11**. The most common late failure is **AP-10** — scores keep "improving" against a held-out set the loop has already memorized.

---

## 📍 Next-Read
| Context | Next |
|---------|------|
| Final gate | → `../checklists/final-check.md` |
| Return to master | → `../SKILL.md` |

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**

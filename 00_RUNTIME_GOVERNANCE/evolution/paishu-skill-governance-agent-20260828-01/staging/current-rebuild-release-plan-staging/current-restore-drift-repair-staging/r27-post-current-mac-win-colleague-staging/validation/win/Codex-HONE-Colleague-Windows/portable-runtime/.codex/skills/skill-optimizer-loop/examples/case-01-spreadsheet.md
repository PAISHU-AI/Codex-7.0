# Case 01 · A Spreadsheet Agent That Won't Compute

> A worked FULL-LOOP run on a doc for an Excel-task agent. Illustrative; numbers are for teaching the loop.

## Setup
- **Doc v0**: "You are a careful spreadsheet assistant. Handle formulas correctly."
- **Scoring**: exact-match of final cell values vs ground truth (pass/fail per task).
- **Tasks**: 30 train / 20 held-out. v0 held-out score: 41%.
- **Gate threshold**: deterministic exact-match, `minimum_effect = 0.02` (2 percentage points); workbook/task manifest and doc hashes frozen before rollout.

## Round 1
- **Rollout (E01)**: 12/20 held-out fail. Symptom cluster: `formula-written-but-not-evaluated` (9 of 12) — agent writes `=SUM(...)` and the harness reads back the formula string, not a value.
- **Reflection (E02)**: one direction — make the agent compute and write static values.
- **Edit (E03, 1 op, add)**: "Before finishing, check the workbook structure; write **already-computed static values** into the target range rather than relying on auto-recalculation."
- **Gate (E04)**: held-out 41% → 79%. **Accept.**

## Round 2
- **Rollout**: remaining fails cluster `wrong-range-key` (header/range mismatch).
- **Edit (1 op, add)**: "Normalize header keys and confirm the target range before writing."
- **Gate**: 79% → 80%. **Reject** because +1 point does not exceed the predeclared 2-point minimum effect; log the candidate.
- A second tentative edit ("be extra careful with merged cells") is **rejected** — it's exhortative (AP-02) and held-out didn't move; logged so it won't return.

## Meta (E05)
- Protected rule: the static-values rule (validated twice).
- Persistent failure: occasional date-format mismatch — logged as open risk, not yet a rule.
- Train/held-out gap small → no overfit alarm.

## Result
- Doc v1 held-out: 79% (from 41%). The rejected +1-point candidate was not promoted. Doc grew from ~12 tokens of fluff to ~70 tokens of operational rules.
- **Lesson**: the single highest-value rule (static values) was *invisible* until the agent's own failures surfaced it. You don't think it up — you run it out.

---

## 📍 Next-Read
| Context | Next |
|---------|------|
| Run your own | → `../engines/e01-rollout.md` |
| Return to master | → `../SKILL.md` |

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**

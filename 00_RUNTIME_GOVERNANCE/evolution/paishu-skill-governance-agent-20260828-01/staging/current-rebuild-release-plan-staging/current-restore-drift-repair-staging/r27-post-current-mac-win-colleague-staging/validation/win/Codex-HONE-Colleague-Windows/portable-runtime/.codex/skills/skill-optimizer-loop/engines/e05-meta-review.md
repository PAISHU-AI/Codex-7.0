# E05 · Meta-Review — Slow Consolidation ("Momentum")

> **Analogy**: momentum / slow update. Step edits are fast and local; meta-review is slow and global, and it's protected.

## §1 · Position
The memory engine. Runs at epoch boundaries (after a batch of rounds), not every round. Ablation in the source paper showed removing this kind of slow update collapsed a benchmark from 77.5 to 55.0 — it matters.

## §2 · Responsibilities
1. Review the doc across this epoch vs the previous one: which edits helped, which regressed, which failures persist.
2. Promote durable, repeatedly-validated rules to **protected** status — step edits (E03) may not overwrite them (AP-05).
3. Distill persistent failure patterns into a higher-order rule when several step edits circled the same problem.
4. Produce the optimization report: score trajectory with `minimum_effect`, accepted/rejected counts, protected-rule set, remaining failure patterns, protected-metric/critical-task regressions, source/final hashes, overfit check (train vs held-out gap), the stop condition that ended the run (AP-09), and — in Pro tier — the one-shot score on the never-gated test slice (AP-10).
5. Run `python3 scripts/validate_optimization_log.py <log.json>` before Standard/Pro delivery; validator failure blocks packaging.

## §3 · I/O Contract
- **Input**: round history (E04 verdicts + scores) + current doc + previous-epoch doc.
- **Output**: consolidated doc with a marked protected-rule set + meta-report.

## §4 · Anti-Patterns Bound
- **AP-05** (meta override): protected rules are immune to step edits.
- **AP-06** (overfit): the report must include the train/held-out gap.

## §5 · Failure Modes
- Consolidating too early (one epoch) → premature protection. Require ≥2 epochs of evidence before protecting a rule.
- Report becomes a pat-on-the-back → must list remaining failures and at least one open risk.

## §6 · Handoff
Return the consolidated doc to the master for the Final Check, then packaging.

---

## 📍 Next-Read
| Context | Next |
|---------|------|
| Ready to ship | → `../checklists/final-check.md` |
| Package it | → `../shared/packaging-protocol.md` |

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**

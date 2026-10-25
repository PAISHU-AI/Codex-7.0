# E04 · Validation-Gate — Accept or Reject ("Checkpoint")

> **Analogy**: validation-set checkpoint. The doc only moves if the held-out score says it earned the move.

## §1 · Position
The discipline engine — the reason this loop beats hand-writing. Used standalone in GATE mode.

## §2 · Responsibilities
1. Re-run the **held-out** check with candidate doc Sₜ₊₁ (never the train set used to derive the edit — AP-06).
2. Re-run baseline and candidate under the same frozen manifest, evaluator, harness/model config, and paired seeds.
3. Compare to the pre-edit held-out score and predeclared `minimum_effect`.
   - Primary gain is strictly greater than `minimum_effect`, all protected metrics meet their floors, and no critical task newly fails → **accept**; Sₜ₊₁ becomes current.
   - Tie, noise-level gain, inconclusive result, protected-metric regression, or new critical failure → **reject**; retain Sₜ.
4. On reject, write the edit + its symptom + failure reason into the **rejected-edit log** (AP-04) so E02 won't re-propose it.
5. If multiple ops were bundled and the result is mixed, reject the bundle and re-gate ops individually next round; never credit one edit from an inseparable aggregate result.
6. Track `heldout_reuse_count`. After **3 gated rounds** on the same slice, rotate or refresh it — a reused held-out set slowly becomes a second train set (AP-10). In Pro tier, keep one **never-gated test slice** and score the final doc on it exactly once.
7. Check the run's stop conditions after each verdict: 2 consecutive dry rounds (no accepts) or sub-noise-floor gains → recommend ending the run and naming the condition (AP-09).

## §3 · I/O Contract
- **Input**: immutable candidate + hashes + diff (E03) + frozen evaluation manifest + baseline distribution.
- **Output**: accept/reject verdict + measured gain/threshold + protected-metric and critical-task checks + updated current doc or rejected-edit entry.

## §4 · Anti-Patterns Bound
- **AP-03** (accept on vibes): a numeric/categorical held-out comparison is mandatory.
- **AP-04** (lost memory): rejects must be logged.
- **AP-06** (overfit): gate on held-out only.
- **AP-09** (no stop): the gate is where dry rounds are observed; it must call the stop.
- **AP-10** (leakage): enforce the 3-round reuse cap.
- **AP-11** (flat/noisy acceptance): strict gain above `minimum_effect`; inconclusive means reject.
- **AP-12** (non-reproducible eval): baseline and candidate share one frozen manifest.
- **AP-13** (aggregate-only regression): protected floors and critical tasks override aggregate gain.

## §5 · Failure Modes
- Held-out set too small → noisy verdicts. Note confidence; widen the set if possible.
- Train score up but held-out flat → overfit signal; reject and log.

## §6 · Handoff
Loop back to **E01/E02** for the next round; at epoch boundaries hand the round history to **E05 Meta-Review**.

---

## 📍 Next-Read
| Context | Next |
|---------|------|
| End of a round-batch | → `e05-meta-review.md` |
| Anti-pattern detectors | → `../shared/anti-patterns.md` |

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**

# Methodology · SkillOpt → A Manual, Runnable Loop

> **Role**: The cognitive foundation. Read before running any mode. Explains the mapping, the why, and — critically — the limits.
> **Source note**: Distilled from Microsoft Research, *SkillOpt: Executive Strategy for Self-Evolving Agent Skills* (May 2026): https://www.microsoft.com/en-us/research/publication/skillopt-executive-strategy-for-self-evolving-agent-skills/ . This implementation adds local reproducibility, regression-floor, and observable-evidence safeguards; those additions are <UserName> operational controls, not claims from the paper.

## §1 · The One Idea
The agent's model weights are frozen. The one thing you *can* change is the text doc it carries. So stop hand-guessing that doc and instead optimize it like a weight — with a training loop.

## §2 · The Mapping (deep learning → text space)
| Deep learning | Here |
|---------------|------|
| Forward pass | **Rollout** — run the doc on a task batch (E01) |
| Gradient | **Reflection** — diagnose failures into edit directions (E02) |
| Weight update | **Edit** — add/delete/replace ≤4 rules (E03) |
| Learning rate | **Bounded edits + decay** — small steps, fewer later (E03) |
| Checkpoint | **Validation gate** — accept only if held-out score holds/rises (E04) |
| Momentum | **Slow/meta update** — protected cross-epoch consolidation (E05) |

## §3 · Why Restraint Wins
Unbounded rewriting scored *worse* in the source's ablations: when many changes land together, the gate can't attribute the result, so good and bad edits cancel in the signal. Same reason a too-large learning rate makes training oscillate. Hence ≤4 rules per round.

## §4 · Why Memory Matters
- **Rejected-edit log**: gated-out edits are kept so the next reflection doesn't re-propose them (negative feedback with memory).
- **Slow/meta update**: protected consolidations survive across rounds. Removing this kind of update collapsed a benchmark from 77.5 to 55.0 in the source — it is not optional.

## §5 · What "Good Learned Rules" Look Like
Three traits the source highlights: **extremely specific** (operational, not "check carefully"), **counter-intuitive** (humans rarely write them), **compact** (final docs ~379–1995 tokens, median ~920). Optimize toward those traits.

## §6 · The Hard Limit (AP-08)
This loop needs a task with an **automatable or at least reliable score** (exact-match / rubric / pass-fail). Open-ended work with no objective "did the score go up?" cannot be gated, so the loop can't run honestly there. For those, this Skill drops to QUICK heuristic suggestions and says so.

## §7 · Manual vs Automated
You can run this by hand (the 5 modes), or, if you have code + an automatable eval, the source's open-source trainer automates the same loop. Either way the contract is identical: rollout → reflection → bounded edit → gate → meta.

## §8 · What "Improvement" Means
The source method accepts an edit only when it **strictly improves** held-out validation. This skill therefore rejects ties. For stochastic or rubric-based evaluation, first measure baseline variation with repeated paired-seed runs and set `minimum_effect` above that noise; a gain that does not clear the threshold is inconclusive and must be rejected.

Aggregate score is not sufficient by itself. A candidate must also preserve predeclared protected metrics and critical task outcomes so an average gain cannot hide a severe regression.

---

## 📍 Next-Read
| Context | Next |
|---------|------|
| Start running | → `../engines/e01-rollout.md` |
| See anti-patterns | → `../shared/anti-patterns.md` |
| Return to master | → `../SKILL.md` |

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**

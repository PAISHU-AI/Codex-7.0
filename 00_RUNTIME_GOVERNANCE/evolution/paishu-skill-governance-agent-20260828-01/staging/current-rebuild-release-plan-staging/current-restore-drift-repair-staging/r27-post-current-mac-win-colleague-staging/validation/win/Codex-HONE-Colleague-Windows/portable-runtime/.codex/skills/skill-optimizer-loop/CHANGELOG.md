# CHANGELOG · skill-optimizer-loop

## v1.2 · 2026-07-15

Reproducibility and regression-safety upgrade.

- **Strict improvement restored** — ties no longer pass. Acceptance requires gain above a predeclared `minimum_effect`, matching the source method's strict held-out improvement rule.
- **Noise-aware gate** — stochastic/rubric evals require repeated paired-seed runs; inconclusive gains reject.
- **Frozen evaluation manifest** — task split, evaluator/harness/model versions, seeds, protected metrics, critical tasks, and document hashes are recorded before edits.
- **Regression floors** — aggregate gains cannot mask protected-metric drops or new critical-task failures.
- **Observable evidence boundary** — rollout records outputs, tools/actions, errors, and scores without requesting hidden chain-of-thought.
- **Machine validation** — added a standard-library Python validator plus passing/failing JSON fixtures.
- **Progressive loading repaired** — diagnosis no longer preloads every anti-pattern and delivery module.
- **AP-11 through AP-14 added** — flat/noisy acceptance, non-reproducible eval, aggregate-masked regression, and hidden-reasoning capture.

## v1.1 · 2026-06-10

Precision refinement (skill-forge M4 → M7). Six defects fixed, zero structure changed.

- **Boundary vs skill-forge** — new routing-disambiguation section in SKILL.md + loading-router; trigger words in `description` sharpened toward eval-driven signals ("with evals", "held-out gate", "these cases") to resolve overlap with skill-forge's "diagnose / improve / refine skill". Hand-off rule: structural complaints with no tasks/scoring route to skill-forge, not QUICK.
- **AP-09 No stop condition (new, P1)** — FULL-LOOP must declare a round budget (default 5) and end on a named condition: budget exhausted / 2 dry rounds / sub-noise-floor gains / user stop. Loop Contract rule 7; E04 calls it; E05 reports it; schema `round_budget` + `final.stop_condition`.
- **AP-10 Held-out leakage (new, P1)** — a held-out slice gated > 3 rounds becomes a second train set. Rotation cap at E04; Pro tier reserves a never-gated test slice scored exactly once at E05. Loop Contract rule 8; schema `heldout_reuse_count` / `test_slice_size` / `final.test_slice_score`; final-check items 13–14.
- **QUICK edit cap reconciled** — Loop Contract rule 9 now states the QUICK exception (≤2, ungated) that previously lived only in the Engine Loading Map.
- **Sufficiency defined** — "Info < 70%" now has a computation: doc 40 + tasks(≥5) 30 + scoring 30.
- **CHANGELOG added** (this file) — AP-12 fix.

## v1.0 · 2026-06

Initial release. Forged from SkillOpt methodology via skill-forge M1. 5 engines, 5 modes, 8 anti-patterns.

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**

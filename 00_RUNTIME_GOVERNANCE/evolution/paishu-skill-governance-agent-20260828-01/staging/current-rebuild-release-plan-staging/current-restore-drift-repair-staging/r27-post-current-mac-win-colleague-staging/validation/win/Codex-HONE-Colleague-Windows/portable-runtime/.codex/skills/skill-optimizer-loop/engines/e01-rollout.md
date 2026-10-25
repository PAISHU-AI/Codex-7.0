# E01 · Rollout — Run the Doc, Collect Failures

> **Analogy**: forward pass. Send a batch of real tasks through the agent *while it carries the current doc*, and record what happened.

## §1 · Position
First engine of FULL-LOOP. Produces the raw evidence everything downstream depends on. No rollout = no gradient = nothing to optimize.

## §2 · Responsibilities
1. Confirm the **scoring criterion** exists (exact-match / rubric / pass-fail). If absent, stop and route to the master's gate rule — do not invent one silently.
2. Freeze an **evaluation manifest** before baseline: task IDs and train/held-out/test membership, evaluator/rubric version, harness and model configuration, random seeds, protected metrics, critical task IDs, and source-doc SHA-256.
3. Split tasks into **train** (drives edits), **held-out** (gates edits), and optional never-gated **test**. Never optimize on held-out or test tasks.
4. Measure baseline noise. Deterministic evals need one stable run; stochastic or rubric-based evals need repeated paired-seed runs and a predeclared `minimum_effect` above observed noise.
5. Run the batch with the current doc attached; for each task record input ID, observable tool/action digest, output, errors, score, and pass/fail. Never request hidden chain-of-thought.
6. Tag each failure with a short symptom label (e.g. `wrong-entity-length`, `formula-not-evaluated`, `revisited-location`).

## §3 · I/O Contract
- **Input**: current doc (Sₜ) + task batch + scoring criterion.
- **Output**: frozen evaluation manifest + baseline rollout record + measured noise/`minimum_effect` + per-task observable evidence and score summary.
- **Precondition**: ≥ 5 tasks recommended; a held-out slice reserved.

## §4 · Anti-Patterns Bound
- **AP-03** (no validation set): if no scoring criterion, refuse to proceed to edits.
- **AP-06** (overfit): enforce the train/held-out split here, at the source.
- **AP-12** (non-reproducible eval): freeze the manifest and source hash before edits.
- **AP-13** (aggregate-only regression): declare protected metrics and critical tasks up front.
- **AP-14** (hidden reasoning capture): record observable actions, not chain-of-thought.

## §5 · Failure Modes
- Too few tasks → symptom labels are noise. Ask for more or widen QUICK assumptions.
- Scoring criterion is subjective → flag AP-08; reliability of the whole loop drops.

## §6 · Handoff
Pass the rollout record (especially the failure subset + symptom tags) to **E02 Reflection**.

---

## 📍 Next-Read
| Context | Next |
|---------|------|
| Have failures, need diagnosis | → `e02-reflection.md` |
| Unsure about scoring | → `../references/methodology.md` |

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**

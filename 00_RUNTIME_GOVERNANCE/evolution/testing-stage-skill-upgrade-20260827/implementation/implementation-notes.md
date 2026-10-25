# CTO Candidate Implementation Notes

- Scope: isolated candidate upgrades for `09-testing` and `40-qa-pro` only.
- `testing`: focused authoring and repair with framework discovery, behavior/risk targets, four case lanes, contract seams, coverage delta, untestable list, and narrow-first execution.
- `qa-pro`: testing-stage impact selection, absent-graph fallback, deterministic DAG/batches, failure clustering, selective retry, coverage/risk reconciliation, typed handoffs, unified receipt, and optional frozen model-evaluation planning.
- Helper posture: Python standard library, deterministic parsing/planning/validation only; commands remain inert token arrays.
- Explicit exclusions: no release orchestration, provider invocation, network, credentials, project-runtime dependency, Portable apply, Live synchronization, Current rebuild, or promotion plan.

## Bounded Repair Round 1

- Corrected the verification receipt capability-matrix binding and added an equality test against both the frozen manifest and source bytes.
- Tightened receipt validation for exact top-level and nested structures, required source references, optional model-evaluation evidence, and semantic retry invariants.
- Added `deterministic_validation` to never-retry classes and rejected attempts beyond the declared maximum or any `retry_allowed` mismatch.
- Changed nonempty but unrelated dependency graphs to deterministic `absent_graph_fallback`, while preserving graph mode when traversal reaches a catalog relation.
- Added CQO-derived positive and negative regression cases without broadening candidate scope.

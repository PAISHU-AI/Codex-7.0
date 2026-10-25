---
name: qa-pro
description: Orchestrate a bounded software testing stage with impact selection, dependency-aware batches, narrow-first execution planning, typed failure handling, selective retries, coverage gaps, handoffs, and one machine-readable receipt. Use after test targets exist or when several related test suites must be planned and reconciled; not for release orchestration.
---

# QA Pro

Coordinate the testing stage from scoped impact to a unified evidence receipt. This Skill plans and reconciles testing work; it does not claim production readiness, execute browser journeys, measure performance, own red-green-refactor, or update project memory.

## Inputs

- changed targets and risk labels
- optional dependency graph and test catalog
- inert command token arrays
- dependency and resource limits
- existing results and coverage evidence
- retry ceiling and stop conditions

## Workflow

1. Validate inputs. Treat commands as inert arrays of tokens; never invoke them from a helper.
2. Select impacted tests from the supplied graph and explicit coverage links. If the graph is absent or unusable, apply the deterministic local fallback and mark `selection_mode=absent_graph_fallback`.
3. Build a dependency DAG. Reject cycles. Produce stable lexical order and bounded batches constrained by dependency, parallelism, and declared resource budgets.
4. Plan a narrow-first ladder: directly affected tests, contract/integration seams, broader regression, then typed handoffs. Broader stages do not erase a narrow failure.
5. Ingest results and cluster failures by typed class plus normalized signature. Preserve every source result reference.
6. Retry only bounded, explicitly eligible operational classes. Assertion, security, data-integrity, contract, authorization, and deterministic validation failures are never retried.
7. Reconcile measured coverage delta separately from risk gaps and unexecuted targets. Never infer coverage from pass counts.
8. Emit one `test-execution-receipt` that records selection, DAG, batches, commands, results, clusters, retries, coverage, handoffs, residual risk, and status.

## Typed Handoffs

- Browser journey execution: `e2e-testing` or `webapp-testing-pro`.
- Performance measurement: `performance`.
- Red-green-refactor workflow: `tdd-pro`.
- Production readiness: `production-audit`.
- Project-memory consistency: `project-assistant`.
- Focused test authoring or repair: `testing`.

Handoffs are explicit unresolved work; they are not fabricated results and do not authorize external effects.

## Optional Model Evaluation

An optional model-output evaluation module may plan evaluation against a frozen golden set, calibrated scorers, and a pinned baseline. Keep quality regression separate from drift and cost. The module produces only plans or ingests supplied results; it never invokes a model or provider. Read [references/model-evaluation.md](references/model-evaluation.md) when this mode is requested.

## Resources

- [references/orchestration-contract.md](references/orchestration-contract.md): selection, DAG, retry, clustering, and fallback rules.
- [references/test-execution-receipt.schema.json](references/test-execution-receipt.schema.json): machine-readable receipt contract.
- `scripts/qa_planner.py`: deterministic standard-library planning and validation helper.

## Stop Conditions

Stop `blocked` on malformed input, a dependency cycle, an unsafe retry request, or an invalid receipt. Return `partial` when valid completed evidence exists but handoffs, unexecuted tests, unavailable coverage, or risk gaps remain.

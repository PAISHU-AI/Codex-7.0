# Testing-Stage Orchestration Contract

## Impact selection

Prefer an explicit dependency graph plus test-catalog coverage links. Traverse graph edges from changed targets, then select reached test identifiers and tests whose `covers` entries intersect changed or reached nodes. Label the result `dependency_graph` only when at least one reachable graph-derived node contributes to a selected test. Direct catalog coverage of a changed target does not make an unrelated graph usable. Sort identifiers lexically.

When the graph is absent, empty, or has no usable nodes, select catalog entries whose `covers` intersect changed targets. If none match, select the lexically first local or smoke candidate within the configured fallback limit. Record why fallback was used and retain uncovered changed targets as risk gaps.

## DAG and batches

Each test may declare dependencies by test identifier. Reject unknown dependencies and cycles. At each step, choose only ready nodes, sort them lexically, and form a batch that respects `max_parallel`, `max_batch_size`, and each declared resource budget. A test larger than a total budget is blocked, not silently dropped.

## Narrow-first ladder

1. Directly affected focused tests.
2. Contract and integration seams.
3. Broader regression tests.
4. Typed external handoffs.

## Failure classes

Eligible for a bounded retry: `timeout`, `transient_environment`, `resource_contention`, `flaky_observation`.

Never retry: `assertion`, `security`, `data_integrity`, `contract`, `authorization`, `validation`, `deterministic_failure`.

Unknown classes are not eligible. Retry eligibility never overrides the configured attempt ceiling, idempotency requirement, or a stop condition.

## Failure clustering

Cluster by typed class and a normalized signature derived from stable error code and bounded message text. Keep result references; do not retain raw secrets or unbounded logs.

## Commands

Commands are arrays of nonempty string tokens. They remain inert data. The helper contains no process execution, shell evaluation, network, credential, provider, or project-runtime integration.

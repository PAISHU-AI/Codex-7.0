# Catalog-Drift Settled Mutation Recovery Contract

Read When: terminating a nonterminal successor whose bound catalog or Queue engine drifted after a narrowly completed runtime mutation.
Owner: PAISHU CEO Agent plus an independent Rule Governor.
Update Trigger: catalog-drift successor termination, manifest refresh handler identity, G15 Current target set, phase-slice receipt schema, or verification evidence changes.
Validation: run the frozen candidate evaluation, all existing Queue tests, and the full CEO Agent validator before any promotion review.

## Sole Exception

Catalog-drift successor termination continues to reject every receipt with `runtime_mutation=true` except these two settled classes:

1. `REMEDIATE-REFRESH-MANIFESTS`, only when its handler remains `generate-runtime-governance-manifests`, task status and result outcome are `SUCCEEDED`, its lease is absent, and its standard redacted receipt is structurally valid.
2. A dynamic `REMEDIATE-SLICE-*` receipt, only when the definition and binding are A4, the parent Finding is exactly `G15-CURRENT-PACKAGE-FRESHNESS`, the target set is exactly the six `CURRENT_PACKAGE_TARGETS` resolved from the Queue project root, task status and result outcome are `SUCCEEDED`, its lease is absent, and all six typed SHA-256 verification entries are present and valid.

Wrong, extra, duplicate, or drifted targets; any other Finding or phase; `FAILED`, `MANUAL_CHECK`, `RUNNING`, active lease, missing or malformed verification, wrong handler, and unknown mutation tasks fail closed. The exception preserves only immutable receipt hashes for terminal recovery. It does not rehabilitate the old Queue, claim the old result is current, rerun a mutation, grant approval, replace Current, or change Portable or Live.

## Promotion Boundary

This candidate is isolated evidence only. Promotion requires a later Rule-Governor transaction bound to exact candidate and canonical target hashes. Live mirror, Current rebuild, Queue mutation, cleanup, provider access, and memory mutation remain excluded.

<!-- PAISHU_META updated_at=2026-08-22T00:00+08:00 last_verified_at=2026-08-22T00:00+08:00 authority_scope=candidate source_hash=pending freshness_status=candidate supersedes=none -->

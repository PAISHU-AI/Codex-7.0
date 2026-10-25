# Catalog-Drift Settled Mutation Recovery Contract

Read When: terminating a nonterminal successor whose bound catalog or Queue engine drifted after a narrowly completed runtime mutation.
Owner: PAISHU CEO Agent plus an independent Rule Governor.
Update Trigger: catalog-drift successor termination, manifest refresh handler identity, G15 Current target set, phase-slice receipt schema, or verification evidence changes.
Validation: run `tests/test_catalog_drift_settled_mutation_recovery.py`, all Queue tests, and the full CEO Agent validator.

Catalog-drift termination admits `runtime_mutation=true` only for a lease-free successful `REMEDIATE-REFRESH-MANIFESTS` receipt using the fixed manifest handler, or a lease-free successful A4 G15 Current phase slice whose target set exactly equals the six resolved `CURRENT_PACKAGE_TARGETS` and whose six typed SHA-256 verification entries are complete. All other mutation receipts fail closed.

The historical engine digest is accepted only in the private read-only catalog-drift source validator. It is derived from one consistent persisted A3/A4 approval identity and is used only to revalidate engine transitions, approvals, and prebinding scope. It is not exposed to ordinary validation, CLI mutation, claim, retry, continuation, authorization, or execution.

A terminal predecessor remains governed by its existing terminal marker and preserved successful-result hashes; the successor policy does not reinterpret or authorize its historical mutations. This recovery never reruns work, rehabilitates freshness, grants approval, writes a Queue, or modifies Portable, Live, Current, memory, cleanup, or provider state.

<!-- PAISHU_META updated_at=2026-08-22T00:00+08:00 last_verified_at=2026-08-22T00:00+08:00 authority_scope=candidate source_hash=pending freshness_status=candidate supersedes=none -->

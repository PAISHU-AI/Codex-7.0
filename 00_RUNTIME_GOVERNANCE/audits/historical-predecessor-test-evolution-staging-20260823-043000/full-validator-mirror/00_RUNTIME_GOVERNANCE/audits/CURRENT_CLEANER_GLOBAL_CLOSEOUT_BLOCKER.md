# Cleaner Global Closeout Blocker

Evidence lifecycle marker: `superseded-by-current-candidate-validation`.

This file remains immutable time-point evidence for the earlier Queue-engine state and its 41-test/4-error result. The later independent `EVOLVE_AGENT` review is recorded in `00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-phase-slice-v2-20260719/BLOCKER.md`; it confirmed that the four focused failures were no longer current, then stopped fail-closed when the complete Canonical Portable evaluator inventory changed again after evaluation freeze. This marker does not rewrite or invalidate the historical observations below.

Read When: Before resuming the Cleaner Live synchronization, the Current-package rebuild, or any `paishu-ceo-agent` REMEDIATE queue created on 2026-07-19.
Owner: Independent Rule Governor + Runtime Agent owner.
Update Trigger: The canonical queue engine is replaced by a fully validated candidate, or the blocked queues are superseded by an explicitly documented current transaction.
Validation: Re-run the focused queue tests, validate the exact queue ledger with the canonical engine, then run the complete CEO validator before binding any A3/A4 approval.

## Status

- Terminal status for the present `GLOBAL_CONTROL_PLANE` transaction: `blocked`.
- Finding ID: `G12-CEO-QUEUE-ENGINE-CONCURRENT-DRIFT`.
- Severity: `blocker`.
- Finding status: `open`.
- Action classification: `manual_only` in this transaction; any repair belongs to a separate `CEO_SCOPE_V1 / EVOLVE_AGENT` transaction.
- Audited-assets mutation: `false`.
- Live synchronization performed: `false`.
- Current directory/ZIP/checksum rebuild performed: `false`.
- Platform escalation requested: `false`.

## Queue And Lineage Evidence

- The resumable queue is `queue-6eae73775501f2925b42db09`, Run ID `run-20260719-183556-global-control-plane-audit`, revision `111`, stage `REMEDIATE`, state `WAITING_APPROVAL`.
- Its completed STATUS/AUDIT lineage is Audit ID `audit-20260719-183556-global-control-plane`; the strict seven-artifact validator passes with 15 domains, 31 evidence rows, 19 findings, and 1,793 inventory assets.
- Its continuation marker binds queue-engine SHA-256 `b1ec92a382f1c81628337e836e48bce117bba7a278a03abe823c0d942b47c9ba`.
- Current Canonical Portable `task_queue.py` has SHA-256 `690cb331a159a34375ca05ec8b5c68df2d38151f504f8eff844861fc87782724`; the canonical validator therefore fails with `continuation engine identity drifted` before any queue mutation.
- Queue file SHA-256: `9e9f17314d6ed3bfea319f9e51408af034007d2304a4d2afe69008fc82b32fc1`.
- A second externally created queue, `queue-4fc2e66432d7b4bb2a348bba` / `run-20260719-213000-phase-slice-audit`, exists at revision `0`, target `AUDIT`, stage `STATUS`, state `RUNNING`. It has no STATUS task execution, Audit lineage, Finding snapshot, plan, approval, or post-audit evidence and was not created or adopted by this transaction. Its queue-file SHA-256 is `adaca13543f9d4d9ea626c7a1b15406a4109d876a0f0a5c7264445170ed903ff`.

## Concurrent Canonical Drift

The Portable CEO resource changed outside this transaction while the old Queue was waiting for approval. The observed v2 change set includes:

- `contracts/control-plane-contract.md` SHA-256 `4ce7b642864d71515298f09a6e095b0c9ac3de44b9febcfd99bb053e9098af49`;
- `contracts/status-audit-remediate-queue.md` SHA-256 `483bc710e7486696f1b01973c102ebaf4ac8e721aa17df076d0d3c922eda05ab`;
- `scripts/task_queue.py` SHA-256 `690cb331a159a34375ca05ec8b5c68df2d38151f504f8eff844861fc87782724`;
- `scripts/validate_ceo_run.py` SHA-256 `8adf8ba4ba4e0ea53487b2582db1d5b178a6cca62b02001fcb0ab83b7de44e7d`;
- `tests/test_queue_e2e.py` SHA-256 `6787bd3ec65a4192b19c0a9c2d6c0a9f8e732e5e9dc32a848712e320848c5229`;
- `tests/test_task_queue.py` SHA-256 `1039ff528086f288650d4efc1bb298c7260bc03a37e4caff802d26703990a0d7`;
- `tests/test_validate_ceo_run.py` SHA-256 `7d315d45e09e571f08b490e026ee2221d1523d5e4130c61c8b2c555dab4459db`.

The 103-task catalog remains SHA-256 `c39fae2c9a11a9d9424ee5365784bed96ea305a3bd2bd7e1292458ce05dc6067`, and the capability registry remains SHA-256 `baa70a8ff8e66018ca25d9c1885779779718056c4527831d483cf54596549708`. This is queue-engine/approval-contract drift, not catalog or capability-registry drift.

## Reproducible Failure

Command:

```text
PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest tests.test_task_queue tests.test_queue_e2e
```

Observed result: `Ran 41 tests`; `FAILED (errors=4)`.

The four errors are:

1. `test_a3_expired_lease_needs_reapproval_then_blocks_at_exhaustion`;
2. `test_cloned_complete_audit_continues_same_queue_id_through_closeout`;
3. `test_full_status_audit_remediate_verify_closeout_with_finding_lifecycle`;
4. `test_phase_slices_partition_mixed_a3_a4_targets_and_rebind_approval`.

All fail in `REMEDIATE-TARGET-BINDINGS -> apply_target_bindings` with `finding_bindings[0] fields mismatch` or `finding_bindings[1] fields mismatch`. The current v2 engine requires the target-binding row to omit `phase_slices` and later use the separate `bind-phase-slices` surface, while the current v2 E2E fixtures and the queue contract still model phase partitions as part of the target-binding input. The active Agent runtime and project governance document do not yet describe this v2 approval-contract migration. No formal legacy-continuation refresh/rebind command exists in the current CLI.

## Fail-Closed Decision

- Do not edit the old Queue continuation marker or reconstruct its revision-102 prefix.
- Do not use the Live v1 engine to authorize mutation after Canonical Portable has changed.
- Do not adopt the externally created revision-0 AUDIT queue as evidence of a completed current STATUS/AUDIT.
- Do not synchronize Live or replace Current until an independently governed engine candidate passes and a fresh queue binds its exact engine identity, plan, targets, pre-hashes, and current user approval.
- Preserve both queues as evidence; do not delete or relabel either as completed.

## Separate EVOLVE_AGENT Candidate

Minimal bounded scope:

- `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py`;
- `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_ceo_run.py`;
- the two phase-slice contract sections;
- `tests/test_task_queue.py`, `tests/test_queue_e2e.py`, and `tests/test_validate_ceo_run.py`;
- a documented, fail-closed decision for legacy continued queues: an explicit hash-bound migration surface or an explicit permanent rejection. Silent marker rewrite is forbidden.

Frozen evaluation must include the current 41 focused tests, the four failing cases above as critical cases, negative controls for engine/hash drift, partial partitions, A3 targets containing Live/Current paths, stale approvals, cloned ledgers, overlapping slices, and validator/contract mismatch. Promotion requires strict zero critical failures, the complete CEO test/eval suite, an independent Rule Governor review, exact Portable-first A3 approval, separate A4 Live parity approval, a fresh-session verification, Current rebuild/package/restore/freshness/checksum/full-release gates, and Current-only cleanup. The running CEO transaction must not approve, promote, or finally validate this candidate.

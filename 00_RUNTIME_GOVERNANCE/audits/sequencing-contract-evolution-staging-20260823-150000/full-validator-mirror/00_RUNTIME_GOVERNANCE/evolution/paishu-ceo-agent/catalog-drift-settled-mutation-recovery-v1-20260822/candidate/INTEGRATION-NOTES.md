# Frozen Integration Notes

The later Rule-Governor promotion must integrate the candidate into `scripts/task_queue.py` without using a global monkey patch:

1. Add a private, read-only `catalog_drift_engine_sha256` parameter to `validate_queue_data`.
2. Admit that parameter only from `validate_catalog_drift_successor_source`, only after the strict call fails with the exact error `REMEDIATE approval engine identity drifted`, and only when `settled_historical_engine_sha256` derives one digest from all persisted A3/A4 approvals.
3. Use that digest for the engine-transition `new_engine_sha256` comparison, approval-engine comparison, and `prebinding_scope_digest` recomputation during this one historical validation call. Keep `verify_catalog=false` and historical target reads disabled except for already-bound plan evidence.
4. After historical structure validation, call the candidate `catalog_drift_receipt_hashes`. It remains the final narrow gate for the two settled mutation classes.
5. Do not expose the historical parameter through CLI, mutable handlers, ordinary Queue validation, claim, retry, continuation, cancel, or authorization creation.

The frozen shadow test emulates the effective historical engine context in memory solely to prove the old Queue is otherwise structurally valid. Production integration must pass the digest explicitly and locally.

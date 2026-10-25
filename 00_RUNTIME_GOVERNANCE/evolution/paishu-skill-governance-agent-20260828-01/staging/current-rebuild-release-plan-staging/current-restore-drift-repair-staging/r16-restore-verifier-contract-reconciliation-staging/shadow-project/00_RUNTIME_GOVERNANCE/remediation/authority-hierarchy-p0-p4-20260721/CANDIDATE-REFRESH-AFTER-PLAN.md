# Candidate Refresh After Plan Registration

schema_version: paishu-ceo-agent/a3-candidate-refresh-v1
queue_id: queue-cd120f45851f4501f853e46e
queue_revision: 98
mutation_authority: false
portable_apply_performed: false
live_sync_performed: false
current_rebuild_performed: false

## Reason

The isolated full-runtime audit identified one false-positive security-scan blocker in a durable-memory rejection test: a simulated API key was present as one continuous source literal. The fixture now constructs the same rejected runtime value from two non-secret source fragments, so the privacy rejection behavior remains covered without causing the Portable source scanner to report a credential.

## Binding continuity

- Previous candidate manifest SHA-256 recorded by the completed A2 plan result: `c058acde6002ff175e66e670031e76c727e7757e0f83b2c6b0c063f7998c2909`.
- Refreshed candidate manifest SHA-256: `e1810f08e0247fd4a15f5985e49e041a34df1a6abf4021ce42a95f7316513b2d`.
- Target count remains `69`; exact target set remains byte-identical to the three immutable phase-slice bindings (`sets_equal=true`).
- Current target pre-hashes, `plan_digest`, `target_bindings_digest`, and `phase_slice_bindings_digest` did not change.
- The refreshed post-image is not approved by this supplement. Any A3 approval must cite the refreshed manifest digest and the current Queue revision/digests.

## Verification

- Durable-memory reconciliation tests: `16/16` passed.
- Isolated candidate/full mirror audit: `ok=true`, zero Portable/Live simulated diffs, zero sensitive-content hits, one active route, Agent and Agent-Skill validation passed, role activation passed.
- Queue validation: revision `98`, state `WAITING_APPROVAL`, task count `101`, valid.


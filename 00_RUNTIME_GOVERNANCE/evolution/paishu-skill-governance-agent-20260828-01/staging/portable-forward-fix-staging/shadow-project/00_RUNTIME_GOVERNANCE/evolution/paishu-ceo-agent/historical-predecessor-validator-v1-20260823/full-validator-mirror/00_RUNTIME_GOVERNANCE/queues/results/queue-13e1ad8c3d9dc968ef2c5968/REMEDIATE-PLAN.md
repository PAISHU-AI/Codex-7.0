# REMEDIATE Frozen Plan

- Queue ID: `queue-13e1ad8c3d9dc968ef2c5968`
- Run ID: `global-remediate-20260731-031253`
- Catalog SHA-256: `6f90d974fbe88b4481b3ac6d2dd145bb353166fde2bc6162c444bb832bf30ba5`
- Audit ID: `audit-20260731-031253`
- Finding snapshot SHA-256: `4b97c778b2eda9f2ed7e38144d3fb5289ff21e9f8547915439588200e56491a2`
- Mutation authority: `false`

## Boundary

This artifact freezes the remediation plan and target pre-hashes only. It does not authorize or perform memory writes, Live sync, Current rebuild, cleanup, provider actions, or promotion.

Bucket A (`agently-mail` Portable -> Live three files) was already applied under the earlier v4 authorization before the v5 queue instruction was observed. It is recorded here as a prior host-side side effect, not as a mutation performed by this queue.

## Buckets

- G08 memory drift: 16 Live-only, 14 Portable-only, 20 differing entries from the verified drift report; 70 exact file targets bound for later A3/A4 split.
- G09 project memory/evidence: 6 exact project evidence targets bound.
- G10 knowledge/vector evidence: 3 exact knowledge evidence targets bound.
- G14 restore readiness: 5 exact restore/manifest targets bound.
- G15 Current package stale: 1 Current package target bound.
- G11 provider smoke: manual-only, no engine target and no provider action in this run.

## Target Binding Digest Source

- Details JSON: `00_RUNTIME_GOVERNANCE/queues/results/queue-13e1ad8c3d9dc968ef2c5968/REMEDIATE-PLAN-details.json`
- Details SHA-256: `e49bc33b9b250e80519260a08ef6eae19ce1c45bbb3152d739dfaed999638ca8`

## Next Gate

`REMEDIATE-TARGET-BINDINGS` may freeze the above targets. `REMEDIATE-APPROVAL-GATE` must then stop for explicit plan-bound approval before any write action.

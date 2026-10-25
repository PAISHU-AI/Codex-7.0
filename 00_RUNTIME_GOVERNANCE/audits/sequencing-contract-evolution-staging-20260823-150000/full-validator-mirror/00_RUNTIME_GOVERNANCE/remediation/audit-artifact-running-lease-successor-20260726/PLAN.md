# Queue-bound post-audit generator lease repair

Status: FROZEN AUTHORIZED_APPLY

Successor Queue: `queue-25c15b32c8338795e901510f`

Predecessor Queue: `queue-90c2642ae884c1bdca612763`

Predecessor failure: `VERIFY-POST-AUDIT-GENERATE-ARTIFACTS` was correctly
claimed and `RUNNING` with a valid lease, but its generator preflight accepted
only `READY` and therefore rejected the task before writing its isolated output.

## Exact bound targets and pre-hashes

### A3 Portable

- `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/generate_audit_artifacts.py`
  - SHA-256: `35f299f12cb8020536282407baa7a33aa9bb8a67c0e70cf2901b752925c921ca`
- `portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_generate_audit_artifacts.py`
  - SHA-256: `2484012b22123e4d33a91f2c9f0ab83836e09452e2664eb46dded64f480f34e5`

### A4 Live mirror

- `/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/generate_audit_artifacts.py`
  - SHA-256: `35f299f12cb8020536282407baa7a33aa9bb8a67c0e70cf2901b752925c921ca`
- `/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/tests/test_generate_audit_artifacts.py`
  - SHA-256: `2484012b22123e4d33a91f2c9f0ab83836e09452e2664eb46dded64f480f34e5`

## Frozen non-mutable bindings

- Catalog SHA-256: `df004b45f62b6d178736e3bc7fa8f41519fefc2639cb4c5736902ab392438208`
- Capability registry SHA-256: `c9c0a57757d731d4399cbad34e233a4d7bfe7843061cb123391d102921376d7c`
- Successor Queue SHA-256 before apply: `76792d6d47da44f3e3be062ce20901438efc4431b2a6f4e2070c00f8faa04857`
- New post-audit output: `00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260726-220001` (confirmed absent)

## Authorized repair and verification

1. Preserve the existing initial-AUDIT `READY` and lease-free preflight.
2. Permit the post-AUDIT generator only for its exact task while it is `RUNNING`
   with a non-expired matching lease; reject all other post-AUDIT statuses, task
   identities, absent leases, malformed leases, and expired leases.
3. Run only the focused generator regression suite, then the Agent validator.
4. Mirror exactly those verified Portable source and test files to the Live Agent
   path under the user-approved A4 boundary.
5. Run successor STATUS/AUDIT, then only the successor-bound distinct post-audit
   artifact generation and strict validation; any target, hash, approval, or
   output-path drift stops the transaction.

No deletion, external service, queue-engine semantic change, or mutation of any
other runtime asset is authorized.

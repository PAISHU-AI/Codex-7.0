# Queue-bound audit artifact generator plan

Status: AUTHORIZED_APPLY

Action class: A3 (Portable generator, focused tests, and this governance plan only)

Queue: `queue-682886e27e64e99970107b68`

Queue revision: `86`

Queue SHA-256: `2be55dff525818ed2e0ee9577387b43ee4fd0b05914af6bc0d2eda9e74c9e678`

Audit directory: `00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Global-Audit-20260722-223500` (confirmed absent before apply)

## Root cause

`AUDIT-GENERATE-ARTIFACTS` is the current READY queue task, but the Portable
Agent has only the seven-artifact contract and strict validator. It has no
queue-bound generator, so no fresh artifact set can be created for the current
Queue without manually reusing or fabricating historical evidence.

## Exact mutable targets and pre-hashes

- `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/generate_audit_artifacts.py`
  - pre-hash: `missing`
- `portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_generate_audit_artifacts.py`
  - pre-hash: `missing`
- `00_RUNTIME_GOVERNANCE/remediation/audit-artifact-generator-20260722/PLAN.md`
  - pre-hash: `missing`

## Frozen non-mutable bindings

- Queue engine: `00cff392221334bc12abb3be4d516e28e237d044aeed29d7ee335edef54d63db`
- Strict artifact validator: `d75e443ce026a89218aa63095c55a121d93cc34269559b586a384f7989d5a765`
- Catalog: `df004b45f62b6d178736e3bc7fa8f41519fefc2639cb4c5736902ab392438208`
- Capability registry: `c9c0a57757d731d4399cbad34e233a4d7bfe7843061cb123391d102921376d7c`

## Apply and verification

1. Generator accepts only an absolute, non-symlink, current Queue that passes the existing strict queue validator and has `AUDIT-GENERATE-ARTIFACTS=READY`.
2. It creates only the Queue-bound previously absent audit directory and writes exactly seven redacted UTF-8 artifacts.
3. Focused tests prove strict acceptance, tamper rejection, and existing/old-directory rejection.
4. Run the existing strict validator, Portable capability validator, catalog validator, and absolute-path Queue validation.
5. Execute only `AUDIT-GENERATE-ARTIFACTS` and `AUDIT-VALIDATE-ARTIFACTS` after the focused implementation checks pass.

No queue mutation occurs until the generator has emitted a strictly valid fresh
artifact set. This plan authorizes no Live mirror, Current rebuild, memory
mutation, G08/G09/G14/G15 apply, sync, deletion, installation, or new Queue.

# AUDIT-KNOWLEDGE handler root-binding repair plan

Status: AUTHORIZED_APPLY
Action class: A3 (Portable only)
Queue: `queue-682886e27e64e99970107b68`
Queue revision: `32`
Queue path: `00_RUNTIME_GOVERNANCE/queues/queue-20260722-223348-fresh-remediate-successor.json`

## Current binding

- Catalog: `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json`
  - SHA-256: `df004b45f62b6d178736e3bc7fa8f41519fefc2639cb4c5736902ab392438208`
- Capability registry SHA-256: `c9c0a57757d731d4399cbad34e233a4d7bfe7843061cb123391d102921376d7c`
- Queue SHA-256: `0ea55c57c91ded84c8cf91d77de9a82fd65a03173fac382a7c0fe094faff721c`
- Selected task: `AUDIT-KNOWLEDGE`, status `READY`, handler `audit-knowledge-governance`.

## Finding and bounded change

The handler builder derives `knowledge_governance.py` from the queue-bound
Portable catalog. Its `agent-readonly` preflight instead derives the allowed
root from the executing engine file. When the live mirror executes a queue bound
to Portable, the legitimate Portable script is outside that live root and is
rejected as `HANDLER_INPUT_OUTSIDE_ROOT`.

Change only the Portable queue engine to derive the `agent-readonly` allowed
root from `queue.catalog_path`, matching the handler builder. Add focused
regression coverage for a regular script below that bound Agent root, an outside
script, and a symlinked script. No catalog, queue, Live, Current, memory, or
G08/G09/G14/G15 remediation target may change.

## Exact mutable targets and pre-hashes

- `portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py`
  - `07a4a3930f838be0503c5ae5cce18b843c5cc1be0bea9e2ed16f27b7d1a1fbd9`
- `portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_failure_governance.py`
  - `dff60010323ba6d96267eff5c8e9ac780e61ae385ac38806bd8e5cb45f042c9b`

## Verification

1. Run the focused preflight regression test.
2. Run the Portable Agent validator, capability validator, and catalog validator.
3. Run `AUDIT-KNOWLEDGE` handler preflight against the frozen queue without
   claiming, executing, or writing the queue.
4. Revalidate queue revision, SHA-256, catalog hash, registry hash, and task state.

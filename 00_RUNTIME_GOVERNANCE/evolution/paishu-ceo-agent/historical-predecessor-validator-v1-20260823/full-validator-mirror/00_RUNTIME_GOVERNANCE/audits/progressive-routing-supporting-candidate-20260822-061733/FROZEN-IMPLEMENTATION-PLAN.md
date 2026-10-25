# Frozen Phase 1 implementation plan

Status: `waiting_A2`  
Mutation authority: `false`  
Queue: `queue-6b1f72a1c5752c433a764046`
Plan digest: `a235c6db7e2c25dee6729acf60861c42165412e3ee336cbb7a714c6a5e432e51` using `sha256(canonical-json-without-plan-digest-fields)`  
Target-set digest: `4a7071f4a4c7285cbe4d88261a899d0fa0e3fbd0c4c4b99d4947c58cad5b2df5`

Phase 1 proposes only a Portable-first machine Registry, JSON Schemas, validator/tests and the four exact zero-scan fixes listed in `FROZEN-IMPLEMENTATION-PLAN.json`. It does not authorize those changes.

The user must approve the exact target set and current pre-hashes. Apply must then obtain independent platform permission, re-check every target and plan digest, and stop on drift. New files must still be absent; the four scanner files must still match `2f30cd9d...8526f19`; `runtime-version.json` is included only if the Registry becomes a direct Runtime dependency.

Phase 1 remains Shadow-only: no production route replacement, Live synchronization, Current rebuild, deletion, provider call, release or permission change. Passing unit tests is not release acceptance.

Validation must prove non-zero canonical `.codex` coverage, stable IDs, exact V1 gate order, one primary Owner, zero forbidden edges, Markdown/Registry parity, L1→L2 escalation, and safety-critical Shadow equivalence.

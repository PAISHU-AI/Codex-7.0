# Authority Hierarchy and Cleaner P0-P4 Candidate Validation

schema_version: paishu-ceo-agent/a3-candidate-validation-v1
queue_id: queue-1993f9571d3e6f8dd08cd68e
run_id: authority-hierarchy-p0-p4-20260721-023003
audit_id: audit-20260721-023003
phase: PLAN
mutation_authority: false
portable_apply_performed: false
live_sync_performed: false
current_rebuild_performed: false

## Frozen candidate

- Candidate manifest SHA-256: `3918de363450c386e64249f2f103613bad74ce3ddc06fd3256d4db9645159afb`
- A3 plan SHA-256: `f652a3292f28b639c28eb47ad5196b05a02301532645b03756b44d5abb33e886`
- Exact changed targets: 31 total; 21 for `G02-AUTHORITY-HIERARCHY-CONTRACT-DRIFT`, 10 for `G12-CLEANER-P0-P4-SCHEMA-MIGRATION`.
- New targets: authority hierarchy contract, machine registry, and focused negative test.
- Every existing target pre-hash was re-read from the canonical project when the manifest was generated. Undeclared changed staging files fail closed.

## Independent validation

- CEO isolated suite: 366/366 passed.
- Cleaner isolated suite: 72/72 passed.
- Cleaner portable-only validator: passed; 26 evals, 13 negative controls, `errors=[]`.
- Runtime-version contract test: passed.
- Runtime-version audit: `ok=true`, `runtime_version=6.0`, `errors=[]`.
- Superseded authority-language scan: zero matches across the staged CEO runtime and contracts.
- Staging cache scan: zero `__pycache__` directories and zero `.pyc` files.

## Pre-freeze defects found and corrected

1. Cleaner legacy v1 IDs were initially not byte-exact for protected and missing-fingerprint cases. The v2 migration map now preserves the old protected short payload, the old `None`/`none` distinction, and the old P3 mapping for newly classified P1 build/cache items.
2. The top-level Cleaner validator still required the retired `ordinary P0/P1/P2/P3` marker. It now validates the separate high-risk channel as outside P0-P4.
3. The isolated CEO test tree initially lacked unchanged support files. A byte-identical support copy was added to staging; unchanged files are excluded from the change manifest, while any undeclared byte change still fails closed.
4. Skill and Agent evolution contracts still coupled A3 Portable promotion to Live mirroring. A3 is now Portable-only; Live and Current require later exact-target A4 approval plus independent platform permission.
5. The prior authority wording could force ordinary narrow-owner tasks through the CEO and make it a global router. The registry now distinguishes Host narrow-owner routing from CEO-owned cross-layer management, and both paths must pass through a registered Domain Owner before a Skill.
6. Cleaner process ownership was only implicit. The registry now binds `cleanup_governance_owner=paishu-cleaner-agent` while keeping `mutation_authority=false`; P0-P4 never grant write/delete authority to Cleaner, CEO, Domain Owners, or Skills.

## Residual gates

- This file and the candidate are A2 evidence only. No A3 approval or platform permission exists in this transaction.
- `G08-DURABLE-MEMORY-UNION-BLOCKER` remains open and outside this candidate.
- Live parity, fresh-session discovery, memory settlement, Current build, restore, freshness, checksum, and release remain later A4/VERIFY work.

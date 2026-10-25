# Project Control Mode Host-Reachability Post-Apply Hash Receipt — 2026-08-11

## Read When

Reviewing the A1 Host-reachability repair, its exact post-apply target hashes,
or its evidence-index limitation.

## Owner

`paishu-ceo-agent` prepared this A1 receipt; a separate reviewer owns any
independent review or acceptance decision.

## Update Trigger

The successor plan, any listed target, validation evidence, or review finding
changes. A scope expansion needs a new plan and receipt rather than mutation of
this record.

## Validation

Run the commands recorded below and independently calculate the listed target
hashes with `shasum -a 256 <target>`. This receipt is current repair evidence,
not a Live-parity, Current, release, or self-acceptance claim.

## Plan Linkage And Scope

- Current successor plan:
  `FROZEN-PLAN-HOST-REBASE.md`, SHA-256
  `6898e761fcd40916434ece61b5e57d6a5192835be4a7bcb07272422613b2af56`.
- Original preserved historical plan:
  `FROZEN-PLAN.md`, SHA-256
  `0304b4e2beafc707c5fe826dbf4e450cc3f15305b292742026d899d16f3c1bef`.
- Authority remained A1 local/reversible Portable and project-document work.
  No Live sync, Current/package work, Queue mutation, provider action,
  permission action, destructive action, or A2 action occurred.

## Exact Target Hash Receipt

| Target | Fresh pre-hash bound by successor plan | Observed post-hash | Result |
|---|---|---|---|
| `portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md` | `b527f632c5cc11566c6bd0c0999f72966231ee43e74ada2db9505c49374a6b0a` | `dfbc6795887afc043bb45dc34a9097430cf49d6e21054d6b39562df7b29cfb0e` | Host discipline added after control-plane decisions and before new retained Agent/Owner dispatch. |
| `portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-host-style.md` | `1b6073ae802b7cab4e85f0326452393d6f84eec13fe3354a8b7df80e30829f82` | `f7e86e84b6564bf20422662de5d9513ff6b0538fd5ba173e459bbd82dbdb138d` | Host reuse, eligibility, brief/ledger, and honest-review responsibility added. |
| `portable-runtime/.codex/agents/paishu-ceo-agent/AGENT_RUNTIME.md` | `cd776b4a95e39cd125e7f27df0e5d6d3245a8f7c201870cfba3c9ea4392cdcf3` | `b3e4a77dfe76d604ad0e706a59c3d6e874f446413f2702166d864f35c74f0038` | CEO overlay clarified as a matched-task specialization. |
| `docs/governance/paishu-ceo-agent.md` | `095355b0ed3ef0c01be094fc46f51fc8d4fa75b7d65ef076f77924f1e31d2404` | `de69e0977a2ce24859c2541228cdb4eba9e544ba251009624841556f9d806852` | Host-wide discipline and CEO specialization documented. |
| `docs/governance/paishu-system-map.md` | `da755970e20679c9638b426c0b7f3a81a189512c9695c364165b9a3a0236fdfb` | `b53b57a30e8d5a62ef29cb22cceed702fa6e175567c4e3197ad4970418aaed81` | Corrected to prohibit only a new queue type or unrelated/parallel ledger. |
| `docs/governance/runtime-routing-controls.md` | `bcba5bb420f5bf9b3ba936227d5cde3c0f8eb35dce88ffdbc3e19b08d46912af` | `1ec462baeb973a1ecf0f0d253d903fc6652119a761680348ec450bdeded956d8` | Static non-route validation boundary documented. |
| `scripts/validate_runtime_routing_controls.py` | `f483ab0a2c172632eb7d6baa20b55a855602e5645e1154a207249327dc83e2b9` | `2ad3478da0b32829ee41b32ddc47552e966151614e8d755e4828e26c3addc63e` | Added deterministic static Host-discipline cases; no dispatch primitive. |
| `tests/test_validate_runtime_routing_controls.py` | `5ce567564493c77ca74ffcfa1f62914a50a46afba79a40d7a05e2b5cc664a920` | `97fcb234155cd4e2301c1e09ac0a75a13700d8154e0b180304b7c6ac5186faf3` | Added qualifying, reuse, simple negative, and honest-review assertions. |
| `.ai_project.md` | `373bc6f83cae6e3ff5fabf1ee7f73f009ef98a0182267b444eedf8865edd376e` | `f2eab63b24b5724df9cd67160a3644b53fd69bb37ad4fae11e7e0511afce6285` | L3 pointer updated to successor plan and receipt. |
| `portable-runtime/MANIFEST.md` | `478e3ae453a40c1a79d0ecfb062feb6691e8b2d0edbd65aa807e7fed3f1834c4` | `24b14ca83226fbe66a7c8a6f45e5f040c5cd12c2059280169f8e384193d62f5d` | Portable source map updated without an A2 claim. |
| `FROZEN-PLAN-HOST-REBASE.md` | `absent` | `6898e761fcd40916434ece61b5e57d6a5192835be4a7bcb07272422613b2af56` | Created as the active successor plan. |
| `POST-APPLY-HASH-RECEIPT.md` | `absent` | Detached final self-hash is supplied in the implementation handoff to avoid a self-referential checksum. | This receipt is independently hashable after write. |

## Focused Validation Evidence

| Command | Observed result |
|---|---|
| `python3 -B scripts/validate_runtime_routing_controls.py --format json` | PASS: existing five route contracts retain 30 cases; static Host discipline adds 5 cases (3 qualifying, 2 negative), `is_active_route=false`, `new_dispatch_authority=false`, and zero failures. |
| `python3 -B -m unittest tests/test_validate_runtime_routing_controls.py` | PASS: 7 tests, including qualifying eligibility, reuse-before-dispatch, simple-single-owner non-trigger, retained-Agent reuse, and honest `not_performed` state. |
| `python3 -B scripts/audit_runtime_version_contract.py` | PASS: runtime `6.0.3`, compatibility `6.0`, zero errors. |
| `python3 -B scripts/validate_paishu_ceo_agent.py --portable-only` | PASS: 477 unit tests; 35/35 CEO evals; 8/8 Governance Master evals; warnings/errors empty; `live_config=null`, `live_parity=null`. |
| `python3 -B scripts/audit_project_memory_evidence.py` | FAIL as expected residual: 21 source-hash mismatches, 0 warnings. See the bounded distinction below. |

## Evidence-Index Boundary

No historical evidence index was mass-rewritten in this A1 repair.

- Of the prior 18 source-hash mismatches, **0 were remediated in the historical
  index** because that would be a separate evidence-refresh transaction. Six
  prior records are for the original Project Control targets now represented by
  this receipt: CEO runtime, CEO governance doc, system map, Manifest, and two
  `.ai_project.md` records.
- This repair added three newly touched source surfaces with existing stale
  evidence records: `routing-core.md`, `role-host-style.md`, and
  `validate_runtime_routing_controls.py`. Therefore the focused audit now reports
  **21**, not 18, mismatches: **9 current Project Control-related records** and
  **12 unrelated historical records**.
- The receipt supplies current plan-bound pre/post evidence for the 11
  substantive targets above, but it does not claim that `docs/memory/evidence/index.jsonl`
  has been refreshed. A separately authorized, exact-target evidence-index
  update is the next safe remediation if that audit must pass.

## Review And Acceptance State

- Independent review: `not_performed` by this implementation task.
- Final acceptance: `not_performed`; a task result and focused validation are
  stage evidence only.
- Next safe action: separate read-only reviewer compares this receipt, the
  successor plan, and current target hashes before any acceptance decision.

<!-- PAISHU_META updated_at=2026-08-11T23:21+08:00 last_verified_at=2026-08-11T23:21+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=00_RUNTIME_GOVERNANCE/remediation/project-control-mode-20260811/FROZEN-PLAN.md -->

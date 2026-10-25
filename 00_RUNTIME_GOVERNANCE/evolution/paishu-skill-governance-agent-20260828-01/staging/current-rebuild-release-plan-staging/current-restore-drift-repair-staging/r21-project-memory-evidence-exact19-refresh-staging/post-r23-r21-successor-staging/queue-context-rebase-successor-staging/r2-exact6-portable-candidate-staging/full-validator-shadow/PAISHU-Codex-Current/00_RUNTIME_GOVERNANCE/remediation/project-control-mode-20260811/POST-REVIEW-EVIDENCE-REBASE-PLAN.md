# Project Control Mode A1 Post-Review Evidence Rebase Plan — 2026-08-11

## Read When

Reviewing the current hash binding for the complete Project Control target set
after the independent review found receipt drift.

## Owner

`paishu-ceo-agent` prepares this A1 evidence-only rebase. A separate reviewer
owns independent review and any acceptance decision.

## Update Trigger

One of the bound Project Control targets drifts after a receipt, or a reviewer
needs a fresh current-hash binding without changing source logic.

## Validation

Re-hash all 11 substantive targets before this plan, create the plan, then
re-hash and compare all 11 targets before writing the current-hash receipt.
The receipt must bind this plan and record every observed hash exactly. No source
validator is rerun merely because this evidence-only plan is created.

## Scope, Authority, And Drift Limitation

- Authority is A1 local, reversible, evidence-only work inside this remediation
  directory. No source logic, `.ai_project.md`, Live, Current, Queue, provider,
  permission, destructive, or A2 action is allowed.
- Independent review reported that `.ai_project.md` drifted from the prior
  receipt's `f2eab63b24b5724df9cd67160a3644b53fd69bb37ad4fae11e7e0511afce6285`
  to the current
  `a3c210f1e09ec93557afeac84e3738ecf57b63f31659da5783d36a4567c4b905`.
  This rebase does not attribute, inspect for provenance, overwrite, restore,
  or otherwise modify that drift; semantic review separately confirmed the
  Project Control section remains intact and non-conflicting.
- The prior artifacts remain immutable historical evidence:
  - `FROZEN-PLAN.md` SHA-256
    `0304b4e2beafc707c5fe826dbf4e450cc3f15305b292742026d899d16f3c1bef`.
  - `FROZEN-PLAN-HOST-REBASE.md` SHA-256
    `6898e761fcd40916434ece61b5e57d6a5192835be4a7bcb07272422613b2af56`.
  - `POST-APPLY-HASH-RECEIPT.md` SHA-256
    `d52dae2760040e666928efab7a028543b66f56917a08d0994de9e60e2b34d897`.

## Exact Fresh Preconditions

| Current substantive target | SHA-256 before this evidence rebase |
|---|---|
| `portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md` | `dfbc6795887afc043bb45dc34a9097430cf49d6e21054d6b39562df7b29cfb0e` |
| `portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-host-style.md` | `f7e86e84b6564bf20422662de5d9513ff6b0538fd5ba173e459bbd82dbdb138d` |
| `portable-runtime/.codex/agents/paishu-ceo-agent/AGENT_RUNTIME.md` | `b3e4a77dfe76d604ad0e706a59c3d6e874f446413f2702166d864f35c74f0038` |
| `docs/governance/paishu-ceo-agent.md` | `de69e0977a2ce24859c2541228cdb4eba9e544ba251009624841556f9d806852` |
| `docs/governance/paishu-system-map.md` | `b53b57a30e8d5a62ef29cb22cceed702fa6e175567c4e3197ad4970418aaed81` |
| `docs/governance/runtime-routing-controls.md` | `1ec462baeb973a1ecf0f0d253d903fc6652119a761680348ec450bdeded956d8` |
| `scripts/validate_runtime_routing_controls.py` | `2ad3478da0b32829ee41b32ddc47552e966151614e8d755e4828e26c3addc63e` |
| `tests/test_validate_runtime_routing_controls.py` | `97fcb234155cd4e2301c1e09ac0a75a13700d8154e0b180304b7c6ac5186faf3` |
| `.ai_project.md` | `a3c210f1e09ec93557afeac84e3738ecf57b63f31659da5783d36a4567c4b905` |
| `portable-runtime/MANIFEST.md` | `24b14ca83226fbe66a7c8a6f45e5f040c5cd12c2059280169f8e384193d62f5d` |
| `FROZEN-PLAN-HOST-REBASE.md` | `6898e761fcd40916434ece61b5e57d6a5192835be4a7bcb07272422613b2af56` |

New records only:

| Target | Preconditions | Planned purpose |
|---|---|---|
| `POST-REVIEW-EVIDENCE-REBASE-PLAN.md` | absent | Create this frozen evidence-only rebase plan. |
| `POST-REVIEW-CURRENT-HASH-RECEIPT.md` | absent | Create a plan-bound current receipt for the 11 substantive targets. |

## Prior Validation Reference

No source validation is executed by this evidence-only rebase. The following
source-validation evidence was actually run during the preceding implementation,
before `POST-APPLY-HASH-RECEIPT.md` was written, and is cited only as historical
evidence rather than a fresh result:

- `python3 -B scripts/validate_runtime_routing_controls.py --format markdown`:
  PASS; 30 route cases plus 5 static Host-discipline cases.
- `python3 -B -m unittest tests/test_validate_runtime_routing_controls.py`:
  PASS; 7 tests.
- `python3 -B scripts/audit_runtime_version_contract.py`: PASS; 6.0.3 / 6.0.
- `python3 -B scripts/validate_paishu_ceo_agent.py --portable-only`: PASS; 477
  tests, 35/35 CEO evals, 8/8 Governance Master evals, and no warnings/errors.

The existing project-memory evidence audit remains a separate residual and is
not refreshed by this plan.

<!-- PAISHU_META updated_at=2026-08-11T23:35+08:00 last_verified_at=2026-08-11T23:35+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=00_RUNTIME_GOVERNANCE/remediation/project-control-mode-20260811/POST-APPLY-HASH-RECEIPT.md -->

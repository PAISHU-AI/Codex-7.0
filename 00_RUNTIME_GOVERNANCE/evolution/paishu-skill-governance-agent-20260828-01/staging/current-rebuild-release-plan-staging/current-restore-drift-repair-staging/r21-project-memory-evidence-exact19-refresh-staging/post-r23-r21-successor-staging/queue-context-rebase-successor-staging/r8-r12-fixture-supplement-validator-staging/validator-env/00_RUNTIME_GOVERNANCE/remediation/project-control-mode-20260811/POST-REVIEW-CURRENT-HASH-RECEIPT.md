# Project Control Mode Post-Review Current-Hash Receipt — 2026-08-11

## Read When

Independently reviewing the repaired A1 hash binding after the prior receipt's
`.ai_project.md` hash drifted.

## Owner

`paishu-ceo-agent` prepared this evidence-only receipt. It is not an independent
review, an approval, or final acceptance.

## Update Trigger

Any of the 11 substantive targets changes after this receipt. A new drift needs
a new evidence-only rebase rather than an edit to this immutable receipt.

## Validation

`shasum -a 256` was run after the post-review plan was written and before this
receipt was created. All 11 observed hashes matched the plan exactly. Reviewers
can rerun the same command using the table below.

## Plan And Historical Linkage

- Current post-review evidence plan:
  `POST-REVIEW-EVIDENCE-REBASE-PLAN.md`, SHA-256
  `cc75e56b2fb60cd1afffdde9b25120d1cda8d68cc99c16f40f6351c53187cc91`.
- Preserved original frozen plan: `FROZEN-PLAN.md`, SHA-256
  `0304b4e2beafc707c5fe826dbf4e450cc3f15305b292742026d899d16f3c1bef`.
- Preserved source-logic successor plan: `FROZEN-PLAN-HOST-REBASE.md`, SHA-256
  `6898e761fcd40916434ece61b5e57d6a5192835be4a7bcb07272422613b2af56`.
- Preserved prior post-apply receipt: `POST-APPLY-HASH-RECEIPT.md`, SHA-256
  `d52dae2760040e666928efab7a028543b66f56917a08d0994de9e60e2b34d897`.

## Current Hash Binding

| Substantive target | Plan pre-hash | Observed current hash | Match |
|---|---|---|---|
| `portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md` | `dfbc6795887afc043bb45dc34a9097430cf49d6e21054d6b39562df7b29cfb0e` | `dfbc6795887afc043bb45dc34a9097430cf49d6e21054d6b39562df7b29cfb0e` | yes |
| `portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-host-style.md` | `f7e86e84b6564bf20422662de5d9513ff6b0538fd5ba173e459bbd82dbdb138d` | `f7e86e84b6564bf20422662de5d9513ff6b0538fd5ba173e459bbd82dbdb138d` | yes |
| `portable-runtime/.codex/agents/paishu-ceo-agent/AGENT_RUNTIME.md` | `b3e4a77dfe76d604ad0e706a59c3d6e874f446413f2702166d864f35c74f0038` | `b3e4a77dfe76d604ad0e706a59c3d6e874f446413f2702166d864f35c74f0038` | yes |
| `docs/governance/paishu-ceo-agent.md` | `de69e0977a2ce24859c2541228cdb4eba9e544ba251009624841556f9d806852` | `de69e0977a2ce24859c2541228cdb4eba9e544ba251009624841556f9d806852` | yes |
| `docs/governance/paishu-system-map.md` | `b53b57a30e8d5a62ef29cb22cceed702fa6e175567c4e3197ad4970418aaed81` | `b53b57a30e8d5a62ef29cb22cceed702fa6e175567c4e3197ad4970418aaed81` | yes |
| `docs/governance/runtime-routing-controls.md` | `1ec462baeb973a1ecf0f0d253d903fc6652119a761680348ec450bdeded956d8` | `1ec462baeb973a1ecf0f0d253d903fc6652119a761680348ec450bdeded956d8` | yes |
| `scripts/validate_runtime_routing_controls.py` | `2ad3478da0b32829ee41b32ddc47552e966151614e8d755e4828e26c3addc63e` | `2ad3478da0b32829ee41b32ddc47552e966151614e8d755e4828e26c3addc63e` | yes |
| `tests/test_validate_runtime_routing_controls.py` | `97fcb234155cd4e2301c1e09ac0a75a13700d8154e0b180304b7c6ac5186faf3` | `97fcb234155cd4e2301c1e09ac0a75a13700d8154e0b180304b7c6ac5186faf3` | yes |
| `.ai_project.md` | `a3c210f1e09ec93557afeac84e3738ecf57b63f31659da5783d36a4567c4b905` | `a3c210f1e09ec93557afeac84e3738ecf57b63f31659da5783d36a4567c4b905` | yes |
| `portable-runtime/MANIFEST.md` | `24b14ca83226fbe66a7c8a6f45e5f040c5cd12c2059280169f8e384193d62f5d` | `24b14ca83226fbe66a7c8a6f45e5f040c5cd12c2059280169f8e384193d62f5d` | yes |
| `FROZEN-PLAN-HOST-REBASE.md` | `6898e761fcd40916434ece61b5e57d6a5192835be4a7bcb07272422613b2af56` | `6898e761fcd40916434ece61b5e57d6a5192835be4a7bcb07272422613b2af56` | yes |

Result: **11/11 current hashes match.**

## Drift And Execution Boundary

- The only detected reason for this evidence rebase is the current
  `.ai_project.md` hash. Its byte-level provenance is not attributed here; the
  file was not read for provenance, overwritten, restored, or edited.
- No source logic changed during this rebase. No source validation or
  project-memory evidence audit was rerun in this rebase.
- The earlier source-validation results recorded in
  `POST-APPLY-HASH-RECEIPT.md` are historical, not fresh rebase results.
- No Live/Current, Queue, provider, permission, destructive, or A2 action was
  performed. Existing plans and receipts named above remain unmodified.

## Review State

- Independent review: `not_performed` by this evidence-only implementation.
- Final acceptance: `not_performed`.
- Next safe action: a separate independent read-only reviewer checks this plan,
  this receipt, and the current 11 target hashes.

The receipt's own SHA-256 is supplied in the implementation handoff after write
to avoid a self-referential checksum; the receipt is independently hashable.

<!-- PAISHU_META updated_at=2026-08-11T23:35+08:00 last_verified_at=2026-08-11T23:35+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=00_RUNTIME_GOVERNANCE/remediation/project-control-mode-20260811/POST-APPLY-HASH-RECEIPT.md -->

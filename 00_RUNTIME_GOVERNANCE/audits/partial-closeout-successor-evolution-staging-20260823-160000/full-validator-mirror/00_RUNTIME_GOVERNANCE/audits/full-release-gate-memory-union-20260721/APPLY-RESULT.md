# Full Release Gate Memory Union Apply Result - 2026-07-21

Read When: Verifying the approved A4 Durable Memory Union apply result for the full release gate.
Owner: PAISHU CEO Agent governance owner + Project assistant.
Update Trigger: After the exact `memory-union-17fdd30bd2b70a1b` apply or any follow-up full release gate verification.
Validation: `durable_memory_union.py preview`, `scripts/audit_portable_runtime.py`, `scripts/audit_asset_pack_freshness.py --package PAISHU-Codex-Current`, and `scripts/final_release_check.sh --package PAISHU-Codex-Current`.

## Approved Plan

- Plan ID: `memory-union-17fdd30bd2b70a1b`
- Plan SHA-256: `sha256:17fdd30bd2b70a1b47a07848427ae63e2f4eda1dfffb10c0e160f74c57475541`
- Authorization SHA-256: `sha256:df9821e1ed0d5f04a91b844a1a191e820f1147d4480c8b77e57030ea7157f894`
- Strategy: `mirror-portable-to-live`

## Apply Result

- State: `applied`
- Mutation performed: `true`
- Write count: `14`
- Live-only intake noop count: `7`
- Preserved noop count: `0`
- Rollback performed: `false`
- Delete performed: `false`
- Live-to-Portable write performed: `false`

## Post-Apply Inventory

- Portable memory inventory: `sha256:3773b9cd3bd2f782749356a8d788c20aba6d75d888b13ad25c5a32be18602a45`
- Live memory inventory: `sha256:94b349fcaf307ea4e79701f3ab40c2ee2cd4974cf4c38f3fb301057770a5bf17`

## Post-Apply Verification

- `durable_memory_union.py preview`: `already_applied`
- `python3 scripts/audit_asset_pack_freshness.py --package PAISHU-Codex-Current`: pass
- `bash scripts/final_release_check.sh --package PAISHU-Codex-Current`: fail, because `scripts/audit_portable_runtime.py` still reports remaining release blockers.

## Remaining Release Blockers

`scripts/audit_portable_runtime.py` now reports:

- Memory differences: `7`, all Live-only intake-noop observations from the approved plan.
- Sensitive name hits: `14`, unchanged from the prior read-only audit.
- Sensitive content hits: `0`.

## Remaining Live-Only Memory Observations

These were deliberately not promoted to Portable by `durable_memory_union.py`:

- `rollout_summaries/2026-07-20T13-39-45-vnln-content_production_upgrade_and_portable_a3_promotion.md`
- `rollout_summaries/2026-07-20T14-19-30-Y7cN-v6_read_only_ceo_governance_master_routing_verification.md`
- `rollout_summaries/2026-07-20T14-19-31-joU6-v6_cleaner_s1_fast_routing_negative_controls.md`
- `rollout_summaries/2026-07-20T15-08-27-J6RS-fresh_session_runtime_status_routing_probe.md`
- `rollout_summaries/2026-07-20T15-08-27-McRu-v6_successor_cleaner_s1_routing_probe.md`
- `rollout_summaries/2026-07-21T01-00-40-KnH2-daily_ecommerce_wechat_article_automation.md`
- `skills/paishu-readonly-routing-probe/SKILL.md`

## Next Required Decision

The full release gate cannot pass until the remaining Live-only memory observations and sensitive-name hits are resolved through a separate exact plan.

The memory-union executor cannot copy Live-only bytes into Portable. If any Live-only observation must become canonical Portable memory, it requires a separate compiled A3 candidate. If an observation should not remain in Live, that requires a separate Cleaner/high-risk governed-asset plan and approval.

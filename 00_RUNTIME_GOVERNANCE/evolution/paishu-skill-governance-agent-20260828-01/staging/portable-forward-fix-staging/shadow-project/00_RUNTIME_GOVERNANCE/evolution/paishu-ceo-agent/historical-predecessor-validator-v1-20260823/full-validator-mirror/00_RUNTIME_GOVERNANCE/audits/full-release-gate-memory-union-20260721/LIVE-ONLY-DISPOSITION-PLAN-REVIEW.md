# Live-Only Memory Disposition Plan Review - 2026-07-21

Read When: Reviewing the next exact action for the remaining 7 Live-only memory observations after A4 durable memory union.
Owner: PAISHU CEO Agent governance owner + Project assistant.
Update Trigger: Before approving any Live memory disposal for L01-L07.
Validation: `python3 scripts/audit_portable_runtime.py`, `python3 scripts/audit_asset_pack_freshness.py --package PAISHU-Codex-Current`, and `bash scripts/final_release_check.sh --package PAISHU-Codex-Current`.

## Scope

This review is non-mutating. It creates an exact disposition plan only.

No Live memory file was deleted. No Portable memory file was written. No Current package was rebuilt.

## Plan

- Plan file: `00_RUNTIME_GOVERNANCE/audits/full-release-gate-memory-union-20260721/live-only-disposition-plan.json`
- Plan ID: `live-only-disposition-20260721-l01-l07`
- Mutation authority in plan: `false`
- Recommended later operation: remove exactly 7 Live-only files from `/Users/hinchamtsang/.codex/memories`

## Current Bound State

- Portable memory files: `129`
- Live memory files: `136`
- Memory diffs: `7`
- Sensitive-name observations: `14`
- Sensitive-content hits: `0`
- Current `audit_portable_runtime.py`: fail

## Targets

| ID | Live path | SHA-256 |
|---|---|---|
| L01 | `/Users/hinchamtsang/.codex/memories/rollout_summaries/2026-07-20T13-39-45-vnln-content_production_upgrade_and_portable_a3_promotion.md` | `sha256:e18b30988e15ae69c1a0f72da935ede654f16b42e6db85acbcfc64fb072f786e` |
| L02 | `/Users/hinchamtsang/.codex/memories/rollout_summaries/2026-07-20T14-19-30-Y7cN-v6_read_only_ceo_governance_master_routing_verification.md` | `sha256:12350a96919c10ecfecd00ac29df956052e5051bc02abd67bc1bc744fb5ee106` |
| L03 | `/Users/hinchamtsang/.codex/memories/rollout_summaries/2026-07-20T14-19-31-joU6-v6_cleaner_s1_fast_routing_negative_controls.md` | `sha256:a5f7328d9d025e15b7d5c36649e1ed74590cd6db723ae65bd5d44f18a38be5ff` |
| L04 | `/Users/hinchamtsang/.codex/memories/rollout_summaries/2026-07-20T15-08-27-J6RS-fresh_session_runtime_status_routing_probe.md` | `sha256:dfeac2b06d23a3dbeb29968edd13e948e86bab6e1b81c334c27268a3708cb87e` |
| L05 | `/Users/hinchamtsang/.codex/memories/rollout_summaries/2026-07-20T15-08-27-McRu-v6_successor_cleaner_s1_routing_probe.md` | `sha256:843c0af18fff06c7bb3da8febffa4a8b2b5d2928a5783360c28412cd5135a0c6` |
| L06 | `/Users/hinchamtsang/.codex/memories/rollout_summaries/2026-07-21T01-00-40-KnH2-daily_ecommerce_wechat_article_automation.md` | `sha256:32b4d0787bf5766137a6e4086164b4e43959688b3b88314024c09de02dc310bd` |
| L07 | `/Users/hinchamtsang/.codex/memories/skills/paishu-readonly-routing-probe/SKILL.md` | `sha256:59e030217f3ea9b3d58b43faba469c012af2596b5f8a70b16ab58bcf8d7fd945` |

## Expected Result If Later Approved And Applied

- Portable memory files remain `129`.
- Live memory files become `129`.
- `diffs.codex_memories` becomes empty.
- `sensitive_name_hits` may still report `14`, but current `audit_portable_runtime.py` does not block on name observations when `sensitive_content_hits=0`.
- `audit_portable_runtime.py` is expected to pass if no new drift appears.

## Approval Boundary

This plan does not authorize deletion.

To continue, the user must approve `live-only-disposition-20260721-l01-l07`. After approval, the host must request filesystem permission for exactly the 7 Live memory file removals, then immediately re-run the validation commands.

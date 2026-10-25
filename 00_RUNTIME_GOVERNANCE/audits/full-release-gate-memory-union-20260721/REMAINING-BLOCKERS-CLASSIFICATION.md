# Full Release Gate Remaining Blockers Classification - 2026-07-21

Read When: Deciding how to resolve the remaining full release gate findings after `memory-union-17fdd30bd2b70a1b` was applied.
Owner: PAISHU CEO Agent governance owner + Project assistant.
Update Trigger: Before any Live-only memory disposal, Live-only memory promotion, sensitive-name rename, or audit policy exception.
Validation: `python3 scripts/audit_portable_runtime.py`, then `bash scripts/final_release_check.sh --package PAISHU-Codex-Current`.

## Current Gate State

`scripts/audit_portable_runtime.py` currently reports:

- Memory diffs: `7`, all Live-only observations under `/Users/hinchamtsang/.codex/memories`.
- Sensitive name hits: `14`, all under `portable-runtime`.
- Sensitive content hits: `0`.

Important distinction: the current `audit_portable_runtime.py` `ok` expression blocks on memory diffs and `sensitive_content_hits`, but does not currently block on `sensitive_name_hits` alone. Therefore the immediate full release gate blocker is the 7 Live-only memory observations. The 14 sensitive-name hits are governance debt and should be classified, but they are not the current script-level hard failure while `sensitive_content_hits=0`.

## Recommended Sequence

1. Resolve the 7 Live-only memory observations through a separate high-risk governed-asset disposition plan.
2. Re-run `scripts/audit_portable_runtime.py`.
3. If the release gate passes except for reported sensitive-name observations, keep the 14 sensitive-name items as reviewed observations and open a separate audit-policy hardening plan.
4. Avoid broad renames of skill references unless a precise reference migration and test plan is approved.

## 7 Live-Only Memory Observations

Recommended default: remove from Live through a separate exact high-risk governed-asset plan, not by direct shell deletion and not by copying Live into Portable.

Reason: Portable is the canonical memory authority. These items are Live-only and were deliberately left as `live-only-intake-noop` by the durable memory union executor. None is required to make Portable complete for the current PAISHU Content System release.

| ID | Relative path | Content type | Current classification | Recommended disposition | Consequence |
|---|---|---|---|---|---|
| L01 | `rollout_summaries/2026-07-20T13-39-45-vnln-content_production_upgrade_and_portable_a3_promotion.md` | Rollout summary for content-production upgrade and A3 promotion | Useful but partly duplicated by existing Portable governance memory | Remove from Live, do not promote | Release parity improves; this exact Live-only wording is no longer in Live memory. |
| L02 | `rollout_summaries/2026-07-20T14-19-30-Y7cN-v6_read_only_ceo_governance_master_routing_verification.md` | Read-only CEO/Governance Master routing verification summary | Useful but narrow probe artifact | Remove from Live, do not promote | Probe history is not canonicalized; gate diff is reduced. |
| L03 | `rollout_summaries/2026-07-20T14-19-31-joU6-v6_cleaner_s1_fast_routing_negative_controls.md` | Cleaner S1 routing and negative-control verification summary | Useful but narrow probe artifact | Remove from Live, do not promote | Probe history is not canonicalized; gate diff is reduced. |
| L04 | `rollout_summaries/2026-07-20T15-08-27-J6RS-fresh_session_runtime_status_routing_probe.md` | Fresh-session STATUS probe summary | Probe artifact, no durable release action | Remove from Live, do not promote | Probe history is not canonicalized; gate diff is reduced. |
| L05 | `rollout_summaries/2026-07-20T15-08-27-McRu-v6_successor_cleaner_s1_routing_probe.md` | Successor Cleaner S1 routing probe summary | Probe artifact, no durable release action | Remove from Live, do not promote | Probe history is not canonicalized; gate diff is reduced. |
| L06 | `rollout_summaries/2026-07-21T01-00-40-KnH2-daily_ecommerce_wechat_article_automation.md` | Automation task memory with `Outcome: uncertain` | Not safe to canonize without complete delivery evidence | Remove from Live, do not promote | Avoids preserving uncertain output as canonical memory. |
| L07 | `skills/paishu-readonly-routing-probe/SKILL.md` | Live-only memory skill draft for read-only routing probes | Not a formal Portable skill; would need lifecycle review | Remove from Live memory; separately rebuild as Portable skill only if later requested | Prevents an unpromoted memory-local Skill from becoming a second authority. |

### Alternative

If the user wants to preserve any item, create a compiled A3 candidate first. That is slower and increases canonical memory scope. It is appropriate only if the item contains unique durable knowledge not already covered by Portable memory or current governance docs.

## 14 Sensitive-Name Hits

Recommended default: do not delete and do not bulk rename. Treat as reviewed name observations and create an audit-policy exception mechanism or narrower scanner later.

Reason: `sensitive_content_hits=0`; most findings are legitimate technical words in benign contexts such as design tokens, Cloudflare Secrets Store docs, Figma token creation, test session naming, and NewAPI token-handling safety docs. Broad renaming would create higher breakage risk than security value.

| ID | Relative path | Trigger word | Content type | Classification | Recommended disposition | Consequence |
|---|---|---|---|---|---|---|
| S01 | `.codex/agents/paishu-ceo-agent/tests/test_fresh_session_memory_settlement.py` | `session` | Regression test for fresh-session memory settlement ordering | Benign runtime test name | Keep; reviewed observation | Renaming would require test/module reference migration. |
| S02 | `.codex/memories/rollout_summaries/2026-06-25T15-28-06-oFBU-agently_cli_mail_setup_oauth_and_alias_check.md` | `oauth` | Historical Agent Mail OAuth setup memory | Sensitive-adjacent memory summary, no content hit | Keep unless separate memory cleanup approves removal | Removing loses integration setup history; renaming memory filenames breaks rollout lookup conventions. |
| S03 | `.codex/skills/23-ui-polish-pro/assets/dashboard-css-tokens.css` | `tokens` | CSS design tokens | False positive | Keep; scanner should distinguish design token from credential token | Renaming may break asset references. |
| S04-S09 | `.codex/skills/cloudflare-deploy/references/secrets-store/*` | `secret` | Cloudflare Secrets Store reference docs | Security documentation, not secret material | Keep; scanner should support reviewed documentation exception | Renaming would break skill docs and Cloudflare terminology. |
| S10 | `.codex/skills/figma-generate-library/references/token-creation.md` | `token` | Figma design token creation reference | False positive | Keep; scanner should distinguish design tokens | Renaming would break skill reference links. |
| S11 | `.codex/skills/figma-generate-library/scripts/createSemanticTokens.js` | `Tokens` | Figma semantic token helper script | False positive | Keep; scanner should distinguish design tokens | Renaming would break script references. |
| S12 | `.codex/skills/newapi/docs/actions-token.md` | `token` | NewAPI token action documentation with safety rules | Sensitive-adjacent but governed | Keep; reviewed observation | Renaming would require docs and command-reference migration. |
| S13 | `.codex/skills/newapi/scripts/exec-token.js` | `token` | Controlled token-to-env execution helper | Sensitive-adjacent but intentionally guarded | Keep; reviewed observation | Renaming could break NewAPI skill operations and tests. |
| S14 | `.codex/skills/skill-forge/examples/case-04-educational-A2-R4/04-deliverables/SAMPLE-session-output.md` | `session` | Educational sample session output | False positive | Keep; scanner should distinguish learning sessions | Renaming not valuable. |

## Exact Next Remediation Plan

### Phase R1: Live-Only Disposition Plan

Action class: high-risk governed-asset disposition, Live memory only.

Mutation target if approved later: remove exactly the 7 Live-only paths from `/Users/hinchamtsang/.codex/memories`.

Constraints:

- No Portable writes.
- No Current rebuild during disposal.
- No deletion without exact pre-hash, plan ID, user approval, and host/platform permission.
- Re-run `scripts/audit_portable_runtime.py` immediately after disposal.

Expected result after successful R1:

- `diffs.codex_memories=[]`.
- `audit_portable_runtime.py` should pass if no new drift appears and `sensitive_content_hits` remains empty.
- `sensitive_name_hits` may still be reported but should not block the current script-level `ok` result.

### Phase R2: Sensitive-Name Audit Policy Hardening

Action class: Portable script/policy change, not needed for immediate release if R1 passes.

Recommended design:

- Keep `scan_for_sensitive_content` strict and blocking.
- Convert `sensitive_name_hits` into reviewed observations with a small allowlisted classification table.
- Preserve visibility in audit JSON, but do not treat reviewed benign names as unresolved risk.
- Add tests proving real credential-like names still report.

Avoid as default:

- Bulk renaming `secrets-store`, `token-creation`, `createSemanticTokens`, or `exec-token`.
- Deleting Cloudflare/NewAPI/Figma security or token docs.
- Treating a path-name hit as evidence of a secret when content scan is empty.

## Decision Needed

Recommended approval target for the next executable step:

Approve creating a separate exact high-risk Live-only disposition plan for L01-L07. That next plan should still be non-mutating until it shows pre-hashes, target realpaths, and expected post-audit result.

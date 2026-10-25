# Full Release Gate Read-Only Audit — 2026-07-21

Read When: Before remediating the current `final_release_check.sh --package PAISHU-Codex-Current` blocker.
Owner: Rule Governor + Project assistant.
Update Trigger: `scripts/audit_portable_runtime.py` memory drift, sensitive-name hits, or release gate blockers change.
Validation: Re-run `python3 scripts/audit_portable_runtime.py`; no runtime asset is changed by this report.

## Scope

This is a read-only audit report for the current full release gate blocker. It does not authorize deletion, rename, memory union, Portable mutation, Live sync, Current rebuild, or cleanup.

Evidence command:

```bash
python3 scripts/audit_portable_runtime.py > /private/tmp/paishu-audit-portable-runtime-current.json
```

The command exits `1` because the audited blockers are still present.

## Executive Result

`audit_portable_runtime.py` reports `ok=false`, but the blocker is not the PAISHU Content System or Current package rebuild.

Confirmed non-blockers:

- Codex Skill parity: `291` Portable / `291` Live, no skill diffs.
- Custom Agents: `2` Portable / `2` Live, no diffs.
- Agent Skills: `11` Portable / `11` Live, no diffs.
- Routing: no missing routed skills, no unassigned skills, compatibility index complete.
- Sensitive content hits: `0`.

Active blockers:

- Memory drift: `21` diff lines.
- Sensitive name hits: `14` path-name hits.

## Memory Drift

Counts:

- Portable memory files: `129`
- Live memory files: `127`
- Different files: `5`
- Portable-only entries: `9`
- Live-only entries: `7`

### M1 — Core Memory Index Drift

Risk: High. These are core memory projection files and must not be overwritten one-way without a union/reconciliation plan.

| File | Live SHA-256 | Portable SHA-256 | Live bytes | Portable bytes |
|---|---|---|---:|---:|
| `MEMORY.md` | `e3518af544ccb19a62d02745b06bdea633735343d1b79391508ce0f1cad89e0d` | `a06b56de5a39a634519fe95a95f0c3acd5c9e00bdbcf22cd19890eebcc760bb0` | 207477 | 203177 |
| `memory_summary.md` | `6d837cbbf97ad4745a75cf8e08f0e17654d8c98c610b559fa9a7ca5f06991e54` | `7b0b4dbff98ab88281c693f009e13cab707b1dc8749a4f7ea4adb49d74dd062b` | 48796 | 46915 |
| `raw_memories.md` | `c7d9d6870f16274a28703406f3e86ed1685264b50075bddfd288c16d24c80159` | `564da1eda98a270bea3661ed5157fe32a8e5e2e80ea7002cd76a3c0f6cb70389` | 233470 | 229219 |

Recommended next action: build a no-delete memory union plan that preserves unique Live and Portable knowledge, then regenerates or synchronizes derived summaries only after review.

### M2 — Rollout Summaries With Different Content

Risk: Medium. Same relative path exists on both sides but content differs; compare as durable summaries, not by overwrite.

| File | Live SHA-256 | Portable SHA-256 |
|---|---|---|
| `rollout_summaries/2026-07-17T04-03-34-DxWT-multimodal_prompt_to_skill_primary_support_routing.md` | `74c43c81bc599f6be0be67c9d7c003c97df5bc4fd8738a59d28ef1e6771d3b2e` | `89e1827ee3afc3fc5163f0ee6eac1b9031ea8ae13593f9916c3d1239404a3a33` |
| `rollout_summaries/2026-07-17T06-31-48-tIxx-paishu_global_runtime_audit_remediation_package_closure.md` | `6fb5129b3fa99417593a283471dc2fab198ef7fcbe232f9a554e6b354aee1326` | `5e2e33cbc24565b0c0d3ea981532e107807eab68445622ba5e80c8f95b46e327` |

Recommended next action: diff these two pairs and decide whether the divergence is expected metadata drift, a better Portable revision, or unique Live memory that must be preserved.

### M3 — Portable-Only Rollout Summaries

Risk: Medium. Portable contains durable history absent from Live. Do not delete by default.

- `rollout_summaries/2026-07-02T16-41-00-mo5O-human_ai_semantic_translator_skill_create_install_release.md`
- `rollout_summaries/2026-07-02T16-41-00-mo5O-install_gpt_image_2_ppt_expert_skill_and_sync_portable_route.md`
- `rollout_summaries/2026-07-02T16-41-00-mo5O-mvp_slice_builder_installation_and_portable_source_memory.md`
- `rollout_summaries/2026-07-07T13-44-29-d8Dh-output_folder_long_memory_and_global_install_verification.md`
- `rollout_summaries/2026-07-17T04-03-34-DxWT-multimodal_prompt_skill_primary_support_contract.md`
- `rollout_summaries/2026-07-17T06-31-48-tIxx-paishu_global_runtime_audit_remediation_package_closure_2026.md`
- `rollout_summaries/2026-07-18T09-12-13-Jrip-build_and_release_paishu_ceo_agent_single_entry_governance.md`
- `rollout_summaries/2026-07-18T15-25-21-0FRv-pai_zong_nb_selective_skill_intake_release.md`
- `rollout_summaries/2026-07-20T13-39-45-vnln-content_production_upgrade_and_portable_a3_agent_promotion.md`

Recommended next action: keep as candidates for Live addition only after checking they are durable, non-secret, and not superseded by better Live summaries.

### M4 — Live-Only Memory Entries

Risk: Medium to High. Live contains runtime-observed records absent from Portable. These must not be dropped if they are unique durable memory.

- `rollout_summaries/2026-07-20T13-39-45-vnln-content_production_upgrade_and_portable_a3_promotion.md`
- `rollout_summaries/2026-07-20T14-19-30-Y7cN-v6_read_only_ceo_governance_master_routing_verification.md`
- `rollout_summaries/2026-07-20T14-19-31-joU6-v6_cleaner_s1_fast_routing_negative_controls.md`
- `rollout_summaries/2026-07-20T15-08-27-J6RS-fresh_session_runtime_status_routing_probe.md`
- `rollout_summaries/2026-07-20T15-08-27-McRu-v6_successor_cleaner_s1_routing_probe.md`
- `rollout_summaries/2026-07-21T01-00-40-KnH2-daily_ecommerce_wechat_article_automation.md`
- `skills/paishu-readonly-routing-probe/SKILL.md`

Recommended next action: treat as durable Live-only candidates. The `skills/paishu-readonly-routing-probe/SKILL.md` path needs extra owner review because it is a memory skill entry, not a rollout summary.

## Sensitive Name Hits

The sensitive scanner has two independent outputs:

- `sensitive_name_hits`: `14`
- `sensitive_content_hits`: `0`

This means the gate is currently blocked by path names matching sensitive-word patterns, not by detected secret content.

Scanner patterns include: `token`, `secret`, `oauth`, `session`, `credential`, `cookie`, `private_key`, `id_rsa`, `.pem`, `.p12`, `.pfx`.

### S1 — Likely False Positives / Domain Terms

Risk: Low to Medium. These paths are expected technical terms but still block the strict release gate by name.

| Match | Path | Type | SHA-256 |
|---|---|---|---|
| `session` | `.codex/agents/paishu-ceo-agent/tests/test_fresh_session_memory_settlement.py` | file | `9f70e04cadca79faca2c1348cc5853be8e0849b5388873210b647ae1607c01f7` |
| `token` | `.codex/skills/23-ui-polish-pro/assets/dashboard-css-tokens.css` | file | `d22d3417d5ac4c69e59161f5d9a37ca3df73d8973e51d1cca64112fbffd475ae` |
| `token` | `.codex/skills/figma-generate-library/references/token-creation.md` | file | `ccfe860f37e76fcdc87b36731e47c4bfd58d1b9ddf7fdae24058f21dfb4b4dd0` |
| `token` | `.codex/skills/figma-generate-library/scripts/createSemanticTokens.js` | file | `15682762708cbfcca1b2734c72fce8b981528c4b1131c8f1645b411edbc94b46` |
| `session` | `.codex/skills/skill-forge/examples/case-04-educational-A2-R4/04-deliverables/SAMPLE-session-output.md` | file | `57d132074b13e5e5c713c772b7b05e91d81af8573afb67493312f733a9156eab` |

Recommended next action: either create a strict allowlist for semantic terms that have zero content hits, or rename only after confirming no downstream references depend on these paths.

### S2 — Security-Topic Documentation Paths

Risk: Medium. These are probably documentation about secret management, but the directory name is release-blocking.

| Match | Path | Type | SHA-256 |
|---|---|---|---|
| `secret` | `.codex/skills/cloudflare-deploy/references/secrets-store` | dir | n/a |
| `secret` | `.codex/skills/cloudflare-deploy/references/secrets-store/README.md` | file | `82c078e9d71d9bd28b2f23535f086e74bec7adad08e3cb6c289326a4a6e14550` |
| `secret` | `.codex/skills/cloudflare-deploy/references/secrets-store/api.md` | file | `d6453c2646c9b2a7fa74b9a63a7a6aa0707ceb499a06705bdda367cfe3e8a1fd` |
| `secret` | `.codex/skills/cloudflare-deploy/references/secrets-store/configuration.md` | file | `a7cb7ba5afedecbd005217d6155d85e2800b9f5029bc49f16f15498fc99f17ba` |
| `secret` | `.codex/skills/cloudflare-deploy/references/secrets-store/gotchas.md` | file | `a8e41a019bf5edda9fe9d13c1390cf674b21ce443dd9bcbf1c9be81a3891e945` |
| `secret` | `.codex/skills/cloudflare-deploy/references/secrets-store/patterns.md` | file | `e27860d6a752b5f56b5552b6117c4cf767c41b53061b1333fb681462e28a26e1` |

Recommended next action: prefer a documented allowlist or path rename to a non-triggering term such as `secure-store-docs`, but only after reference checking.

### S3 — Auth / Token Execution Names

Risk: Medium to High. No secret content was detected, but these paths are close to credential workflows and need manual review before allowlisting.

| Match | Path | Type | SHA-256 |
|---|---|---|---|
| `oauth` | `.codex/memories/rollout_summaries/2026-06-25T15-28-06-oFBU-agently_cli_mail_setup_oauth_and_alias_check.md` | file | `f4c3f6f3a30af44d9ee323134db79d65c9b61527e5c657f4a87c8c79bfd41023` |
| `token` | `.codex/skills/newapi/docs/actions-token.md` | file | `dee1d14c204b1d0e528cf53f5b736a87a5465838da60033264f92ac6e38550b3` |
| `token` | `.codex/skills/newapi/scripts/exec-token.js` | file | `0ce25e30457149de8da9fe9783dffb692b84199c0155e2c5e5b0d822613402c5` |

Recommended next action: inspect these three contents in a separate review before any allowlist. If they describe placeholders or safe execution contracts only, allowlist or rename with reference updates. If they contain credential handling that should not ship, exclude or refactor.

## Recommended Remediation Plan

No changes are authorized by this report. If remediation is approved later, use this sequence:

1. Memory drift union plan:
   - Preserve unique Live and Portable entries.
   - Diff the five different files.
   - Resolve `skills/paishu-readonly-routing-probe/SKILL.md` separately.
   - Re-run `audit_portable_runtime.py`.

2. Sensitive-name review:
   - Confirm `sensitive_content_hits` stays `0`.
   - Manually inspect S3 first.
   - Choose allowlist vs rename for S1/S2.
   - If renaming, run reference checks before and after.

3. Rebuild and verify:
   - Run `python3 scripts/audit_portable_runtime.py`.
   - Run `bash scripts/final_release_check.sh --package PAISHU-Codex-Current`.
   - Rebuild Current only after source records change and freshness requires it.

## Fail-Closed Conditions

- Do not delete any memory file as a shortcut to parity.
- Do not overwrite Live memories with Portable or Portable with Live one-way.
- Do not allowlist S3 paths without content review.
- Do not rename sensitive-name paths without reference checks.
- Do not claim full release acceptance until `final_release_check.sh --package PAISHU-Codex-Current` exits `0`.


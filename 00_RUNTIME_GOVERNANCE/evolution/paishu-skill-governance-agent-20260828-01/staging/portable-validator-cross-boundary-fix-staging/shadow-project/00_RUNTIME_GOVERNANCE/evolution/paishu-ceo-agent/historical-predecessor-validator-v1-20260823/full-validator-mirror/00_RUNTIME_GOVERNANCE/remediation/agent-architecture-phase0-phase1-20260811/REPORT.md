# PAISHU Agent Architecture Phase 0 + Phase 1 Remediation

Read When: Reviewing the 2026-08-11 CEO_SCOPE_V1 REMEDIATE run for PAISHU Agent architecture findings.
Owner: paishu-ceo-agent + Runtime Agent Expert + Rule Governor.
Update Trigger: Live shadow queue handling, Executive Owner routing coverage, shared-core handoff schema, A1/A2 terminology, or Current release status changes.
Validation: Use the commands recorded below; A2 Live sync, residue deletion, restore preflight repair, and Current rebuild are recorded as completed closure actions.

## Scope

Handoff object:

```json
{"route_contract":"CEO_SCOPE_V1","mode":"REMEDIATE","match_reason":"cross_layer_runtime_governance_requires_ceo","scope":"GLOBAL_CONTROL_PLANE"}
```

The run started with workspace-safe A1 remediation, then completed the exact-target A2 closure after explicit user authorization. It did not access secrets, providers, background daemons, movement, archive, quarantine, or backup creation.

## A1 Remediation Completed

- Added semantic owner decision coverage to `scripts/validate_runtime_routing_controls.py`. `EXECUTIVE_OWNER_DISPATCH_V1` now covers all 12 owner semantic positives, final-artifact-domain precedence, upstream precedence, single-primary failure, semantic ambiguity failure, no-coordination negative routing, and undiscovered-Agent failure.
- Strengthened Executive Owner shared-core governance in `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-skill-capability-map.json` with `shared_core_resolution_rules`.
- Refreshed and hash-linked `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-owner-collaboration-rules.json` to the current capability map and handoff schema.
- Strengthened `portable-runtime/.codex/agents/paishu-ceo-agent/contracts/schemas/executive-owner-handoff-v1.schema.json` with handoff id, decision basis, support scope, authority/data boundaries, A1/A2 action class, `mutation_authority=false`, `direct_dispatch=false`, drift expiration, and return-contract boundary fields.
- Updated `scripts/validate_paishu_executive_agents.py` and tests so stale linked hashes, stale shared-core declarations, and inline/schema handoff drift fail closed.
- Updated `tests/test_runtime_version_contract.py` for current `runtime_version=6.0.3` while preserving `compatibility_version=6.0`.
- Updated `portable-runtime/.codex/skills/yonghu-preferences/user-skills/global-memory-capture-style.md` from stale current-use A3/A4 memory labels to the active A1/A2 user-facing model.
- Updated governance docs for routing controls and Executive Owner handoff/shared-core behavior.

## Key Hashes

- Capability map: `f1e9b76679e2d36a1b13a7416bd29d5f6d433573d323d37b96a3c59f6a2abf73`
- Collaboration rules: `f41a93f3e233489cc969f87225dbd4a92580996d99c430b248b87539d9eae403`
- Handoff schema: `bf29e617106ce18fef02a82218ca2e84d85c5b032f84cb08aef7d209610d15cf`
- Global memory capture user-skill: `01f471fbf768f115fe07bac0f47abcdb88a9a9f8293f35e28c98981e6662af1d`
- Runtime routing validator: `f483ab0a2c172632eb7d6baa20b55a855602e5645e1154a207249327dc83e2b9`
- Executive Agents validator: `7b005f1fdcb45be94f079d8d54d5ea9cf232e0a55af690db039693fa8eb01476`

## Validation Results

- `python3 -B scripts/validate_runtime_routing_controls.py --format json`: PASS. `EXECUTIVE_OWNER_DISPATCH_V1` has 17 cases, 12 positives, 5 negatives, `failures=[]`.
- `python3 -B -m unittest tests/test_runtime_version_contract.py tests/test_validate_runtime_routing_controls.py tests/test_paishu_executive_agents.py tests/test_validate_paishu_ceo_agent_preservation.py`: PASS, 27 tests.
- `python3 -B scripts/audit_runtime_version_contract.py`: PASS, `runtime_version=6.0.3`, `compatibility_version=6.0`.
- `python3 -B scripts/validate_paishu_executive_agents.py --portable-only`: PASS, `warnings=[]`.
- `python3 -B scripts/validate_paishu_executive_agents.py`: PASS, `live_status=present`.
- `python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_internal_capabilities.py`: PASS, registry hash `sha256:73fd39009a4cd0ed556d4ddfaf375c225549f85b92c9905a7134e51f0608fe71`.
- `python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py validate-catalog --catalog portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executable-task-catalog.json`: PASS, 104 tasks, 15 domain owners, catalog hash `8fe9a402be56eb229143df789612a794b925d797217092971f1c4b661ea232fe`.
- `python3 -B scripts/validate_paishu_ceo_agent.py --portable-only`: PASS, 477 unit tests, 35/35 CEO evals, 8/8 Governance Master evals.
- `python3 -B scripts/paishu_runtime_health.py --format json`: PASS, `overall_status=PASS`; package freshness and release gates are `NOT_RUN_BY_HEALTH`.
- `python3 -B scripts/audit_portable_runtime.py`: PASS after authorized A2 Live repair.
- `python3 -B scripts/validate_paishu_ceo_agent.py`: PASS after authorized A2 Live repair.
- `python3 -B -m unittest tests.test_restore_readiness tests.test_validate_paishu_ceo_agent_preservation`: PASS, 8 tests.
- `bash scripts/restore_on_new_mac.sh --dry-run`: PASS with `restore_dry_run_ready=1` and `union_preflight_accepted_target_only=portable-runtime/.codex/agents count=2`.
- `python3 -B scripts/audit_asset_pack_freshness.py --package "Asset package ZIP/Current"`: PASS after Current rebuild.
- `python3 -B scripts/validate_asset_package_delivery_surfaces.py`: PASS after Current rebuild.

## Authorized A2 Closure

User authorization:

```text
批准本轮 A2 精确闭环：按 scripts/apply_agent_architecture_a2_closure.py 内固定 pre-hash，同步 7 个 Live 目标，删除 2 个 Cleaner 固定 .DS_Store，刷新治理 manifests，并重建 Asset package ZIP/Current/PAISHU-Codex-Current.*。我确认这会持久覆盖 Live runtime 文件、删除两个指定 residue 文件，并替换 Current 交付包。
```

- Mirrored `portable-runtime/.codex/skills/yonghu-preferences/user-skills/global-memory-capture-style.md` into Live.
- Mirrored `portable-runtime/.codex/agents/paishu-ceo-agent.toml` and the Executive Owner capability, collaboration, and handoff schema contracts into Live.
- Replaced the two Live root-level queue shadows with bounded compatibility wrappers:
  - `/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/task_queue.py`: SHA-256 `c403b267d324caad37954709cad95af25d84221bceac27597a793fe1491e8f22`
  - `/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/test_queue_e2e.py`: SHA-256 `656662bd9bfad6598c1dcae8c225ab376951f0e98d4583d5f6f97a7ad46f3eb5`
- Removed the two Cleaner-fixed `.DS_Store` residue files:
  - `/Users/hinchamtsang/GPT Codex PAISHU HONE /.DS_Store`
  - `/Users/hinchamtsang/GPT Codex PAISHU HONE /Asset package ZIP/.DS_Store`
- Updated `scripts/restore_on_new_mac.sh` so v2 preserved Live-only wrappers are accepted only when the contract source hash, target hash, regular-file status, and size bound match.
- Rebuilt `Asset package ZIP/Current/PAISHU-Codex-Current.*`.

Closure receipt:

```text
00_RUNTIME_GOVERNANCE/audits/agent-architecture-a2-closure-result-20260811.json
```

No residual A2 action remains for this Agent architecture remediation scope.

## Closeout State

Post-delivery closeout ran:

```bash
scripts/post_delivery_closeout.sh --title "Agent architecture Phase 0 + Phase 1 remediation" --summary "A1 workspace remediation completed for Executive Owner semantic routing, shared-core handoff schema/hash validation, A1/A2 terminology drift, and evidence reporting; A2 closure subsequently synchronized Live, removed fixed residue, repaired restore preflight, and rebuilt Current." --deliverable "00_RUNTIME_GOVERNANCE/remediation/agent-architecture-phase0-phase1-20260811/REPORT.md" --validation "Focused unit tests PASS; routing controls PASS; executive validators PASS; CEO default PASS; full audit PASS; restore dry-run PASS; Current freshness PASS." --memory "Read the remediation report before continuing CEO Agent architecture, Live shadow queue, Executive Owner handoff, restore preservation, or A1/A2 terminology work."
```

- Memory proposal: `memory_staging/post-delivery/20260811-013737-980421-Agent-architecture-Phase-0-Phase-1-remediation.md`
- Closeout mutation authority: `false`
- Cleanup candidates reported only: `Asset package ZIP/.DS_Store`, `.DS_Store`
- Cleanup owner for any continuation: `paishu-cleaner-agent`

This Phase 0 + Phase 1 remediation is complete for the bounded Agent architecture scope. Live parity, restore preflight readiness, and Current rebuild have been completed under explicit A2 authorization; final release acceptance depends on the latest full release gate result after this report update.

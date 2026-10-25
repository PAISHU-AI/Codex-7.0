# Skill Domain System Matrix - 2026-07-21

Read When: Before reviewing Phase 1 classification for PAISHU domain-system integration.
Owner: Rule Governor + Project assistant.
Update Trigger: Any manual reclassification, candidate-system boundary change, or skill inventory change.
Validation: This is read-only. Re-run `python3 scripts/audit_portable_runtime.py` after any later runtime-affecting change.

## Status

This matrix is a planning artifact only. It has `mutation_authority=false` and does not authorize Skill creation, deletion, merge, Portable promotion, Live sync, Current rebuild, provider action, queue creation, or permission changes.

## Baseline

- Records: `291`
- Source manifest: `00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json`
- Override file: `00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/classification-overrides.json`
- Active route: `PAISHU Source Route`
- Portable/Live skill baseline: `291/291`

## Domain System Counts

| Domain system candidate | Count |
|---|---:|
| `paishu-commerce-growth-system` | 31 |
| `paishu-content-system-engine` | 54 |
| `paishu-engineering-delivery-system` | 137 |
| `paishu-governance-control-map` | 31 |
| `paishu-knowledge-research-system` | 22 |
| `paishu-risk-compliance-system` | 16 |

## Confidence Counts

| Confidence | Count |
|---|---:|
| `high` | 122 |
| `manual` | 122 |
| `medium` | 47 |

## Candidate Order

1. `paishu-engineering-delivery-system`
2. `paishu-knowledge-research-system`
3. `paishu-commerce-growth-system`
4. `paishu-risk-compliance-system`
5. `paishu-governance-control-map`

`paishu-content-system-engine` already exists and should be extended only through registry or handoff changes after a concrete gap is proven.

## Review Queue

- Low-confidence rows: `0`
- Medium-confidence rows: `47`
- Manual override rows: `122`
- Low-confidence queue is closed for Phase 1; review medium rows when preparing each candidate-specific frozen eval.

## Matrix File

Full row-level data: `00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/skill-domain-system-matrix.json`.

## Required Negative Controls

- `ceo_scope_v1_positive_case`
- `cleaner_scope_v1_positive_case`
- `governance_master_scope_v1_positive_case`
- `gpt_image_2_visual_engine_direct_action`
- `provider_adapter_auth_or_setup`
- `deletion_or_cleanup_apply`
- `deployment_or_remote_publish`
- `permission_or_secret_mutation`
- `single_narrow_owner_task`

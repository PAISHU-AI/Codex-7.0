# Deployment And Distribution Entry

## Read When

Before applying the vector-service installer, restoring a runtime, or changing Current, personal, colleague, or daily package dependency scope.

## Owner

Automation Expert + Rule Governor + Project assistant.

## Update Trigger

Installer authority, ingestion behavior, governed package roots, profile exclusions, restore behavior, or validation commands change.

## Validation

Run only focused dry-runs and source-contract checks during planning. Package builds, restore apply, deployment apply, and ingestion require their own explicit authorization.

## Vector Service

- Direct macOS installer: `services/paishu-vector-knowledge-service/scripts/install_local_service.sh`.
- Default: dry-run with `writes_performed=false`.
- Deployment: explicit `--apply` after plan review.
- Initial ingestion: separate command, or the additional `--bootstrap-ingest` flag together with approved `--apply`.
- Cross-platform kit: macOS `--apply --download-model` and Windows `-Apply -DownloadModel` are the mutating forms; default invocation is dry-run.

## Package Dependency Matrix

| Profile | Includes project `services` | Vector Skill behavior |
|---|---:|---|
| Owner Current | Yes | May carry the source-bound Skill because its service source is governed by the package contract. |
| Personal | Yes | Carries `services/paishu-vector-knowledge-service/` with the owner runtime. |
| Daily | Yes | `services` participates in the governed project delta. |
| Colleague | No root-level `services` | Carries the white-label vector Skill plus `tools/vector-knowledge-service-kit/`; target deployment is dry-run first, then explicit apply with the colleague's own credentials and knowledge root. Also carries `tools/colleague-full-framework/` and a personalizer script that generates target-owned Agent/Skill/empty-knowledge/governance/design-rule scaffolding at install time without shipping source-owner memories, raw long memory, knowledge, project evidence, databases, credentials, or private Custom Agent originals. |

This matrix records source behavior only. Package rebuild acceptance is recorded
in the package delivery validation output and current operating state.

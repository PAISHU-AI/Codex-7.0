# Runtime Governance Architecture

## Read When

Before changing authority boundaries, package dependency roots, the knowledge projection, or relationships across Portable, Live, service, and distribution layers.

## Owner

Project assistant + Rule Governor + Runtime Agent Expert.

## Update Trigger

An authority layer, governed source root, derived projection, service boundary, or distribution profile changes.

## Validation

Check `.ai_project.md`, `docs/CURRENT_OPERATING_STATE.md`, `scripts/current_package_contract.py`, `scripts/build_asset_pack.py`, and `scripts/build_daily_asset_pack.py` agree.

## Layer Map

| Layer | Current authority or role | Boundary |
|---|---|---|
| Canonical Portable | `portable-runtime/` plus its governed prompt/version companions | Highest and only runtime source authority; identity and precedence are invariant, contents evolve only through exact A3. |
| Project governance | `.ai_project.md`, `docs/`, `00_RUNTIME_GOVERNANCE/` | Durable rules, audit and evidence; not Live execution state and not a rival source. |
| CEO management | `paishu-ceo-agent` | Highest bounded execution integrator; dispatches Owners, never becomes source/approval/platform authority. |
| Domain Owners | Registered vertical directors | Own bounded departments and may coordinate subordinate Skills only inside their contracts. |
| Skills | Canonical Portable Skill assets | Subordinate capabilities; no upward, cross-owner or direct source authority. |
| Knowledge source | `knowledge-retrieval/` | Reviewed, human-auditable source authority for local knowledge. |
| Vector service source | `services/paishu-vector-knowledge-service/` | Deployable source; database, secrets, model cache and corpus are not packaged runtime state. |
| Vector projection | PostgreSQL/pgvector plus `knowledge-retrieval/10_GOVERNANCE/vector-publish/` | Rebuildable derivative; never replaces canonical source files. |
| Live runtime | `$HOME/.codex` and `$HOME/.agents` | A4 execution mirror; never writes backward into Canonical Portable. |
| Distribution | Current, personal, colleague, daily profiles | A4/profile-specific derivatives with dependency and privacy contracts. |

## Safety Boundaries

- Direct and migration-kit vector installers expose a zero-write dry-run by default. `--apply`/`-Apply` is a separate deployment authority, and knowledge ingestion is another explicit opt-in.
- Database passwords and fetched New API token values are not passed in process arguments.
- Owner Current, personal, and daily governed roots include `services`. The colleague profile intentionally omits project service source and therefore removes the source-bound `paishu-vector-knowledge-service` Skill.
- Live-only memory or runtime drift is read-only intake evidence. Same-path conflicts fail closed; only Portable-owned compiled candidates may receive A3, followed by Portable-to-Live A4.
- P0-P4 are Cleaner cleanup priorities only. They never manufacture A3/A4, platform permission or engine capability.
- The normalized relationship view is `docs/knowledge/project-graph.json`; source docs remain authoritative.

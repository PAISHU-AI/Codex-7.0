# Project Knowledge Graph Index

## Read When

Before cross-layer impact analysis involving Skill authority, personal custom-Agent authority, the PAISHU CEO Agent, vector knowledge, installer safety, secret transport, or distribution profiles.

## Owner

Project assistant + Rule Governor.

## Update Trigger

`project-graph.json` changes, a graph evidence source changes, or a current relationship is invalidated.

## Validation

Parse `project-graph.json`, check all node/edge IDs and evidence paths, and recompute every SHA-256 declared by the graph.

## Activation

- Level: `KG2 Initialize`
- Initialized: `2026-07-17`
- Scope: high-value current relationships only; not a file-by-file repository mirror.
- Machine-readable source: `docs/knowledge/project-graph.json`
- Schema: `docs/knowledge/graph-schema.md`

## Relationship Summary

- `module.paishu-knowledge-os-2` depends on the governed knowledge source and is
  implemented by the derived vector/retrieval service. It records A1 source
  readiness separately from A2 runtime activation and never makes a context
  pack or vector index authoritative.
- Canonical knowledge sources produce a hash-pinned vector-publish projection; the projection never becomes source authority.
- The vector service is configured by a dry-run/apply/ingest safety boundary and documented by the current service contract.
- PostgreSQL password and New API token execution avoid secret-bearing process arguments.
- Owner Current, personal, and daily profiles depend on project `services`; colleague intentionally excludes service source and removes its source-bound vector Skill.
- Project evidence and invalidation files validate this graph and future project-memory reads.
- `portable-runtime/.codex/agents` is the canonical personal custom-Agent authority and `$HOME/.codex/agents` is its Live execution mirror; this asset class is separate from both Codex Skills and Agent-Skill adapters.
- The standalone `paishu-ceo-agent` TOML and its custom-Agent validator supersede the retired same-named Skill module and Skill-era test relation. `module.paishu-ceo-internal-capabilities` binds five Agent-owned capability families, including post-gate Governance Master coordination, and forbids overlapping Skill dispatch, making the Agent the sole same-class entry while preserving narrow non-CEO Skill scopes.
- `module.paishu-cleaner-custom-agent` is a separate canonical Portable personal Agent with a byte-identical Live execution mirror. Its route depends on a conclusive CEO miss and its validator proves the bounded P0-P4 priority-only scan plus high-risk review-only safety contracts. Fresh-session discovery and formal Current V6 acceptance remain separate verification gates rather than being inferred from the graph.
- `module.cleaner-high-risk-review` is a disjoint metadata-only review surface for seven governed asset classes. It mitigates `risk.cleaner-high-risk-false-deletion-authority` by keeping Chinese copyback plan-bound, preserving exact identifiers, remaining outside ordinary P0-P4 modes, and returning `mutation_authority=false` review intake only.
- `module.governance-master-route` depends on completed CEO and Cleaner narrow-owner misses, then reuses `module.paishu-ceo-custom-agent` for one read-only multi-owner route plan. Portable/Live carrier presence does not imply fresh-session discovery or formal Current V6 acceptance.
- Current, personal, and daily package contracts carry or track the personal custom Agent under explicit profile boundaries; colleague packaging excludes owner-specific custom Agents and leaves the target machine's existing personal Agents untouched.

## Update Procedure

1. Read the current evidence file and verify the relationship still holds.
2. Recompute its SHA-256 and update `last_verified`.
3. If the relationship ended, close it temporally and add a canonical invalidation; do not silently delete it.
4. Update this summary and `docs/INDEX.md` when node/edge scope changes.

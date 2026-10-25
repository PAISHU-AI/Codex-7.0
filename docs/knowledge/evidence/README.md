# Knowledge Governance Evidence

## Read When

When reviewing deterministic knowledge inventories, migration ledgers, hash
snapshots, or other read-only evidence generated for a bounded governance run.

## Boundary

This directory stores governance evidence only. Its files are not formal
knowledge documents, source evidence, current retrieval inputs, vector publish
inputs, or migration authority. The active-consumer scan excludes this
directory so a generated ledger cannot become its own consumer on the next run.

Current evidence:

- `knowledge-refresh-ledger__20260917.md`: deterministic 91-asset W0 ledger.
- `knowledge-refresh-pilot-preflight__20260917.md`: exact three-asset prestate
  and unresolved owner/A2 decisions; no apply authority.
- `knowledge-refresh-phase1-candidate-receipt__20260917.md`: accepted Phase 1
  builder and isolated-candidate validation receipt; no landing authority.
- `knowledge-refresh-phase2-landing-receipt__20260917.md`: exact successful
  three-asset review landing; no current-selection or vector authority.

<!-- PAISHU_META updated_at=2026-09-17T15:33:39+08:00 last_verified_at=2026-09-17T15:33:39+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->

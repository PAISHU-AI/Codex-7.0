# Project Evidence Ledger

## Read When

Before adding durable evidence, source hashes, retrieval records, invalidations, or project-memory claims that should survive handoff.

## Owner

Project assistant.

## Update Trigger

Evidence schema, source-hash policy, memory invalidation policy, or audit script changes.

## Validation

Run `python3 scripts/audit_project_memory_evidence.py`.

## Purpose

The evidence ledger stores compact proof records for durable project claims without keeping raw transcripts, secrets, or noisy logs.

Asset-rectification exception:

- Do not use the evidence layer to preserve deleted old assets, old-route packages, or old-asset archives after they are integrated into the canonical portable runtime.
- For portable-authority migration, store only cleaned current-runtime claims, manifests, inventories, and verification summaries.
- Long memory and project memory may be cleaned and promoted into the portable runtime, but stale old-asset content should not survive as evidence material.

Use it for:

- source-backed governance decisions;
- package or migration validation evidence;
- source-hash records for docs and scripts;
- invalidating stale memory records.

Do not use it for:

- secrets, tokens, cookies, private keys, account IDs, or one-off emotions;
- full command logs;
- copied third-party text that is not needed for validation.

## Files

```text
docs/memory/evidence/index.jsonl
docs/memory/invalidations.jsonl
```

## Evidence Record Schema

Each JSONL line in `index.jsonl` should contain:

```json
{
  "id": "ev.YYYY-MM-DD.NNN",
  "captured_at": "YYYY-MM-DDTHH:MM:SSZ",
  "source": "relative/path",
  "source_hash": "sha256:<hex> or unknown",
  "summary": "short factual claim",
  "linked_ids": ["asset.or.claim.id"],
  "sensitivity": "public|normal|restricted"
}
```

## Invalidation Record Schema

Each JSONL line in `docs/memory/invalidations.jsonl` should contain:

```json
{
  "id": "inv.YYYY-MM-DD.NNN",
  "invalidated_at": "YYYY-MM-DDTHH:MM:SSZ",
  "target_id": "ev.YYYY-MM-DD.NNN",
  "reason": "why the old claim is stale",
  "replacement_id": "optional current evidence id",
  "evidence": ["current/project-relative/source"]
}
```

## Validation Rules

- JSONL must parse.
- IDs must be unique per file.
- `evidence` is required and every listed project-relative path must exist.
- `replacement_id` is the only supersession field; the retired `superseded_by` alias is invalid.
- Referenced source files should exist when the source is a project-relative path.
- `sha256:<hex>` values should match the current source file unless the record is intentionally historical and has a matching invalidation. The evidence audit validates invalidation targets before exempting such historical records from a current-hash mismatch.
- The current-only exception permits removal of an evidence record and its invalidation when both exist only to preserve a deliberately deleted retired asset. It does not permit hiding a still-relevant source loss.

# Project Memory Evidence Layer

## Read When

Before adding, retrieving, superseding, or validating durable project-memory evidence.

## Owner

Project assistant + Rule Governor.

## Update Trigger

The retrieval index, evidence schema, invalidation path, current-only exception, or evidence validator changes.

## Validation

Run `python3 scripts/audit_project_memory_evidence.py` and the project-memory audit.

## Canonical Files

```text
docs/memory/
  README.md
  retrieval-index.json
  evidence/index.jsonl
  invalidations.jsonl
```

- `evidence/index.jsonl` stores concise source-backed records and capture-time SHA-256 values.
- `invalidations.jsonl` is the only invalidation path. Records use `replacement_id`, never the retired `superseded_by` alias, and include one or more current evidence paths.
- `retrieval-index.json` routes future reads to durable documents; it is not a duplicate copy of their content.

## Current-Only Exception

Normal stale facts remain as invalidated evidence. A retired source record may be removed together with its invalidation only when keeping that record would preserve a deleted old asset contrary to this workspace's explicit current-only lifecycle. This exception must not be used to hide a still-relevant failure or source loss.

## Source Hash Meaning

A capture-time hash proves which file bytes supported a record. If the source changes, add a current evidence record and invalidate the old record; do not silently rewrite the old hash. `unknown` is reserved for non-file command evidence that cannot be hashed.

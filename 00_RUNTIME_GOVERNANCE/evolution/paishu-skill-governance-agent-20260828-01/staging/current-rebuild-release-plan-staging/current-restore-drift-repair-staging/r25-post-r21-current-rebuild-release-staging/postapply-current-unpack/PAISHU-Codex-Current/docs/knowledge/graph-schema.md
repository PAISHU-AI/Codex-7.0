# Project Knowledge Graph Schema

## Read When

Before creating, updating, validating, or consuming nodes and edges in `project-graph.json`.

## Owner

Project assistant + Rule Governor.

## Update Trigger

The graph node/edge schema, temporal rules, allowed relation vocabulary, or evidence-hash rule changes.

## Validation

Run the project-memory audit and verify every graph `source_hash` against its sole `evidence` file.

## Activation

This project is KG2 because it is long-lived, contains more than ten durable docs, and repeatedly crosses runtime, service, knowledge, package, security, and validation layers. The graph is a relationship index only; source files remain authoritative.

## Root Object

```json
{
  "schema_version": "1.1",
  "generated_at": "ISO-8601 timestamp",
  "activation": "KG2",
  "nodes": [],
  "edges": []
}
```

## Node Contract

Required: `id`, `type`, `name`, `summary`, `evidence`, `status`, `valid_from`, `valid_to`, `last_verified`, `source_hash`.

Allowed types: `feature`, `module`, `file`, `api`, `db_table`, `doc`, `adr`, `test`, `command`, `config`, `risk`, `issue`, `task`.

## Edge Contract

Required: `from`, `to`, `type`, `evidence`, `confidence`, `status`, `valid_from`, `valid_to`, `last_verified`, `source_hash`.

Allowed types: `implements`, `uses`, `depends_on`, `documented_by`, `tested_by`, `configured_by`, `validated_by`, `changed_by`, `blocked_by`, `mitigates`, `supersedes`, `related_to`.

## Evidence And Time Rules

- Each current node or edge in this initial graph has exactly one project-relative evidence file. `source_hash` is the SHA-256 of that file, prefixed with `sha256:`.
- `last_verified` is the time the evidence path and hash were checked, not the time the underlying design was first conceived.
- `valid_from` is no earlier than the date current project evidence establishes the relation. Unknown historical start dates are not guessed.
- `valid_to` is `null` for current facts. Superseded facts receive `valid_to`, `status: superseded`, and a detailed record in `docs/memory/invalidations.jsonl`.
- `confidence: confirmed` is allowed only for edges directly supported by the named current evidence file.
- Secrets, account identifiers, raw terminal logs, and unsupported inferred relationships are forbidden.

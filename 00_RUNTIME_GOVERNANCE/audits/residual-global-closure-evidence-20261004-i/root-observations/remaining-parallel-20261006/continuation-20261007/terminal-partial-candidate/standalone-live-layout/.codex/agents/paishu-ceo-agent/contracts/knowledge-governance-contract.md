# PAISHU CEO Knowledge Governance Contract

Read for G10 `STATUS`, `AUDIT`, `REMEDIATE`, `VERIFY`, and every task that
changes a governed knowledge source or its vector projection.

## Authority Model

A registered local knowledge root is the semantic authority. A vector database
is a derived retrieval projection and never replaces source files, metadata,
review state, or publish manifests as authority.

Knowledge roots are discovered from `.paishu-knowledge-root.json` markers using
schema `paishu/local-knowledge-root-v1`. The Agent must not hardcode a root count,
folder inventory, metadata-record count, publish-record count, or vector-document
count. A new file under a registered root is automatically audited. Metadata-bearing
assets outside every registered root are reported as unregistered candidates and
require owner review before registration; they are not silently ingested.

Each marker owns a stable root ID, metadata globs, exclusions, and zero or more
vector projections. Projection paths must remain inside the root. Duplicate IDs
are invalid within one root; independent roots are separate namespaces.

A projection may additionally declare one optional `audit_manifest`. When it is
absent, the historical `publish_root` plus YAML `manifest` contract remains the
compatible audit source. When present, it is an audit-only JSON view using
schema `paishu/vector-audit-manifest-v1`; it maps each enabled canonical
Markdown document to its stable service `external_id`, `knowledge_id`, raw-byte
SHA-256, active status, and access tier. The explicit manifest does not replace
the historical ingestion manifest, change source authority, or authorize vector
mutation. Duplicate IDs or paths, path escape, symlinks, missing documents, and
raw-byte hash mismatches fail closed.

## Read-Only Audit

`scripts/knowledge_governance.py audit` is the Agent-owned G10 gate. It:

1. discovers every registered root and markerless metadata candidate;
2. validates required metadata, source references, publish files, source-tree
   hashes, and publish hashes without a fixed record count;
3. accepts only an unauthenticated-origin `http` loopback vector endpoint;
4. reads health, active collections, dashboard state, and content manifests while
   keeping the API token outside output and evidence;
5. compares either the legacy ingestion-normalized hashes or, when explicitly
   configured, stable external IDs plus canonical raw-byte hashes with the
   configured collection;
6. distinguishes missing or changed documents, enabled database-only documents,
   disabled database-only documents, and unknown state;
7. emits redacted findings, stable digests, and an approval-classified repair
   plan while performing zero mutations.

For the global projection, `paishu-global-v4-siliconflow-qwen3-text06b` must be
the configured and sole active collection. Service health alone is not proof of
source parity.

## Repair Boundary

- `A1`: discovery, health, metadata, manifest, dashboard, collection, and parity
  reads.
- `A2`: deterministic regeneration of derived local hashes or manifests only
  when the owning generator and exact preimage are already bound.
- `A3`: marker registration, metadata semantics, ownership, access tier, policy,
  Agent code, contracts, catalog, or other canonical Portable changes.
- `A4`: vector ingest, enable/disable, deletion, collection mutation, database
  backup/restore, Live mirror, package replacement, or external service action.

Vector drift creates an exact A4 reingest plan bound to the collection, source
root, source-manifest digest, database-manifest digest, expected missing/changed
counts, fresh validated `pg_dump`, and post-ingest parity. Reingest must not delete,
enable, or disable database-only documents and must not create or delete a
collection. Disabled extras remain retained unless a separate A4 plan explicitly
binds their lifecycle action.

The pre-remediation `AUDIT-KNOWLEDGE` task and post-remediation
`VERIFY-POST-AUDIT-G10` task run this same Agent-owned gate. A remediation cannot
close G10 using a weaker or different check.

## Foreground And Privacy Rules

Discovery runs only as part of the current foreground task. No daemon, scheduler,
background ingest, hidden project scan, or recursive Agent spawn is allowed.
Output may contain project-relative governance paths and hashes, but never API
tokens, database credentials, raw source content, query results, or private
absolute identity paths.

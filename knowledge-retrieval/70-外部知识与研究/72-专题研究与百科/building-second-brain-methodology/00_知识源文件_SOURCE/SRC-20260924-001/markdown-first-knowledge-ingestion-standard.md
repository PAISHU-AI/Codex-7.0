# Markdown-First Knowledge Ingestion Standard

## Read When

Before landing, updating, reviewing, indexing, publishing, or projecting any
knowledge asset whose input includes PDF, Word, Excel, PowerPoint, Markdown,
HTML, images, archives, exports, or another source format.

## Owner

Knowledge-base owner: PAISHU.
Operational stewards: Information Systems / Data Governance Owner + Knowledge
Base Architect + Project assistant.

## Update Trigger

The source-evidence layout, Markdown knowledge schema, naming convention,
index schema, review lifecycle, or validation command changes.

## Validation

Run:

```bash
python3 -B scripts/validate_markdown_first_knowledge_assets.py \
  --root knowledge-retrieval \
  --format json
```

The existing governance and closed-loop validators remain required. Passing
this validator does not authorize vector publication, provider access, source
deletion, Live synchronization, or Current rebuild.

## Decision

All new knowledge landing and every material update use a Markdown-first
contract:

```text
original source -> immutable evidence registration -> structured extraction
-> reviewed UTF-8 Markdown knowledge -> four Markdown indexes
-> optional derived retrieval projection
```

The original file is evidence, not the knowledge document. A PDF, spreadsheet,
Word file, PowerPoint, HTML file, archive, image, or export must not be placed
directly in the searchable knowledge-document folder. It must first be
registered in the source-evidence folder and distilled into one or more
standard Markdown knowledge documents.

## Required Asset Layout

Every new-contract asset uses exactly these three sibling zones:

```text
<registered-root>/<category>/<asset-slug>/
  README.md
  00_知识源文件_SOURCE/
    SRC-YYYYMMDD-001/
      <original files with original filenames>
  10_知识文档_KB/
    <知识主题>__YYYYMMDD.md
  20_治理索引_GOVERNANCE/
    GOVERNANCE.md
    KNOWLEDGE_INDEX.md
    SOURCE_INDEX.md
    VERSION_INDEX.md
    TAG_INDEX.md
```

Rules:

- `00_知识源文件_SOURCE/` is the evidence layer. It may contain source formats,
  but no curated knowledge document.
- `10_知识文档_KB/` is the formal knowledge layer. It contains only UTF-8
  `.md` files; no PDF, Word, Excel, PowerPoint, HTML, image, archive, database,
  JSON, YAML, CSV, or generated binary is allowed there.
- `20_治理索引_GOVERNANCE/` contains only Markdown governance and index files
  for the asset. Source files and formal knowledge documents must not be copied
  into it.
- Root registration markers and service manifests are infrastructure, not
  knowledge content. Existing machine-readable infrastructure may remain in
  place, but a new-contract asset does not create `metadata.yml`; its knowledge
  metadata lives in Markdown frontmatter and its four Markdown indexes.
- Derived vector/chunk/search outputs remain outside these three source-of-truth
  zones and never write back into them.

## Original Protection And Source Security

`00_知识源文件_SOURCE` is an immutable evidence layer after registration.

- Never edit, rename, overwrite, normalize in place, or delete a registered
  source file.
- Keep the original filename. Store a new revision under a new source ID or
  batch directory instead of replacing the old file.
- Assign each source a stable `source_id`, record its path relative to the asset
  root, and compute SHA-256 from the real bytes.
- The canonical fingerprint format is `sha256:<64 lowercase hex characters>`.
- If a fingerprint cannot be calculated, stop formal landing and report the
  failure. Never fabricate, estimate, or copy an unverified digest.
- Keep passwords, tokens, browser state, private account exports, and
  unnecessary personal data out of the knowledge root. Sensitive sources need
  an explicit access tier and a desensitization/permission decision before
  knowledge extraction or external projection.
- A hash mismatch, missing registered path, or unindexed new source is a failed
  evidence check. It is not repaired by silently rewriting `SOURCE_INDEX.md`.

## Source-Type Extraction Requirements

Conversion means knowledge organization, not extension replacement.

| Source type | Minimum extraction evidence |
|---|---|
| PDF | Page references; OCR status for scanned pages; unreadable or omitted pages listed. |
| Word | Heading/table/list structure retained; tracked changes or comments disclosed when relevant. |
| Excel | Workbook and sheet names; cell/range provenance for material facts; formulas distinguished from displayed values. |
| PowerPoint | Slide numbers; speaker notes and charts distinguished from visible slide text. |
| Markdown / text | Original file remains in SOURCE; curated Markdown is a separate file in KB. |
| HTML | Saved source file or bounded URL reference, capture date, title, and extraction boundary; scripts/navigation are not treated as facts. |
| Image / scan | OCR method/status, page/image reference, and unreadable areas declared. |
| Archive / export | Archive hash plus an inventory; only selected, authorized members are extracted. |

Every generated knowledge statement must be traceable to one or more
`source_id` values. Missing facts are marked `待补充`; inference, conflicts, or
uncertain extraction are marked `待审核`. Formatting cleanup alone does not
refresh knowledge validity.

## File Name, Identity, Version, And Dates

Formal knowledge documents use UTF-8 Markdown only.

- First release: `知识主题__YYYYMMDD.md`.
- A second release of the same topic on the same business date:
  `知识主题__r02__YYYYMMDD.md`; then `r03`, `r04`, and so on.
- The date is the real generation date in the machine's current business time
  zone. This project currently uses `Asia/Shanghai`.
- One topic and applicability scope keeps one stable `knowledge_id` across
  versions. A materially different scope receives a new `knowledge_id`.
- `version` increments independently of the filename revision suffix.
- `generated_at` is the generation date of this Markdown version.
- `updated_at` is the latest content update date of this Markdown version.
- `source_date` is the date explicitly stated by the source; use `null` when the
  source does not state one.
- `last_verified_at` changes only after the responsible owner rechecks both the
  source and current applicability. Reformatting, renaming, re-chunking, or
  re-indexing must not refresh it.
- `review_due_at` is the agreed next review date. Passing it changes
  `freshness_status` to `pending_review` / `待复核`; it does not by itself prove
  that the knowledge is invalid.
- Only an explicit `effective_until` date or an authoritative revocation source
  supports an `expired` / `deprecated` conclusion.

## Required Markdown Frontmatter

Each file in `10_知识文档_KB/` starts with this compatible metadata block:

```yaml
---
schema_version: paishu/markdown-knowledge-document-v1
id: KB-STABLE-ID
knowledge_id: KB-STABLE-ID
title: 知识主题
version: v1.0
status: review
freshness_status: current
knowledge_types: [fact]
owner: PAISHU
access_tier: internal
source_ids: [SRC-YYYYMMDD-001-01]
source_ref: 00_知识源文件_SOURCE/SRC-YYYYMMDD-001/原文件名.pdf
source_date: null
generated_at: YYYY-MM-DD
updated_at: YYYY-MM-DD
last_verified_at: null
last_reviewed: null
review_due_at: YYYY-MM-DD
effective_from: null
effective_until: null
tags: [标签一, 标签二]
supersedes: null
superseded_by: null
---
```

`id`, `last_reviewed`, and `source_ref` remain present for compatibility with
the existing knowledge-governance auditor. `knowledge_id`,
`last_verified_at`, and `source_ids` are the normative fields for the new
contract. Do not fill `null` fields with invented dates or identities.

## Knowledge Document Body

After frontmatter, a formal knowledge document contains at least:

```text
# Title
## Applicable scope
## Core knowledge
## Evidence and source mapping
## Conflicts, uncertainty, and missing information
## Usage boundary
## Review record
```

The body must be self-contained enough for retrieval, while preserving precise
source references. Tables extracted from spreadsheets or slides must identify
their source sheet/range or slide number. Long source text is summarized or
structured; it is not copied wholesale merely to create a Markdown extension.

## Four Required Indexes

Indexes are Markdown tables and are updated in the same foreground transaction
as a new or revised knowledge document.

### KNOWLEDGE_INDEX.md

Records exactly one current row per `knowledge_id`:

```text
knowledge_id | title | scope | current_version | current_file | status |
freshness_status | source_ids | last_verified_at | review_due_at | owner
```

### SOURCE_INDEX.md

Records every registered source file:

```text
source_id | relative_path | sha256 | source_date | registered_at |
access_tier | linked_knowledge_ids | status
```

`relative_path` points into `00_知识源文件_SOURCE/`; `sha256` must equal the
current bytes. The same source path or source ID must not identify two different
byte streams.

### VERSION_INDEX.md

Records the version chain without deleting history:

```text
knowledge_id | version | file | generated_at | updated_at | supersedes |
superseded_by | is_current
```

Exactly one row per `knowledge_id` is current. Supersession must be explicit;
the lexicographically newest filename is not automatically authoritative.

### TAG_INDEX.md

Records retrieval tags only for current knowledge:

```text
tag | knowledge_ids | current_files | updated_at
```

Tags are controlled retrieval aids, not authority. A tag does not override
scope, status, dates, source evidence, access tier, or review state.

## Retrieval And Answering Rules

For internal factual questions:

1. Search `KNOWLEDGE_INDEX.md`, `SOURCE_INDEX.md`, `VERSION_INDEX.md`, and
   `TAG_INDEX.md`, then open the current knowledge document and its registered
   source evidence when needed.
2. Exclude duplicate outputs from WORKSPACE, ARCHIVE, EXPORT, staging, compiled
   packages, and derived vector/chunk directories.
3. Report the knowledge file, source date, verification/freshness status,
   source ID, and registered source location.
4. If no governed knowledge is found, state that it was not found. Do not fill
   the gap with an uncited assumption.
5. Never choose authority only because a filename has the latest date.
6. When sources conflict, state each applicability scope, source, conflict, and
   unresolved verification point. Do not silently merge or choose one.

## Landing Transaction

```text
1. classify value, permission, sensitivity, and destination
2. copy the untouched original into a new SOURCE batch using its original name
3. compute and register the real SHA-256
4. extract and organize knowledge with source/page/sheet/slide references
5. write a new standard Markdown knowledge document
6. update all four Markdown indexes atomically
7. run the Markdown-first validator and existing governance validators
8. owner review changes status/freshness; formatting alone does not
9. perform vector publication only with separate authorization and parity proof
```

Failure in steps 2-7 leaves the asset unlanded or in review. Partial extraction
must be declared; it must not be presented as complete knowledge.

## Legacy And Migration Boundary

This standard is prospective.

- Existing `source/`, `kb/`, `metadata.yml`, databases, indexes, and published
  projections remain legacy evidence until a bounded migration is approved.
- Do not bulk rename, move, rewrite, delete, or auto-generate stable IDs for
  legacy assets.
- A legacy asset enters the new contract only when it is materially updated or
  selected in an exact migration batch. The migration preserves old evidence,
  computes real hashes, assigns reviewed IDs, and records the supersession path.
- A new validator pass proves only the new-contract assets it inspected. It
  does not imply that the legacy corpus has been migrated or re-verified.

<!-- PAISHU_META updated_at=2026-09-17T22:16:41+08:00 last_verified_at=2026-09-17T04:50:23+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->

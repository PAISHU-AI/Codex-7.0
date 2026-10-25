---
name: paihang-knowledge-pipeline
description: Project-local lightweight orchestrator for cleaning, structuring, reviewing, naming, publishing, and validating <UserName> Knowledge OS 2.0 assets. It resolves the current derived collection from the registered knowledge-root marker, never from a retired hard-coded collection. Do not use it for deep course/article distillation, ordinary file search, compiling an installable knowledge skill, or deleting a vector collection.
---

# <UserName> Knowledge Pipeline

Use this skill to coordinate the existing knowledge workflow. Keep the canonical source files under `knowledge-retrieval/`; treat PostgreSQL/pgvector as a rebuildable projection, never as the source of truth.

## Route

```text
source inventory
  -> extraction and retention gate
  -> clean and classify
  -> name and structure
  -> deduplicate and mark review state
  -> human approval gate
  -> build vector-publish root
  -> resolve the unique active projection from the registered root marker
  -> ingest only after exact provider approval
  -> source-backed retrieval smoke test
```

Delegate the domain work instead of duplicating it:

- Use `knowledge-base-architect` for knowledge architecture, retention/extraction decisions, metadata, lifecycle, permissions, and review decisions.
- Use `structured-text-pipeline` for repeated forms, tables, records, and semi-structured exports.
- Use `paihang-vector-knowledge-service` only for the approved derived projection and health/retrieval validation.
- Use `knowledge-alchemist` only when the user explicitly wants deep distillation, teaching notes, articles, or slides before the knowledge-base step.

## Operating rules

1. Read `AGENTS.md`, `.ai_project.md`, `knowledge-retrieval/README.md`, and `docs/knowledge/local-knowledge-base-workflow.md` before changing project knowledge.
2. Inventory first. Do not ingest, rename, delete, or overwrite files before reporting the source groups, file counts, statuses, and obvious duplicates.
3. Run the extraction and retention gate before classifying assets as keep/merge/review. Common knowledge, generic methods that have not become <UserName>-fixed workflows, low-value one-off details, raw transcripts/logs/long text, and model-reconstructable information default to no-ingest with a reviewable reason.
4. Preserve the original source. Write cleaned knowledge as a separate governed asset or publish projection; never silently replace the original DOCX, PDF, JSON, or Markdown source.
5. Give every publishable asset a meaningful title, stable `source_id`, `source_asset`, `source_status`, `source_owner`, `vector_publish_status`, `access_tier`, and review date where known. Never use `README`, `metadata`, or a raw filename as the final knowledge title when a real title can be recovered.
   New or materially revised Knowledge OS 2.0 units also declare source-supported `knowledge_types` (`fact`, `judgment`, `action`), optional `effective_from` / `effective_to`, and stable `related_ids`; missing legacy values remain review gaps and are never inferred automatically.
6. Separate facts, interpretation, and unresolved claims. Mark missing evidence as `待补充`; mark conflicts or AI-derived claims as `待审核` with confidence.
7. Exclude structural noise and non-retainable material by default: directory README files, metadata-only files, generated indexes, raw exports, duplicate revisions, common knowledge, unadapted generic methods, low-value one-offs, raw chat/log/process traces, and model-reconstructable content. Keep `draft` or `review` assets out of default retrieval; in an explicitly approved migration, stage them with their original database status rather than promoting them to `active`.
8. Do not merge merely similar files without preserving provenance. Prefer one curated asset per reusable knowledge unit and record source references inside the asset.
9. Never delete the legacy collection or source files as part of this skill. Cleanup is a separate high-risk maintenance task that requires explicit confirmation, a backup, dependency checks, and a rollback/rebuild plan.

## Workflow

### 1. Inventory and classify

Inspect the requested source root and classify each candidate as:

- `keep`: reviewed, substantive, and reusable;
- `merge`: overlapping content that can be consolidated while preserving source references;
- `exclude`: README/metadata/generated/raw/noise, duplicate material, common knowledge, unadapted generic methods, low-value one-offs, raw chat/log/process traces, or model-reconstructable content;
- `review`: useful but not yet approved, incomplete, stale, or permission-sensitive;
- `discard`: only when the user explicitly authorizes removal of a source file.

Report counts and representative examples before a large rewrite. If the source root is the project knowledge base, use the category folders defined by `docs/knowledge/local-knowledge-base-workflow.md`.

### 2. Clean and structure

For each `keep` or approved `merge` asset:

- normalize encoding, whitespace, headings, tables, bullets, and page artifacts;
- select a knowledge shape: FAQ, SOP, card, methodology, policy, research, entity record, or hybrid;
- split unrelated topics into separate documents;
- keep sections small enough for retrieval and make each document answer one reusable question or support one workflow;
- preserve exact source references and permissions;
- add `待补充` or `待审核` markers instead of inventing missing details.

For repeated forms or structured records, define the target schema before parsing and keep parser quality signals and rejected records visible.

### 3. Build the governed publish root

Use the existing project builder when available:

```bash
python3 scripts/build_vector_publish_root.py
```

The expected publish root is:

```text
knowledge-retrieval/10_GOVERNANCE/vector-publish/
```

Review the generated `vector-publish-manifest.yml` and confirm that every included file has a meaningful title and an approved status. The publish root is a derived projection of reviewed source assets; it is not a replacement for the canonical knowledge folders.

### 4. Approval gate

Before ingestion, present:

- included assets and their source references;
- excluded or no-ingest assets and the reason for exclusion;
- unresolved `待补充` / `待审核` items;
- the exact collection resolved from the registered root's unique active projection, or an explicit collection that exactly matches that marker;
- access tier and owner;
- whether this is a new build or an idempotent update.

Do not ingest assets whose permissions, source status, or intended audience are unclear.

### 5. Publish to the current marker-bound projection

Check service health first, then ingest only the approved publish root:

```bash
paihang-kb health
paihang-kb ingest "/absolute/path/to/knowledge-retrieval/10_GOVERNANCE/vector-publish" \
  --collection "$(read the exact active collection from .paihang-knowledge-root.json)" \
  --access-tier internal \
  --owner "<UserName> Knowledge Steward"
```

Do not use the legacy `paihang-global` collection for new ingestion. The service deduplicates unchanged content by hash and retains revisions for changed documents.

For an explicitly approved collection migration containing mixed `active`, `review`, and `draft` assets, preserve each frontmatter status with the bundled importer:

```bash
"$HOME/Library/Application Support/<UserName>/knowledge-service/venv/bin/python" \
  portable-runtime/.codex/skills/paihang-knowledge-pipeline/scripts/ingest_status_aware.py \
  "/absolute/path/to/knowledge-retrieval/10_GOVERNANCE/vector-publish" \
  --project-root "/absolute/path/to/project"
```

The importer never prints the service token. `review` and `draft` records remain excluded by the service's default retrieval filter until separately reviewed and promoted.
It fails closed when no registered root exists, more than one active projection is present, an explicit collection disagrees with the marker, or a retired collection is requested. The importer preserves supported Knowledge OS 2.0 metadata but never invents it.

### 6. Validate retrieval

Run at least three source-backed smoke tests that represent the intended use, without relying on a manually specified legacy collection:

```bash
paihang-kb search "客户素材需求清单需要哪些内容" --top-k 5
paihang-kb search "获客文案脚本如何拆解" --top-k 5
paihang-kb search "AIGC视觉生产如何做质检" --top-k 5
paihang-kb stale --overdue-days 180
paihang-kb health
```

Confirm that results:

- resolve to the curated publish root;
- have meaningful titles rather than `README` or `metadata`;
- point back to the correct source asset;
- do not rely on `draft`, `review`, or unapproved claims;
- remain usable after a service restart if a restart was part of the deployment.

Read the returned source before using a result in a final deliverable. A successful vector match is discovery evidence, not approval of the underlying claim.

## Output contract

Return a concise pipeline report containing:

- source root and inventory counts;
- extraction decision summary, including no-ingest reasons;
- kept, merged, excluded, and review-pending assets;
- publish root and manifest path;
- target collection and ingestion result;
- retrieval smoke-test queries and source titles;
- health/staleness result;
- unresolved risks and the next human approval needed.

If no reviewed source is available, stop before ingestion and ask for source material or approval. If validation fails, report the actual failure and do not claim publication complete.

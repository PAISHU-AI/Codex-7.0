# Local Knowledge Base Workflow

## Read When

Before ingesting FAQ, SOP, people, product, case, research, policy, technical interface, RAG material, or knowledge-governance content.

## Owner

Knowledge-base owner: PAISHU.
Operational stewards: Project assistant + Knowledge Base Architect + Rule Governor.

## Update Trigger

Local knowledge roots, category folders, routing policy, skill compilation rules,
or migration package behavior changes.

## Validation

Every registered root has a valid `.paishu-knowledge-root.json`,
`python3 scripts/validate_knowledge_skill_closed_loop.py` confirms the
knowledge skill chain remains consistent,
`python3 scripts/audit_knowledge_governance.py` discovers and validates all roots,
and `bash scripts/final_release_check.sh` passes.

## Decision

The user wants future fed knowledge content compiled into local knowledge bases using installed professional skills.

The current architecture is `PAISHU Knowledge OS 2.0`: new or materially
revised retrieval-ready units distinguish facts, judgments and actions; derived
retrieval may combine exact/lexical, semantic/vector and governed relationships;
consumers receive a source-cited `paishu-context-pack/v1`. Read
`docs/knowledge/paishu-knowledge-os-2.0.md` for the complete contract and the
A1 source-ready versus A2 runtime-active boundary.

## RAG Authority Boundary

`knowledge-retrieval/` is this project's RAG knowledge base and source authority: it owns raw source materials, curated `kb/` content, metadata, review state, access tier, and governance records.

`paishu-global-v4-siliconflow-qwen3-text06b` is the current sole active derived text projection. It does not replace, edit, or become authoritative over `knowledge-retrieval/`. An eligible source may complete governed landing before provider authorization; until projection is separately authorized and verified it must carry `projection_pending`. Historical `paishu-global-v2` and `paishu-global-v3-siliconflow-qwen3vl` references are evidence only and must not be used by active ingestion defaults.

## Markdown-First Landing Boundary

Read `docs/knowledge/markdown-first-knowledge-ingestion-standard.md` before
landing or materially updating an asset. New writes use three sibling zones:

```text
00_知识源文件_SOURCE/ -> immutable registered originals
10_知识文档_KB/ -> UTF-8 Markdown knowledge only
20_治理索引_GOVERNANCE/ -> four Markdown indexes and governance note
```

The required order is source registration and real SHA-256, structured
extraction, fact/judgment/action classification, source locator binding,
standard Markdown generation, four-index update, validation, review, and only
then an optional separately authorized projection. A conversion that only
changes a file extension is not knowledge organization.

Existing `source/`, `kb/`, and `metadata.yml` layouts remain legacy-readable.
The system is double-read/single-write: read both contracts, write only the new
contract. Do not mix them inside one asset or bulk migrate old paths/IDs.

## Client Delivery Boundary

Knowledge-base files created for an existing external brand or project are client deliverables, not local RAG ingestion material. Deliver them in the requested client format, such as Markdown, HTML, or PDF, without automatically storing them in `knowledge-retrieval/`, chunking them, or publishing them to the current default text collection.

An external client asset may enter the local RAG knowledge base only after a separate decision to retain it as a case study or to extract reusable knowledge. That retained asset must be de-identified as needed, scoped to reusable knowledge, and carry source, permission, review, and usage-boundary metadata; the original client deliverable remains outside the local RAG root.

## System-Owned Knowledge And Required Synchronization

System-owned knowledge may be directly landed in the selected RAG root when it meets the normal source, metadata, access, and review requirements. The same foreground delivery either completes an authorized derived projection and parity check, or records `projection_pending` with the exact authorization/verification gap. The vector sync preserves `active`/`review`/`draft`; it does not bypass governance or make non-active material retrievable.

This decision is correct with one boundary:

- Build a local knowledge base first with `knowledge-base-architect`.
- Compile to installable `.skill` only when the knowledge base needs to be portable, installable, reusable by colleagues, or directly invoked by Codex.

This avoids turning every small note into an over-engineered skill while preserving a clean upgrade path.

## Default Root And Dynamic Registration

The default local knowledge retrieval area is:

```text
knowledge-retrieval/
```

It is a project-root directory and is included in the colleague pack. It is not
the only possible knowledge root.

Any number of additional project-local knowledge roots may be registered by
placing `.paishu-knowledge-root.json` at that root. The marker defines a stable
root ID, metadata globs, exclusions, and optional vector projections. The PAISHU
CEO G10 gate discovers markers dynamically; it does not hardcode a root count,
folder inventory, metadata count, publish count, or vector-document count.

New files under a registered root are included automatically on the next
foreground audit. Metadata-bearing assets outside registered roots are reported
as candidates for owner review; they are not silently registered or ingested.

## Category Folders

| Category | Folder |
|---|---|
| Intake | `knowledge-retrieval/00_INBOX/` |
| FAQ | `knowledge-retrieval/01_FAQ/` |
| SOP | `knowledge-retrieval/02_SOP/` |
| People | `knowledge-retrieval/03_PEOPLE/` |
| Products | `knowledge-retrieval/04_PRODUCTS/` |
| Cases | `knowledge-retrieval/05_CASES/` |
| Research | `knowledge-retrieval/06_RESEARCH/` |
| Policies | `knowledge-retrieval/07_POLICIES/` |
| Technical interfaces | `knowledge-retrieval/08_TECH_INTERFACES/` |
| RAG materials | `knowledge-retrieval/09_RAG_MATERIALS/` |
| Governance | `knowledge-retrieval/10_GOVERNANCE/` |
| Compiled skills | `knowledge-retrieval/99_COMPILED_SKILLS/` |

## Skill Workflow

Use `docs/knowledge/knowledge-skill-closed-loop-run-card.md` as the compact
decision card when choosing between source-only landing, structured extraction,
vector projection, content grounding, or `.skill` compilation.

```text
messy input
-> optional knowledge-alchemist extraction
-> knowledge-base-architect local KB asset
-> optional paishu-knowledge-pipeline orchestration for cleaning, publishing, and validation
-> optional paishu-vector-knowledge-service derived retrieval projection
-> optional knowledge-graph-skill-builder .skill compilation
```

The cross-platform deployment/package contract remains exactly three skills:

```text
knowledge-base-architect
-> structured-text-pipeline
-> paishu-vector-knowledge-service
```

`paishu-knowledge-pipeline` is a project-local optional coordinator for
inventory, cleaning, naming, review gates, vector-publish preparation, ingestion
coordination, and retrieval smoke tests. It is not a fourth required member of
the deployment package.

## Routing Rule

This workflow is passive. It activates when the user feeds knowledge material, asks to create/search/reuse a knowledge base, or the current task clearly needs stored knowledge. The existence of `knowledge-retrieval/` or a broad keyword is not enough to trigger ingestion or `.skill` compilation.

When the user feeds FAQ, SOP, people, product, case, research, policy, technical interface, RAG source, or knowledge-governance material:

1. Route to `knowledge-base-architect` first.
2. Register untouched original files under a new
   `00_知识源文件_SOURCE/SRC-YYYYMMDD-NNN/` batch, preserve their names, compute
   real SHA-256 values, and stop if the evidence cannot be hashed.
3. Organize the source into standard UTF-8 Markdown under
   `10_知识文档_KB/`; preserve page, sheet/range, slide, section, or archive-member
   locators and mark gaps/conflicts.
4. Update `KNOWLEDGE_INDEX.md`, `SOURCE_INDEX.md`, `VERSION_INDEX.md`, and
   `TAG_INDEX.md` under `20_治理索引_GOVERNANCE/`.
5. Store the asset under the task-selected registered root; use
   `knowledge-retrieval/<category>/` when no other registered owner is selected.
6. Run `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root
   <registered-root> --format json` plus the existing governance checks.
7. Resolve the unique active collection from the registered root marker. If provider authorization exists, hand the governed source to `paishu-vector-knowledge-service`, preserve review state and verify parity; otherwise set `projection_pending` and stop before data leaves the device.
8. When a bounded consumer needs retrieved context, compile
   `paishu-context-pack/v1`; never pass raw vector chunks as execution authority.
9. Use `knowledge-graph-skill-builder` only when `.skill` packaging is needed.
10. Store generated `.skill` packages under the selected root's governed compiled
   output; the default is `knowledge-retrieval/99_COMPILED_SKILLS/`.

## Anti-Overengineering Rule

Do not compile into `.skill` by default for:

- one-off notes;
- temporary drafts;
- tiny source fragments;
- content not expected to be reused;
- content with unresolved sensitive data or permissions.

Instead, keep the material as a local knowledge entry and mark gaps as `待补充` or `待审核`.

## Active Hook Boundary

Registered knowledge roots are storage and retrieval areas, not automatic
ingestion daemons. Discovery and read-only audit run only in the current
foreground governance task. Do not ingest, normalize, compile, or mutate a root
unless the user asks for it, a task needs it, or a higher-priority project rule
explicitly requires it. Once the user has requested and completed formal landing
of an eligible knowledge asset, its required current-default text collection synchronization
is part of that same foreground delivery, never a background job.

The global vector database is a governed derived projection. It is refreshed only after its exact authorization; a pending projection never replaces or invalidates the landed source, source review, or content-production knowledge gate.

## Content Production Knowledge Gate

Before producing final or near-final Office / Creative content, the assistant must search and read related local knowledge first.

Covered production includes articles, copy, speeches, scripts, social posts, cards, posters, PPT/deck/courseware text, reports, proposals, strategy memos, business analysis, legal/policy/tender drafts, FAQ, SOP, and customer-facing materials.

Gate sequence:

1. Identify subject, audience, deliverable type, and required categories.
2. Search the matching folders across registered roots, beginning with
   `knowledge-retrieval/` when it owns the subject.
3. Read relevant files before writing final content.
4. If relevant knowledge exists but is incomplete, ask for the missing source.
5. If no relevant knowledge exists, stop content production and ask the user to submit source material.

The assistant may provide an intake checklist, but must not produce final content from unsupported assumptions.

<!-- PAISHU_META updated_at=2026-09-17T22:16:41+08:00 last_verified_at=2026-09-17T04:50:23+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->

# Existing Knowledge Markdown-First Refresh Plan

## Read When

Before refreshing, migrating, reindexing, superseding, validating, or
republishing any existing legacy knowledge asset under `knowledge-retrieval/`
into the Markdown-first contract.

## Owner

PAISHU is the sole accountable knowledge-base owner. Supporting roles and tools
may prepare, validate, or review assets, but they do not replace the owner.
A designated reviewer separately accepts knowledge meaning, scope, and current
applicability; ownership alone never constitutes review.

## Update Trigger

The legacy inventory, Markdown-first schema, migration classification,
source-protection rule, vector manifest, knowledge validator, asset dependencies,
or an approved migration batch changes.

## Validation

Planning evidence is refreshed with:

```bash
python3 -B scripts/audit_knowledge_governance.py --service-mode off
python3 -B scripts/validate_markdown_first_knowledge_assets.py \
  --root knowledge-retrieval --format json
python3 -B scripts/validate_knowledge_skill_closed_loop.py
python3 -B scripts/audit_project_memory_evidence.py
```

Each future migration batch adds exact source/tree hashes, source-to-knowledge
mapping, dependency checks, focused validator output, and owner review. Vector
checks are separate and run only when projection is authorized.

## Status And Authority

- Plan status: `global_markdown_first_landing_complete_no_cutover`
- Planning mode: all 91 legacy dispositions reconciled; current selection unchanged
- Mutation authority: `false`
- Current migrated Markdown-first assets: `80` review-only assets / `763` documents
- Existing legacy assets changed by this plan: `0`
- Vector/provider action: `not_authorized`
- Portable / Live / Current action: `out_of_scope`
- Cleanup or deletion: `not_authorized`
- Global catalog: `complete` — 763 documents and 836 sources indexed across
  all 80 new-contract assets
- Review queue: `KR1 582 / KR2 35 / KR3 114 / KR4 32`
- Local retrieval acceptance: `15/15`, source-traceable
- Mechanical fidelity: `759/759` mapped documents passed; four pilot documents
  remain independently accepted
- Review execution: `33` priority-pure packets, maximum `25` documents each
- Pre-review diagnostics: `KQ0 0 / KQ1 560 / KQ2 129 / KQ3 74 / KQ4 0`;
  match values redacted and content unchanged
- Remediation proposals: 33/33 review batches covered; 561 date candidates,
  202 date-confirmation gaps, and no blind narrative redaction
- CURRENT readiness: `0/763`; default projection readiness: `0/763`;
  fail-closed guard active and provider/vector calls not performed
- Machine review receipts: `33` hash-bound templates covering `763/763`;
  pending `763`, accept-active-ready `0`
- Knowledge-base owner identity: `PAISHU`; formal document metadata `763/763`
  and asset-level knowledge-index rows `763/763` normalized, with source bytes,
  core knowledge bodies, review states, and legacy provenance unchanged

The local Markdown-first migration is complete. Future material updates still
freeze exact targets, pre-hashes, source mappings and disposition before write.
Current selection and vector publication remain separate downstream decisions.
The global catalog and review evidence are recorded in
`docs/knowledge/evidence/knowledge-refresh-global-catalog-receipt__20260917.md`.
The executable review workset and fidelity evidence are recorded in
`docs/knowledge/evidence/knowledge-refresh-review-readiness-receipt__20260917.md`.
The privacy, rights, freshness, quantitative-claim and duplicate-candidate
diagnostics are recorded in
`docs/knowledge/evidence/knowledge-refresh-pre-review-diagnostics-receipt__20260917.md`.
The proposal-only r02/date/rights/claim/pending-marker actions are recorded in
`docs/knowledge/evidence/knowledge-refresh-remediation-proposals-receipt__20260917.md`.
The CURRENT and projection fail-closed result is recorded in
`docs/knowledge/evidence/knowledge-refresh-current-readiness-receipt__20260917.md`.
The reviewer decision schema and fail-closed receipt validator are recorded in
`docs/knowledge/evidence/knowledge-refresh-review-receipt-contract__20260917.md`.
The exact owner-identity normalization boundary and receipt are recorded in
`docs/knowledge/evidence/knowledge-refresh-owner-identity-receipt__20260917.md`.

## Objective

Refresh the current governed knowledge corpus into the approved three-zone
contract without losing original evidence, inventing metadata, silently
changing meaning, or treating vector output as source authority:

```text
00_知识源文件_SOURCE/      immutable source evidence and historical inputs
10_知识文档_KB/            current UTF-8 Markdown knowledge documents
20_治理索引_GOVERNANCE/    governance note and four Markdown indexes
```

Every refreshed asset must use the document template at
`docs/knowledge/templates/standard-knowledge-document.md` and the index schemas
at `docs/knowledge/templates/standard-knowledge-indexes.md`.

The target semantic classification is
`docs/knowledge/ip-personal-knowledge-architecture-v2.md`. Johnny.Decimal is
the navigation/address layer; it does not replace the three physical zones,
four indexes, document genre, lifecycle status, or vector-projection boundary.
Existing numeric folders and vector publish sequence numbers must never be
treated as JD addresses.

## Pre-Refresh Baseline — 2026-09-17

This historical pre-refresh baseline comes from the registered root and
metadata-bearing assets before Phase 2 landing. Current landing state is
governed by the Phase 2 receipt below.

| Measure | Pre-refresh evidence |
|---|---:|
| Registered legacy assets | 91 |
| Metadata state | 91/91 complete; current read-only audit has 0 findings |
| `active` | 48 |
| `active_internal` | 1 |
| `review` | 42 |
| `internal` access | 59 |
| `confidential` access | 31 |
| `public` access | 1 |
| Files under legacy `source/` | 260 |
| Source bytes | 113,330,108 bytes, about 108.1 MiB |
| Legacy KB files | 765 |
| Markdown KB files | 763 |
| Non-Markdown KB files | 2 |
| Current vector-publish manifest records | 91 |
| Default-retrievable manifest records | 54 |
| Review / non-retrievable manifest records | 37 |
| Existing manifest row audit | 91 rows; 0 orphan `source_asset` rows and 0 actual publish-file hash mismatches |
| Reverse asset coverage | 83/91 discovered assets have at least one manifest row; 8 require an explicit exemption or projection disposition |
| Legacy records with `knowledge_types` | 0/91 |
| Legacy records with `effective_from` / `effective_to` | 0/91 |
| Legacy records with `related_ids` | 0/91 |
| New-contract assets before refresh | 0 |

Current global landing state: `80` new-contract assets / `763` Markdown
knowledge documents / `836` registered sources / `320` indexes, all
review-only and non-current. The global landing receipt is the current
authority for this landing state:
`docs/knowledge/evidence/knowledge-refresh-global-landing-receipt__20260917.md`.

Category distribution:

| Category | Assets |
|---|---:|
| `00_INBOX` | 1 |
| `01_FAQ` | 1 |
| `02_SOP` | 15 |
| `03_PEOPLE` | 1 |
| `04_PRODUCTS` | 1 |
| `05_CASES` | 3 |
| `06_RESEARCH` | 31 |
| `07_POLICIES` | 1 |
| `08_TECH_INTERFACES` | 1 |
| `09_RAG_MATERIALS` | 22 |
| `10_GOVERNANCE` | 14 |

Observed source formats include Markdown, PDF, DOCX, XLSX, ZIP, PNG, WebP,
JSON, JSONL, CSV, YAML, TXT, and SHA-256 sidecars. The refresh therefore cannot
be implemented as one file-extension replacement.

## Phase 0 Execution Receipt — 2026-09-17

- Formal ledger:
  `docs/knowledge/evidence/knowledge-refresh-ledger__20260917.md`
- Ledger schema: `paishu/knowledge-refresh-ledger-v1`
- Ledger digest:
  `sha256:12b40ffea3055980f4a0e42abaf5330ba0a1f6da2340819bfa384967d0b1040e`
- Reconciled baseline: 91 assets, 260 source files, 765 KB files, 46/8/37
  A/B/C classes, and 91 manifest rows.
- Source/KB mutation: none.
- Verification: 20 focused unit tests passed, Python compilation passed, and
  two fresh JSON processes produced byte-identical output.
- Independent review: specification and quality both accepted after the
  primary repaired fail-closed directory traversal, bounded YAML parsing,
  governance-directory classification, and evidence-output isolation.

The ledger reports `vector_mapping_incomplete` because these eight discovered
assets have no manifest row:

- `00_INBOX/ai-export-20260727`
- `06_RESEARCH/dahhealth-business-format-ai-capability-map-20260809`
- `06_RESEARCH/fde-industry-observation-practice-2026`
- `06_RESEARCH/health-industry-reports-2026`
- `06_RESEARCH/xiaohongshu-content-operations-timeliness-review`
- `09_RAG_MATERIALS/ai-self-media`
- `09_RAG_MATERIALS/personal-operating-growth-course`
- `10_GOVERNANCE/paishu-content-execution-standards`

This is an open governance finding, not permission to add, ingest, disable, or
delete vector records. Some omissions may be intentional, but they require an
explicit exemption/disposition instead of inference.

## Phase 1 Execution Receipt — 2026-09-17

- Candidate builder: `scripts/build_markdown_first_refresh_candidate.py`
- Focused tests: `tests/test_build_markdown_first_refresh_candidate.py`
- Durable receipt:
  `docs/knowledge/evidence/knowledge-refresh-phase1-candidate-receipt__20260917.md`
- Isolated candidate root:
  `/private/tmp/paishu-kb-refresh-pilot-candidates-20260917`
- Result: 3 candidate assets, 4 source copies, 4 Markdown knowledge
  documents, and 12 required indexes.
- Candidate tree SHA-256:
  `sha256:80cf9c67f680190f9a6669a6c6a6e8bb2fcb07dbfafe74e3c72562bfcf6fe9d5`
- Receipt SHA-256:
  `sha256:d72d60cf4d4c58eaabf5ae35723b161f8e90e2d23606b0ef05f39487b1cb47ee`
- Determinism: an independent second build produced the same 27-file tree
  digest and no file differences.
- Verification: 13 focused tests passed, Python compilation passed, the
  existing Markdown-first validator accepted all candidates, and the legacy
  W0 summary/tree digest was identical before and after candidate generation.
- Independent review: specification and quality accepted after three bounded
  fix rounds closed path escape, concurrent publication, prestate drift,
  metadata relationship, source mapping, owner preservation, and explicit
  negative-test gaps.

At Phase 1 completion, the candidates were `review`, `pending_review`,
isolated, non-current, and `mutation_authority=false`. Their JD homes and IDs
were proposals pending source owner acceptance; no candidate had yet been
copied into `knowledge-retrieval/`. This is the historical Phase 1 state.
Phase 2 subsequently landed formal copies with accepted semantic homes and
stable IDs; its receipt below is the current authority for landing state.

## Phase 2 Landing Receipt — 2026-09-17

- Durable receipt:
  `docs/knowledge/evidence/knowledge-refresh-phase2-landing-receipt__20260917.md`
- Authorization ID: `user-continue-20260917-phase2-landing`
- Scope: `three_asset_landing_no_cutover_no_vector`
- Result: three Markdown-first assets landed with four final knowledge IDs,
  four byte-identical source copies, four review knowledge documents, and
  twelve required indexes.
- Legacy asset changes: none; all three legacy tree hashes remained identical.
- Current selection: unchanged; `CURRENT_SELECTION.md` does not exist.
- Vector/provider/runtime calls or writes: none.
- Landing transaction: success; rollback status `not_needed`.
- Validation: registered root has 3 new-contract assets, 4 sources, 4 knowledge
  documents, 12 indexes, and 0 Markdown-first errors.

The landed documents remain `review` and `pending_review` with
`last_verified_at: null`. Landing accepts their semantic home and stable
identity only; it does not claim content applicability review or current
retrieval authority.

## Migration Principles

1. **Original evidence wins.** Registered source bytes are never edited,
   overwritten, normalized in place, or deleted by the refresh.
2. **Copy and bind, do not pretend.** A refreshed source copy must preserve the
   original filename and match the legacy bytes by real SHA-256. The legacy
   path remains recorded as `migration_from`; copying does not refresh source
   validity.
3. **Legacy knowledge is evidence when necessary.** When no independent source
   exists, the old KB Markdown becomes a registered
   `legacy_knowledge_artifact` source. It must not be relabelled as an original
   external source.
4. **No in-asset mixed layout.** Do not add the new three zones beside active
   `source/` and `kb/` in the same asset because the validator intentionally
   rejects mixed layouts.
5. **Shadow first, current later.** Build each refreshed candidate as a distinct
   sibling asset, keep it `review` and out of default retrieval, validate it,
   then perform a separately authorized current-selection cutover.
6. **Stable meaning, reviewed identity.** Existing metadata `id` is an asset ID,
   not automatically a per-document `knowledge_id`. New stable knowledge IDs
   are assigned only after scope and topic review; they are never guessed in
   bulk.
7. **One current version.** Every `knowledge_id` has exactly one current row in
   `KNOWLEDGE_INDEX.md` and `VERSION_INDEX.md`; old KB files remain linked as
   historical artifacts or explicit superseded versions.
8. **No false verification.** `last_verified_at` stays `null` unless the owner
   actually rechecks both source and present applicability. Mechanical
   migration sets no new validity claim.
9. **Projection is downstream.** Source landing and owner review complete before
   vector rebind. A path move or content rewrite makes the old manifest stale;
   it never authorizes automatic reingestion.
10. **No broad cleanup.** Cache, temp, archive, duplicate, or legacy disposition
    is handled only by its own exact plan and authorization.

## Legacy-To-New Mapping

| Legacy surface | Refreshed destination | Rule |
|---|---|---|
| `source/<file>` | `00_知识源文件_SOURCE/SRC-<batch>/<same filename>` | Copy exact bytes; preserve basename; compute source ID and SHA-256. |
| `kb/<file>.md` | `10_知识文档_KB/<topic>__YYYYMMDD.md` | Preserve supported meaning, add standard frontmatter/body, source locators, gaps, and usage boundary. |
| `kb/<non-md>` | SOURCE or governance disposition | Never place in the new KB zone; classify before moving or converting. |
| `metadata.yml` | Markdown frontmatter + `GOVERNANCE.md` + four indexes | Map only evidenced values; unknown values remain `null` or `待补充`. |
| `governance.md` | `20_治理索引_GOVERNANCE/GOVERNANCE.md` | Preserve current boundary, then add migration lineage and review receipt. |
| `README.md` | Refreshed `README.md` | Describe scope, audience, zones, current status, and retrieval entry. |
| Legacy KB with no source | SOURCE as `legacy_knowledge_artifact` plus new KB | Do not invent an original source. |
| Vector publish copy | Derived projection only | Rebuild after accepted source cutover; never copy it back as knowledge authority. |

The refreshed `GOVERNANCE.md` additionally records:

- legacy asset path and pre-migration tree hash;
- source-copy byte parity;
- knowledge-document mapping and review disposition;
- unsupported, unreadable, or omitted material;
- hard-coded consumer paths found during dependency inspection;
- whether vector projection is `not_requested`, `projection_pending`, or
  separately verified;
- source owner, reviewer, review date, and unresolved conflicts.

## Complexity Classification

The current heuristic inventory produces three planning classes. This is a
batching aid, not a quality or authority rating.

| Class | Count | Definition | Migration treatment |
|---|---:|---|---|
| A — simple | 46 | Includes 38 strict 1-source/1-KB assets plus 8 bounded 1:2, 2:1, or 2:2 cases without known sidecar/relationship exceptions | Migrate in batches of at most 5 assets after pilot acceptance. |
| B — standard | 8 | Multiple sources or 4–10 KB documents, but bounded ownership and references | One asset per work unit; owner checks document splitting and IDs. |
| C — exception | 37 | Missing independent SOURCE/KB, shared/cross-asset source, non-Markdown KB content, sidecar systems, large corpus, or complex relationships | Separate design decision and exact migration packet; no bulk apply. |

Class B assets currently include:

- `02_SOP/client-materials-intake`
- `06_RESEARCH/building-second-brain-methodology`
- `06_RESEARCH/business-format-and-value-chain-boundary`
- `06_RESEARCH/lijigang-prompt-system`
- `06_RESEARCH/paishu-business-methodology`
- `06_RESEARCH/waic-2026-ai-industry-trends`
- `09_RAG_MATERIALS/paishu-2026-ai-content-topic-library`
- `10_GOVERNANCE/knowledge-base-architecture`

## Exception Workstreams

### E1 — Shared-source `ai-self-media` family

The parent `09_RAG_MATERIALS/ai-self-media` owns 94 source files and no KB
documents, while eight child assets own KB documents without independent source
folders. Treat the family as one composite migration design:

- preserve the parent source corpus once;
- assign source IDs once;
- create multiple knowledge documents under one refreshed asset or define an
  explicitly supported shared-source contract before migration;
- do not duplicate 94 sources into eight child assets without a reviewed reason;
- do not claim each child has an independent original source.

The separate `09_RAG_MATERIALS/aigc-visual-production` asset also lacks an
independent source folder and requires source-provenance review.

### E2 — Assets without formal KB output

These are not automatically upgraded into active knowledge:

- `00_INBOX/ai-export-20260727`
- `06_RESEARCH/xiaohongshu-content-operations-timeliness-review`
- `09_RAG_MATERIALS/ai-self-media`
- `10_GOVERNANCE/paishu-content-execution-standards`

Each needs one disposition: `intake_only`, `source_only`, `generate_review_kb`,
`merge_into_existing_current_knowledge`, or `reject`. Creating knowledge from
them requires content-owner review, not a mechanical migration.

### E3 — Non-Markdown content currently under KB

- `02_SOP/ecommerce-six-blades/kb/LICENSE`
- `09_RAG_MATERIALS/ai-content-engineering-course/kb/evidence-register.yml`

The LICENSE is rights/provenance evidence, not formal knowledge. The YAML
register is machine governance data, not formal knowledge. Preserve each as
source/governance evidence and generate Markdown navigation only where useful;
do not disguise either file by changing its extension.

### E4 — Large health corpus

`06_RESEARCH/health-industry-reports-2026` contains 559 KB Markdown files and 20
source files. It receives its own migration program:

- build a deterministic per-document inventory;
- decide whether one asset contains 559 stable knowledge IDs or whether reviewed
  domain sub-assets are required;
- sample every source type and category before batch conversion;
- preserve existing attribution and conversion ledgers;
- validate counts, hashes, source locators, status, and no omissions;
- never infer 559 current-validity decisions from filenames or old conversion
  status.

### E5 — Cross-asset provenance

The following currently reference evidence outside their own asset boundary:

- `06_RESEARCH/zk-skills-methods-20260809`
- `10_GOVERNANCE/zk-skills-intake-20260809`

Freeze the shared evidence graph first. Either create one evidence-owning asset
with typed relationships or copy exact sources with explicit duplicate-source
IDs. Do not break relative references silently.

### E6 — Sidecar carriers and embedded tools

Six assets include directories outside the legacy `source/`/`kb/` pair:

- `00_INBOX/ai-export-20260727`: `indexes/`, `review/`
- `02_SOP/client-materials-intake`: `data/`
- `06_RESEARCH/business-format-and-value-chain-boundary`: `skill-source/`
- `06_RESEARCH/business-format-strategy-workbench`:
  `cases/`, `governance/`, `scripts/`, `skill-source/`
- `06_RESEARCH/health-industry-reports-2026`: `tmp/`
- `09_RAG_MATERIALS/ai-self-media`: child asset directories

Classify sidecars before migration:

- original or reviewed evidence -> SOURCE;
- current knowledge -> KB Markdown;
- governance/index -> GOVERNANCE Markdown;
- rebuildable database/vector/cache -> derived system outside source authority;
- Skill or executable code -> its owning capability path, not the knowledge KB;
- temporary residue -> report only, then use a separate Cleaner workflow if
  disposition is authorized.

### E7 — Knowledge files cited as their own source

Several ecommerce and governance assets list both `source/...` and `kb/...` in
legacy `source_ref`. During refresh, split these relations:

- original evidence remains `source_ids`;
- other knowledge becomes `related_ids`, `supersedes`, or a typed knowledge
  relationship;
- a KB file must not become evidence for itself merely because legacy metadata
  lists it in `source_ref`.

## Phased Execution Plan

### Phase 0 — Freeze The Migration Ledger

**Tasks**

1. Generate one read-only ledger row for each of the 91 assets.
2. Record asset path, category, metadata ID, status, access tier, source/KB
   counts, tree hash, individual source hashes, KB hashes, source references,
   vector-manifest records, external consumers, and exception flags.
3. Propose `jd_area`, `jd_category`, `jd_entry`, `genre`, stable
   `knowledge_id`/`record_id`, and typed relationships; ambiguous mappings stay
   `manual_review`.
4. Assign Class A/B/C and a stable migration batch ID.

**Acceptance**

- exactly 91 unique legacy asset paths;
- every current vector source asset maps to a ledger row;
- reverse asset-to-manifest coverage is reported separately and any omission
  remains an open disposition rather than being hidden by the 91-row count;
- 260 source files and 765 KB files are accounted for;
- no source or KB byte is changed;
- ambiguous ownership, source dates, IDs, and applicability remain explicitly
  unresolved.
- no existing `01_FAQ`–`10_GOVERNANCE` number or vector publish sequence is
  automatically mapped to the same-looking JD number.

**Verification**

- rerun the read-only governance audit;
- recompute inventory counts;
- compare the ledger digest with the frozen batch prestate.

**Dependencies:** none.  
**Authorization:** A1 read-only only.

### Phase 1 — Build And Test The Migration Mechanism

**Tasks**

1. Add a read-only planner that produces candidate mappings without writing the
   knowledge root.
2. Add a candidate builder that writes only to an approved external temporary
   directory.
3. Extend focused tests for legacy-source copying, hash parity, no-source
   fallback, multi-document indexes, filename/version rules, cross-asset
   rejection, non-Markdown KB rejection, and stale-review handling.
4. Define the current-selection metadata contract below. It preserves legacy
   assets, but excludes a selected legacy/replacement pair from default current
   retrieval only after an accepted cutover.

#### Current-Selection Metadata Contract

This is a prospective root-governance contract, not a candidate artifact or a
vector manifest. Its sole canonical location is
`knowledge-retrieval/20_治理索引_GOVERNANCE/CURRENT_SELECTION.md`. That file is
created or changed only inside a future approved landing/current-selection
cutover transaction; it is not created by Phase 1 planning, the candidate
builder, candidate validation, or owner review alone.

**Schema and required fields**

`CURRENT_SELECTION.md` starts with a YAML frontmatter record using
`schema_version: paishu/knowledge-current-selection-v1`. Its required root
fields are `selection_id`, `state`, `registered_root`, `scope_mode`,
`batch_id`, `plan_digest`, `authorization_class`, `authorization_id`,
`authorization_scope_digest`, `legacy_pre_hashes_digest`,
`landing_target_hashes_digest`, `owner_acceptance_refs`, `created_at`,
`activated_at`, `updated_at`, and `projection_status`. `registered_root` must
equal `knowledge-retrieval`; `authorization_class` must equal `A2`; and
`scope_mode` is either `replacement_only` for a bounded batch or `full_corpus`
for an explicitly approved corpus-wide selection.

The body contains one Markdown table row per selected legacy/replacement pair:

```text
selection_key | state | legacy_asset_path | legacy_tree_sha256 |
replacement_asset_path | replacement_tree_sha256 | current_knowledge_ids |
current_document_paths | legacy_disposition | default_retrieval |
owner_acceptance_ref | cutover_batch_id
```

`selection_key` is stable for that pair; `legacy_disposition` is exactly
`retained_historical_evidence`; and `default_retrieval` is `include_replacement`
only for an active row. Every listed path is root-relative, every digest uses
the real bytes, and every selected `knowledge_id` maps to exactly one current
document in the replacement asset's `KNOWLEDGE_INDEX.md` and
`VERSION_INDEX.md`. The file may not use a filename date, a candidate ID, a
vector record, or a legacy metadata `id` as a substitute for these bindings.

**State machine and consumer semantics**

The transaction state is
`not_authorized -> prepared -> cutover_pending_validation -> active`, with
`prepared -> rejected` or `cutover_pending_validation -> rejected` on failed
review or validation. `active -> superseded` occurs only through a later
approved replacement transaction. `not_authorized` means the file is absent
from the registered root and the existing legacy selection remains unchanged;
`prepared` is a frozen external transaction payload, not a registered-root
write. `cutover_pending_validation` may exist only within the A2 transaction
and is never consumable. Only an `active` file with `active` rows is
authoritative for default retrieval.

For a default local retrieval, consumers first load the one active selection
file whose `registered_root`, batch bindings, and row hashes validate. For a
listed `selection_key`, they include only the row's `current_document_paths`
and exclude that pair's legacy KB/source paths and derived duplicates. A key
absent from a `replacement_only` file continues under the pre-existing legacy
default-retrieval policy; it is not silently disabled. A `full_corpus` file
must list every in-scope key, and an absent in-scope key is blocked rather than
implicitly inherited. A hash, schema,
authorization, owner-acceptance, or index-currentness failure blocks the
affected selected key rather than falling back to stale legacy content. Vector
or provider retrieval consumes no new selection merely because this file is
active: it remains a separate authorized projection/readback path.

**A2 cutover binding, retention, and candidate boundary**

Activation requires one exact A2 authorization bound to the file's
`selection_id`, `batch_id`, `plan_digest`, root-relative target paths,
`legacy_pre_hashes_digest`, `landing_target_hashes_digest`, and every row's
owner-acceptance reference. The transaction validates the replacement asset,
all four indexes, one-current-version rule, and retrieval comparison before it
writes an `active` selection. It must record legacy rows as
`retained_historical_evidence`; registered legacy originals and their source
evidence are never deleted by selection or cutover.

Phase 1 candidates generate neither this file nor any effective row. Their
`current_selection=not_authorized` value is therefore a precondition label for
the first state above: it says that no A2-bound registered-corpus selection
exists, not that an isolated candidate is current. Candidate-local
`is_current=true` remains local version-index mechanics only and has no
default-retrieval or cutover effect.

**Acceptance**

- candidates pass the existing Markdown-first validator;
- the mechanism never mutates a registered source in planning/dry-run mode;
- identical inputs produce identical candidate mappings;
- the contract specifies its canonical location, schema, states, default
  retrieval consumer behavior, A2 bindings, legacy retention, and the
  candidate `not_authorized` precondition without creating a selection file;
- no vector, provider, Live, Current, or cleanup call exists in the builder.

**Dependencies:** Phase 0.  
**Authorization:** project tooling edits require a separately reviewed exact
target set; no asset migration is implied.

### Phase 2 — Three-Asset Graduated Pilot

Proposed pilot:

- `02_SOP/agent-system-prompt-intake-sop`
- `02_SOP/ai-project-proposal-review-sop`
- `01_FAQ/ecommerce-operations-faq`

The first asset tests a simple 1-source/1-KB `review` migration. The second
tests a 2-source/2-KB mapping. The third tests an `active` default-retrieval
asset and the legacy pattern where metadata cites both source and KB paths. The
active asset may complete source landing without vector authorization, but it
cannot complete current retrieval cutover or be reported fully synchronized
until the separately authorized vector/readback checks pass.

**Per-asset tasks**

1. Freeze exact pre-hashes and dependency references.
2. Build the new sibling candidate from copied source bytes and standardized
   Markdown.
3. Populate four indexes and migration lineage.
4. Run candidate validation and owner content review.
5. Keep the candidate `review` and non-current until the whole pilot passes.
6. Perform one plan-bound current-selection cutover; legacy evidence stays
   preserved and explicitly non-current.

**Acceptance**

- 100% source-copy hash parity;
- all current knowledge statements have source IDs and locators;
- no invented `source_date`, `last_verified_at`, owner, scope, or status;
- one current version per knowledge ID;
- old and new retrieval results are compared on at least three questions per
  asset, with missing/conflicting answers documented;
- current governance audit remains green after the approved cutover.

**Dependencies:** Phases 0–1 and user approval of the exact three-asset apply.  
**Authorization:** A2 because the current-selection state and published source
paths change. Vector reingestion is still excluded.

### Phase 3 — Remaining Class A Assets

**Tasks**

- migrate the remaining 43 Class A assets in batches of at most five, beginning
  with the strict 1-source/1-KB group and then the bounded 1:N/N:1/N:N cases;
- keep a single foreground ledger and batch digest;
- checkpoint after every batch; do not inherit approval after source or target
  drift.

**Acceptance per batch**

- exact batch count and paths match the approved ledger;
- source/KB/index/document counts reconcile;
- focused validation and owner sample review pass;
- no unresolved item is promoted from `review` to `active` automatically;
- legacy assets remain preserved and non-current only after accepted cutover.

**Dependencies:** accepted Phase 2.  
**Authorization:** one exact A2 approval per frozen batch, unless the user
approves a larger unchanged batch plan and all bindings remain stable.

### Phase 4 — Class B Assets

Process the eight named Class B assets one at a time. Each work unit resolves
document boundaries, multiple sources, knowledge IDs, version relations, and
source locators before candidate generation.

**Acceptance**

- every legacy KB document has an explicit destination/disposition;
- no many-to-one merge loses unique content;
- no one-to-many split duplicates facts without relationship/index updates;
- owner review covers scope, terminology, and applicability, not only format.

**Dependencies:** Phase 2 mechanism accepted; Phase 3 may continue only when it
does not share source/dependency sets.  
**Authorization:** exact per-asset A2 apply.

### Phase 5 — Class C Exception Programs

Execute E1–E7 as separate plans. The health corpus, `ai-self-media` family,
cross-asset ZK provenance, missing-KB assets, non-Markdown KB records, and
sidecar systems must not share a generic migration approval.

**Acceptance**

- each exception has a reviewed architecture decision;
- every source and old KB path has a final mapping or explicit non-migration
  disposition;
- shared-source and derived-system ownership is unambiguous;
- no exception is hidden by a broad allowlist.

**Dependencies:** accepted pilot and relevant owner decisions.  
**Authorization:** new exact plan for every exception program.

### Phase 6 — Current Retrieval And Optional Vector Rebind

**Current-source tasks**

1. Regenerate current knowledge/source/version/tag navigation from accepted
   refreshed assets.
2. Mark legacy assets as historical evidence in the migration ledger without
   deleting their registered original sources.
3. Update only verified hard-coded consumers and source references.
4. Run local source-backed retrieval comparisons.

**Optional projection tasks**

1. Freeze the old 91-record manifest and database state.
2. Build a new publish manifest from accepted current Markdown only.
3. Obtain separate provider/vector authorization.
4. Ingest, verify source/database parity, disable superseded derived documents,
   and run source readback searches.

**Acceptance**

- current indexes resolve only one current knowledge version;
- no default result comes from WORKSPACE, ARCHIVE, EXPORT, INBOX, legacy KB,
  source evidence, or stale vector copies;
- local source acceptance can pass when vector status remains
  `projection_pending`;
- a vector claim requires current health, exact manifest parity, and source
  readback evidence.

**Dependencies:** all in-scope asset waves accepted.  
**Authorization:** local current-selection and path rewrites are A2; provider
reingestion is a separate A2 plus platform/provider permission.

### Phase 7 — Closeout

**Tasks**

- refresh project docs, migration ledger, evidence invalidations, and current
  operating statement;
- run the knowledge, project-memory, and focused migration validators;
- stage the standard mutation-authority-false post-delivery memory proposal;
- report residue only; route any cleanup request to Cleaner.

**Acceptance**

- plan scope, applied batches, excluded assets, unresolved review items, and
  projection status are reported separately;
- no unperformed migration, source verification, vector sync, or cleanup is
  described as complete.

## Dependency Graph

```text
current 91-asset inventory
        |
        v
frozen migration ledger + hashes + dependency map
        |
        v
candidate builder and focused tests
        |
        v
three-asset pilot ---> owner content acceptance
        |
        +----> Class A batches
        |
        +----> Class B per-asset work
        |
        +----> E1-E7 exception programs
                         |
                         v
              current-index cutover
                         |
                         v
              optional vector rebind
                         |
                         v
                     closeout
```

Writes to the same registered knowledge root are sequential. Read-only
inventory or independent content review may run in parallel after the batch
contract is frozen, but one asset has one primary migration owner and one
acceptance decision.

## Global Acceptance Criteria

The refresh is complete only when:

- all 91 legacy assets have one explicit disposition;
- all 260 source files are preserved or deliberately excluded with owner
  evidence; no registered original is silently deleted;
- all 765 legacy KB files have a destination, relationship, or explicit
  non-migration decision;
- every accepted current knowledge document is UTF-8 Markdown and passes the
  standard template/schema;
- every accepted asset has all four indexes and exactly one current version per
  knowledge ID;
- source IDs, paths, hashes, locators, statuses, access tiers, dates, and review
  states reconcile;
- the 2 non-Markdown KB files have governance/source dispositions and are absent
  from current KB zones;
- source-only, intake-only, shared-source, large-corpus, and sidecar-system
  exceptions are not falsely counted as ordinary migrations;
- current local retrieval excludes legacy/derived duplicates;
- projection state is honestly `not_requested`, `projection_pending`, or
  separately verified;
- no Portable, Live, Current, cleanup, or package claim is inferred from the
  knowledge refresh.

## Stop Conditions

Stop the affected batch before mutation when any of these occurs:

- source/tree pre-hash drift;
- a source path is missing, a symlink escapes the root, or a hash cannot be
  computed;
- source ownership, access tier, or reuse permission is unresolved;
- the same topic receives competing knowledge IDs;
- a legacy KB document has no reviewed destination;
- an external consumer or vector record would break and is not in the frozen
  plan;
- extraction/OCR is partial but the candidate claims completeness;
- a content conflict is silently merged;
- `last_verified_at` would be refreshed without owner verification;
- the candidate needs deletion, provider access, Live sync, Current rebuild, or
  another action outside the approved batch.

## Next Authorization Boundary

Phases 0 and 1 are complete and the bounded Phase 2 landing is complete. The
three assets are formal review assets but are not current retrieval
replacements. The next safe boundary is owner content/applicability review,
three-question-per-asset retrieval comparison, and a separately exact A2
current-selection transaction under the contract above.

The eight manifest-unmapped legacy assets still require explicit
`intentional_exemption`, `projection_pending`, or another reviewed disposition.
Provider/vector writes remain a separate A2 action with platform/provider
permission.

<!-- PAISHU_META updated_at=2026-09-17T22:16:41+08:00 last_verified_at=2026-09-17T21:20:00+08:00 authority_scope=project source_hash=sha256:df5d730f8d25501f6bc2b5cfe9a831d6f56256ef2230ff0fd5a4d49fc6f067f4 freshness_status=current supersedes=none superseded_by=none -->

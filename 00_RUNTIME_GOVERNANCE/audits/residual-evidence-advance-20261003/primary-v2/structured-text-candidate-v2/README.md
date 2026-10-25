# Structured Text Pipeline v3 review candidate

This is an independent seven-file candidate, not a promoted or installed Skill.
All code and synthetic specifications are unexecuted. Copyright (c) 2026 PAISHU
and MIT apply only to these newly authored contributions; see NOTICE.md.

## API and bounded input

The standard-library parser accepts explicit source text, a source locator,
a declared schema, a stable/semi-stable/free-form mode, and optionally exact
nonoverlapping source spans. It never reads files or sends requests. Limits
are 250,000 source characters, 1,000 records and 100 declared schema fields.
Offsets are half-open Python Unicode character positions, not byte offsets.
Records use one lowercase `field: value` per line and a `---` delimiter.
Lists and numeric/boolean values use JSON; string/date values use literal text.
Full-width colons, tabs, NBSP and CRLF have exact original offset maps. Other
noise is flagged instead of repaired silently. Generic schemas remain supported.

`run_pipeline(text, source_ref, schema=None, mode="stable", spans=None)`
returns candidate envelopes plus quality metrics and unexecuted fallback
requests. No LLM/model fallback is executed. Ten samples are recommended;
fewer samples are explicitly reported. Flagged count measures syntax/trace
issues, not false claims. All candidates require Owner review even when their
extraction confidence is 1.0.

`to_flat_knowledge_unit(envelope)` returns either pending with no unit or a
structurally complete flat unit candidate. The envelope schema is
`structured-parse-candidate-v1`; its target is `knowledge-unit-v2`.
The adapter uses `paishu/knowledge-unit-v2` only for its flat output with metadata
and type-specific content at the same level. It never wraps a nested `data`
object and labels that wrapper as a Knowledge OS unit. Category, last_reviewed
and judgment evidence_refs must come from the source fields with provenance.
Missing values stay pending. Optional effective dates and stable relationships
stay absent unless explicitly provided; approvals are never synthesized.

The adapter rechecks raw source spans, decoded values, required fields and
real enums. It is pure and copies mutable structures. Source authenticity,
semantic support, rights, access permissions and review authority are separate
checks. Source text embedded in the envelope is the caller's bounded evidence;
a self-consistent fabricated envelope is not an authenticated source receipt.
Both pending output and complete flat unit candidates retain authoritative=false,
ingestion_ready=false and review_required=true. A source-declared active status
is preserved but creates no acceptance or ingestion grant.

## Six-interface semantic comparison

1. metadata-schema.md: category remains mandatory; metadata and content are
   peers; real status and access enums replace retired/restricted.
2. knowledge-os-2-contract.md: source-backed common and type-specific fields,
   evidence_refs, review date and approval boundary are preserved. Optional
   effective dates/relationships are not inferred. All output remains review.
3. knowledge_os.py: retrieval verification checks traceability/governance rather
   than truth; the candidate makes no truth or retrieval-ready claim.
4. ingestion.py: source metadata uses draft/review/active/deprecated and
   public/internal/confidential and consumes last_reviewed. This adapter does
   not call iter_knowledge_documents or create SourceDocument instances.
5. validate_knowledge_os_2.py: its parser version v2.0 pin conflicts with future
   v3 promotion. That script must be a separate future approved mutation target;
   the candidate does not spoof v2 markers or claim source-validator acceptance.
6. validate_markdown_first_knowledge_assets.py: the Markdown-first document
   schema, source IDs/hashes, SOURCE/KB/GOV zones and four indexes are distinct
   landing requirements. This parser does not create or validate those assets.

The old staged candidate's explicit false implicit-invocation policy is removed;
the original default policy is preserved by omitting a policies override.
No frontmatter/catalog/discovery claim establishes a fresh Host behavior check.

## Frozen synthetic matrix — not_run

| Test method | Frozen expected behavior |
|---|---|
| test_fact_flat_shape | Envelope identity; flat metadata/content; all three safety flags |
| test_judgment | Source evidence_refs and source confidence retained |
| test_action | Explicit approval boundary retained |
| test_mixed | All declared type requirements satisfied |
| test_missing_source_backed_fields_pending | Category/review date/owner/status gaps stay pending |
| test_real_status_and_access_enums | All 12 real combinations supported; retired/restricted rejected |
| test_dates_and_no_backfill | Invalid/reversed dates reject; nullable optional date preserved; no inferred fields |
| test_no_approval_inference | Action without approval stays pending |
| test_relations_require_source_and_review | Unsupported relation pending; explicit relation still review; empty list preserved |
| test_ocr_crlf_exact_character_provenance | Original source values match offsets after normalization |
| test_duplicate_ids_and_labels | Both duplicate-ID records and duplicate labels flagged |
| test_unknown_malformed_and_free_form | Unsupported input flagged; fallback count remains zero executed |
| test_invalid_and_overlapping_spans | Invalid, boolean and overlapping spans refused |
| test_adapter_is_pure_and_checks_trace | Input immutable; forged values/spans pending |
| test_generic_and_resource_limits | Generic extraction preserved; no KU claim; limits/schema enforced |

Matrix status is not_run, not_passed. It is synthetic, not a real-corpus or fresh
Host acceptance result. The tests import candidate code only when eventually
executed; neither tests nor parser were imported during authoring.

## Future acceptance boundaries

Primary must review final source/calling paths and decide whether to authorize
candidate code execution. Future execution may use `PYTHONDONTWRITEBYTECODE=1`
with `python3 -B -m unittest discover -s tests`, only after review. Passing tests
would not approve promotion, installation, Source/Live synchronization, Current,
Queue or memory writes, network/provider activity, knowledge ingestion or rights.
No durable report outside these exact seven files is part of this stage.

<!-- PAISHU_META created_at=2026-10-03T05:14:47+00:00 updated_at=2026-10-03T05:14:47+00:00 last_verified_at=null authority_scope=project-review-candidate source_hash=sha256:8f2e0492c27e781df209d4268fbdf69f18852999c6e1d72891b652f29b5801d0 freshness_status=intake-candidate supersedes=none superseded_by=none -->

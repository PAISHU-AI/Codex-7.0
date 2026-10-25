# Structured Text Pipeline v3

Copyright (c) 2026 PAISHU and MIT apply only to the seven independently authored
contribution files named by this package; see NOTICE.md. A prospective licence
and an artifact location do not establish installation, promotion or release.

## API and bounded input

The standard-library parser accepts explicit source text, one nonempty scalar string source locator,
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
5. validate_knowledge_os_2.py: v3.0 requires exact frontmatter version matching
   and a genuine package-context core import. Any validator change is separately
   approved; a marker or a candidate result does not prove Source acceptance.
6. validate_markdown_first_knowledge_assets.py: the Markdown-first document
   schema, source IDs/hashes, SOURCE/KB/GOV zones and four indexes are distinct
   landing requirements. This parser does not create or validate those assets.

The original default implicit-invocation policy is preserved by omitting a
policies override.
No frontmatter/catalog/discovery claim establishes a fresh Host behavior check.

## Synthetic verification matrix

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

All fifteen methods passed in the predecessor hash-bound isolated review.
Its receipt does not validate changed files; verification for the final bytes
is recorded separately. The matrix is synthetic and does not prove real-corpus
or fresh Host acceptance. The parser retains its review-candidate data version
3.0.0-candidate and always emits non-authoritative extraction candidates.

## Acceptance boundaries

Run the synthetic tests with bytecode writes disabled after reviewing changed
source and calling paths. Passing tests do not approve promotion, installation,
Source/Live synchronization, Current, Queue or memory writes, network/provider
activity, knowledge ingestion or historical rights. External acceptance receipts
are evidence and do not become part of this seven-file licence payload.

Only one scalar source_ref is supported. Current service truthiness and metadata
pass-through permit that value; this is not a multi-source list API or direct
SourceDocument ingestion. Source authentication, source_uri/source_ids and
governed Markdown landing remain separate requirements.

<!-- source_hash below identifies the frozen predecessor provenance input; current bytes are bound by the external final7 hash manifest. -->
<!-- PAISHU_META created_at=2026-10-03T05:14:47+00:00 updated_at=2026-10-03T06:25:23.595980+00:00 last_verified_at=2026-10-03T06:25:23.595980+00:00 authority_scope=project-review source_hash=sha256:f9ff9375e9721ddedaa42da0373507a7a2730c121d7e0c27890b4fad5f949bed freshness_status=current supersedes=none superseded_by=none -->

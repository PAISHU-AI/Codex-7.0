---
name: structured-text-pipeline
description: "Plan and build source-traceable extraction for repeating records, forms, assessments, receipts, tables, logs, semi-structured exports, and fact/judgment/action knowledge units. Choose a deterministic parser, an explicitly reviewed hybrid path, or schema-guided free-text extraction according to actual source regularity."
metadata:
  version: "3.0.0-candidate"
  author: "PAISHU"
---

# Structured Text Pipeline

This staged candidate belongs to the single PAISHU Source Route.
It does not install itself, ingest knowledge, publish vectors, or authorize
provider execution. Its technical name remains structured-text-pipeline.

## Establish the extraction contract

Obtain the source, its explicit reference, the required output schema,
the record boundaries, and the intended downstream validator.
Examine at least ten representative records when ten are available.
When fewer exist, report the actual sample count and the sampling limit.

Identify repeated cues such as labels, numbers, headings, row columns,
timestamps, option markers, separators, and totals. Choose one path:

- Stable layout: apply a deterministic adapter to all records.
- Semi-stable layout: apply the adapter, retain confidence reasons, and
  separate uncertain candidates from structurally valid extraction.
- Free text: prepare schema-guided extraction for the smallest resolvable
  source chunks. An LLM call needs separately available and authorized
  provider capability. This package does not perform that call.

Define fields and validation rules before extraction. Specify required
values, primitive types, enums, identifier rules, date representation,
length or coverage limits, and type-specific requirements. Currency needs
an explicit currency field or a format-specific rule; do not infer it.

## Traceable stages

1. Normalize only declared characters and keep a per-character original
   offset map. Preserve the unmodified source for comparison.
2. Extract with an adapter for the actual source format.
3. Validate fields, values, dates, identifiers, spans, and supported links.
4. Score extraction with readable reasons and an explicit review flag.
5. Prepare fallback requests only for resolvable flagged chunks.
6. Validate any later fallback result against the same schema and source.
7. Audit accepted and rejected candidates, actual fallback executions,
   pending fallback requests, and examples of failure.

The bundled adapter handles one `key: value` field per line and `---`
separators. Lists use JSON arrays. Other source shapes require adapters
with their own fixtures; the example adapter is not universal.

Character spans are zero-based, half-open offsets in the decoded source.
Each extracted field retains its original value slice, original span,
normalized value text, and parsed value. Normalization changes produce
review signals; an offset map does not prove semantic equivalence.

## Knowledge-unit contract

Select the `knowledge-unit-v2` schema profile for
`paishu/knowledge-unit-v2` candidates. Require source-established id, title,
knowledge_types, owner, status, and access_tier. The source reference and
source span are attached from the explicit extraction input.

Knowledge labels are independent and may be combined:

- fact: preserve the claim and its stated evidence.
- judgment: preserve rationale, evidence, uncertainty, and alternatives.
- action: preserve preconditions, steps, stop conditions, responsible owner,
  and the human approval boundary as stated in the source.

A mixed unit must satisfy every selected label's requirements.
Missing fields make the unit a rejected candidate; do not quietly discard
a label to make it pass.

Effective dates are optional when unknown. Validate calendar dates and
ordering when supplied. Do not generate an original date, an effective
date, a related identifier, policy power, or approval.
Relations require explicit source text and resolvable accepted target IDs.
A structural relation check still requires semantic review.

`accepted` means the extraction passed this parser's structural checks.
It does not mean the record is authoritative, approved, active in a
knowledge base, or permitted for publication. All returned units carry
`authoritative: false`.

## Review and fallback

Report confidence with its reasons. Label drift, controlled whitespace
normalization, short or long records, or limited source coverage may lower
confidence. Missing fields, invalid values, repeated IDs, unresolvable spans,
and unsupported relations reject the candidate.

Low-confidence units remain review material and never become authoritative
records automatically. The bundled pipeline does not execute fallback.
`fallback_count` and `fallback_actual` are therefore zero.
`fallback_pending` counts source-resolvable requests awaiting an authorized
extraction or human review. Unresolvable spans cannot be sent as requests.

A separately authorized LLM adapter must receive the exact schema and only
the relevant source chunk. Require structured output when the consumer needs
it; retain the original reference and spans; reject unsupported additions.
Its results must pass the same field, source-value, date, relationship,
duplicate-ID, and knowledge-type validation gates.
Count actual attempts and actual executions separately from pending work.

## Evidence and exit conditions

Use the bounded fixtures and commands in README.md after the staged files
have been materialized, hash-frozen, and independently reviewed.
Check ten clean records, all knowledge labels and a mixed unit, missing
fields, invalid dates, repeated IDs, span failures, unsupported relations,
normalization, OCR ambiguity, enums, primitive types, deterministic replay,
and `total = accepted + rejected`.

Return actual results and pending work separately. Never fabricate test
output, extraction accuracy, model use, fallback counts, or rights status.
Stop on missing source, unspecified schema, invalid bounds, or an unavailable
required adapter and return the concrete missing input.

A downstream knowledge-unit validator and knowledge-base owner must accept
these source-material candidates before governed landing. This Skill has no
knowledge-ingestion, vector-write, memory-write, cleanup, Live, or Current
authority.

<!-- PAISHU_META updated_at=2026-10-03 last_verified_at=not_run authority_scope=staged-candidate source_hash=unknown freshness_status=intake-candidate supersedes=none superseded_by=none -->

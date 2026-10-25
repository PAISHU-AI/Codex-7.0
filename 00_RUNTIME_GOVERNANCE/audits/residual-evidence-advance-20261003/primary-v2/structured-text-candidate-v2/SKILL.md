---
name: structured-text-pipeline
description: Design and review deterministic-first extraction for repeated text formats, including source-traceable fact, judgment and action candidates for PAISHU Knowledge OS 2.0. Use for bounded parsing, typed schemas, source spans, confidence reasons and flagged fallback planning.
metadata:
  version: v3.0
  author: PAISHU
  authority_scope: project-review-candidate
  freshness_status: intake-candidate
---

# Structured Text Pipeline

This staged v3 candidate is unexecuted and unpromoted. Its single active Skill
route, if separately promoted, remains PAISHU Source Route. Follow the selected
Owner and actual task authority before parsing. A matching intent may select
this Skill through the existing Host gates; do not add an implicit-policy
restriction or a new route.

## Bounded workflow

1. Identify the exact source, target schema and downstream Owner. Examine ten
   representative chunks when available; report smaller sample coverage.
2. Classify the format as stable, semi-stable or free-form. Repeating anchors
   use deterministic parsing; ambiguous fragments become review requests.
3. Keep normalization, parsing, validation, scoring, fallback planning and
   downstream adaptation separate. Preserve original Python character offsets.
4. Define field types and required fields before extraction. Do not infer
   absent dates, relations, ownership, policy authority or approval.
5. Return all candidates, structural issues, confidence reasons, traceability,
   and measurable fallback counts. Syntax completeness is never factual truth.
6. Submit flagged records to the Owner. If an LLM is separately authorized,
   send only its bounded source chunk, preserve provenance and validate the
   repaired result using the same schema. This parser calls no model/provider.

## Candidate contract

`scripts/parser.py` emits envelopes with schema `structured-parse-candidate-v1`.
The knowledge profile uses `target_schema: knowledge-unit-v2`. Extracted fields
and field provenance are separate envelope members; the envelope is not a
`paishu/knowledge-unit-v2` unit. Every envelope has `authoritative: false`,
`ingestion_ready: false`, and `review_required: true`.

`to_flat_knowledge_unit(envelope)` is a pure adapter. It returns pending with
`unit: null` on missing, malformed, duplicate, unsupported or untraceable
fields. Only structurally complete extraction yields a flat `unit` candidate
whose metadata and type-specific content are peers under
`schema_version: paishu/knowledge-unit-v2`. The flat unit also carries all three
safety flags. Completeness does not establish source authenticity, factual
correctness, owner approval, access authorization, or ingestion eligibility.

Common source-backed fields are id, title, category, owner, status,
access_tier, knowledge_types and last_reviewed. Status is exactly draft,
review, active or deprecated; access is public, internal or confidential.
Source_ref is a caller-supplied explicit locator; source_span and field traces
are offsets into the actual input. Missing review dates remain pending.
Effective dates, related_ids and supersedes are optional and never backfilled.
An explicitly empty relation list remains empty. Listed relationships require
source relation_evidence and still need semantic review.

Fact candidates require statement. Judgment candidates require rationale,
evidence_refs, uncertainty, alternatives and source-declared confidence.
Action candidates require preconditions, steps, stop_conditions and explicit
human_approval. Requiring that boundary for every action is conservative;
the parser does not guess whether an action changes external state.
Mixed units must satisfy each declared type. Extraction confidence is an
envelope quality signal; it never replaces a judgment's source confidence.

## Interfaces and exclusions

The Knowledge OS service accepts flat governed metadata and flattens legacy
asset metadata for retrieval; this candidate performs no service ingestion.
The Markdown-first asset schema `paishu/markdown-knowledge-document-v1`, its
SOURCE/KB/GOV zones, registered hashes and four indexes are a separate carrier
contract. A flat unit is not a compliant landed Markdown asset.

The project Knowledge OS source validator currently pins parser version v2.0.
Future v3 promotion must include a separately authorized validator amendment.
Do not spoof its marker or run that write-capable import path as review proof.
No Canonical Portable, Live, Current, Queue, memory, provider or network write
belongs to this candidate. No code/test execution has occurred during staging.

## Acceptance specification

Review the seven files and frozen synthetic matrix in README.md. Later, after
explicit code review and execution authorization, run the tests with bytecode
writes disabled and validate representative source behavior. Fresh Host
semantic selection, rights review, promotion and runtime parity remain
separate acceptance steps. Do not infer their completion from passing tests.

<!-- PAISHU_META created_at=2026-10-03T05:14:47+00:00 updated_at=2026-10-03T05:14:47+00:00 last_verified_at=null authority_scope=project-review-candidate source_hash=sha256:8f2e0492c27e781df209d4268fbdf69f18852999c6e1d72891b652f29b5801d0 freshness_status=intake-candidate supersedes=none superseded_by=none -->

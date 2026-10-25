# Knowledge Refresh Machine Review Receipt Contract

## Result

- Status: `templates_complete_pending_reviewer`
- Review batches: `33/33`.
- Documents covered: `763/763`.
- Current decisions: `pending=763`.
- `accept_active` decisions ready: `0`.
- Validation errors: `0`.
- Mutation authority: `false`.
- Template manifest SHA-256:
  `sha256:64a33dc18129ca153525e3f3ff8601ac8bd20b7ad440058447ce4111a7fe1b61`.

## Frozen evidence per document

Every receipt template records:

- stable `knowledge_id` and governed document path;
- required knowledge-base owner `PAISHU`;
- expected document SHA-256;
- each global source key and expected source SHA-256;
- review priority and required diagnostic resolutions;
- source-date candidates, if any;
- decision, reviewer, review date, source verification, applicability
  verification, approved source date and notes.

Templates begin with `decision=pending`, false verification booleans and null
reviewer/date values. Filling a template does not itself mutate knowledge.

## Accepted decisions

Allowed decisions are:

- `pending`
- `keep_review`
- `accept_active`
- `deprecate`
- `request_source`

`accept_active` fails validation unless all of the following are true:

- reviewer is non-empty;
- `reviewed_at` is a real ISO date;
- source and present applicability are explicitly verified;
- an approved source date is a real ISO date;
- every required privacy, rights, quantitative-claim, same-title and
  pending-marker resolution is `true` or `not_required`;
- the current document and source hashes still match the frozen receipt.
- the governed document owner still equals the required owner `PAISHU`.

## Location

Machine templates:

`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/review-decision-templates/`

Validator:

`scripts/validate_markdown_first_review_receipts.py`

## Validation

- 105 focused migration, catalog, fidelity, diagnostics, readiness and receipt
  tests passed.
- All current templates validate with 763 pending decisions and zero active
  eligibility.
- Legacy W0 baseline remains 91 assets / 260 source files / 765 KB files with
  zero drift.
- Settled W0 digest after receipt-contract tooling:
  `sha256:df5d730f8d25501f6bc2b5cfe9a831d6f56256ef2230ff0fd5a4d49fc6f067f4`.

<!-- PAISHU_META updated_at=2026-09-17T22:16:41+08:00 last_verified_at=2026-09-17T21:20:00+08:00 authority_scope=project source_hash=sha256:df5d730f8d25501f6bc2b5cfe9a831d6f56256ef2230ff0fd5a4d49fc6f067f4 freshness_status=current supersedes=docs/knowledge/evidence/knowledge-refresh-current-readiness-receipt__20260917.md superseded_by=none -->

# Knowledge Refresh Global Catalog And Review Receipt

## Result

- Status: `complete`
- Global catalog path:
  `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/`
- Catalog scope: 80 assets / 763 knowledge documents / 836 registered sources.
- Catalog digest:
  `sha256:5918e5695615a1a288ecff9061d7548cd68be4793b9a8d880bc01eda259582e8`
- Catalog file SHA-256:
  `sha256:030214823e36bebdce0d2d1888612364cae1c090af66ddbec519001c1d6412ec`
- Mutation boundary: local navigation and review projection only.
- Document state, `last_verified_at`, `CURRENT_SELECTION`, vector provider and
  runtime state: unchanged.

## Global navigation

The catalog provides one cross-asset entry point while preserving every
asset-level index as the authoritative local record:

- `ASSET_INDEX.md`
- `KNOWLEDGE_INDEX.md`
- `SOURCE_INDEX.md`
- `VERSION_INDEX.md`
- `TAG_INDEX.md`
- `REVIEW_QUEUE.md`
- `catalog.json`

Local source IDs are namespaced in the global source view with
`<asset_path>#<source_id>` so identical batch-local IDs do not collide.

## Review queue

| Priority | Documents | Meaning |
|---|---:|---|
| KR1 | 582 | Health, medical, legal, compliance, rights, security or other high-risk content |
| KR2 | 35 | Time-sensitive industry, platform, data, technical-state or external-fact content |
| KR3 | 114 | Method, process, product, course or AI workflow requiring owner confirmation |
| KR4 | 32 | Lower-volatility identity, style or reference material |

The queue is an execution order, not an approval result. Every document stays
`review/pending_review` until a responsible reviewer checks both its source and
current applicability.

## Local retrieval acceptance

- Benchmark: 15 representative title/tag/path questions.
- Result: 15/15 passed, 0 failed.
- Every returned hit had an existing knowledge file and existing source path.
- Result SHA-256:
  `sha256:d924e7f0e1030340ab438551707419a7a57214021b732f7d00368a5288edc994`
- Boundary: deterministic local lexical/metadata retrieval only; this is not a
  vector-quality, semantic-recall, provider-health or current-selection claim.

## Validation

- 99 focused Markdown-first migration/catalog tests passed.
- 22 knowledge-governance tests passed.
- Markdown-first validator: 80 assets, 836 sources, 763 documents, 320 indexes,
  0 errors.
- Knowledge governance audit: 854/854 metadata records complete, 0 findings.
- Project evidence audit: 0 errors and 0 warnings before this receipt was added.
- Settled legacy W0 digest after catalog tooling:
  `sha256:5232332b24ccf9262c3ddd3adfcf5370d6abee9004a66b47076bd6d7b8ff21d6`;
  legacy baseline drift remains 0.

<!-- PAISHU_META updated_at=2026-09-17T17:30:00+08:00 last_verified_at=2026-09-17T17:30:00+08:00 authority_scope=project source_hash=sha256:5232332b24ccf9262c3ddd3adfcf5370d6abee9004a66b47076bd6d7b8ff21d6 freshness_status=current supersedes=docs/knowledge/evidence/knowledge-refresh-global-landing-receipt__20260917.md superseded_by=none -->

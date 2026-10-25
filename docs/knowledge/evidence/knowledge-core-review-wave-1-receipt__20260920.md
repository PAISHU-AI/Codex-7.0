# Knowledge Core Review Wave 1 Receipt

## Result

- Wave ID: `KCORE-20260920-001`.
- Status: `prepared_pending_reviewer`.
- Knowledge-base owner: `PAISHU`.
- Documents: `25`.
- Access tier: `internal=25`.
- Diagnostic classes: `KQ3=19`, `KQ2=6`, `KQ1=0`, `KQ0=0`.
- Reviewer decisions: `pending=25`.
- Source verification decisions: `false=25`.
- Applicability verification decisions: `false=25`.
- Mutation authority: `false`.
- CURRENT, vector, provider, Portable, Live, Runtime actions: none.

## Selection

The deterministic review-only wave covers:

| JD category | Documents |
|---|---:|
| `11` Identity and positioning | 2 |
| `12` Product system | 1 |
| `21` Content-expression assets | 3 |
| `31` Topic pool | 3 |
| `51` Methodology and reviewed-rule candidates | 8 |
| `52` Course and delivery materials | 2 |
| `61` Prompt assets | 2 |
| `62` Style and expression corpus | 1 |
| `65` AI workflows and agent collaboration | 3 |

Within each category, selection prefers KQ3 before KQ2, internal before
confidential, fewer required review actions, shorter review units, then stable
asset path and knowledge ID. KQ0/KQ1 candidates are excluded from this wave.

## Integrity boundary

The builder checked each selected document exists, remains owned by `PAISHU`,
and is still `review/pending_review`. Every bound source exists and matches its
registered SHA-256. The wave records document/source hashes and proposed review
actions without changing the source, knowledge body, status, freshness,
`last_verified_at`, CURRENT selection, or any retrieval projection.

## Artifacts

- Human review packet:
  `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/core-review-wave-1/REVIEW_PACKET.md`
- Machine manifest:
  `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/core-review-wave-1/manifest.json`
- Manifest SHA-256:
  `sha256:b054ebb0b5984347e5abe27006ea0af786dfb8e5f959c68a54bc4ba2cb3f1c05`
- Builder:
  `scripts/build_markdown_first_core_review_wave.py`
- Focused tests:
  `tests/test_build_markdown_first_core_review_wave.py`

## Next boundary

An actual reviewer must open the governed document and bound sources, resolve
the listed actions, and record a real reviewer identity and review date. This
receipt does not authorize or imply `accept_active`, CURRENT selection, vector
publication, provider access, or runtime changes.

<!-- PAISHU_META updated_at=2026-09-20T22:22:44+08:00 last_verified_at=2026-09-20T22:22:44+08:00 authority_scope=project source_hash=sha256:b054ebb0b5984347e5abe27006ea0af786dfb8e5f959c68a54bc4ba2cb3f1c05 freshness_status=current supersedes=none superseded_by=none -->

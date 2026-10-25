# Knowledge Refresh Review Readiness Receipt

## Result

- Status: `review_ready`
- Accepted semantic mapping persisted at:
  `docs/knowledge/evidence/knowledge-refresh-global-semantic-mapping__20260917.json`
- Mapping SHA-256:
  `sha256:1730e679fe10c1047c4b48e5bfcf48ce4a712c6feb948c85c333364cb62c5c7c`
- Review work packets:
  `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/review-batches/`
- Packet count: `33`; maximum documents per packet: `25`.
- Packet manifest digest:
  `sha256:c3aea1c0f0d8f51b13173e7406624719697595e4fd26ddb1da01c6407dbf9312`.

## Mechanical fidelity

- Mapping documents audited: `759`.
- Previously independently accepted pilot documents: `4`.
- Total landed documents reconciled: `763`.
- Exact legacy-body fidelity passes: `759/759`.
- Identity, review-state and local source-reference failures: `0`.
- Fidelity result SHA-256:
  `sha256:76a48a762b6213d8eee7e87eb0ce502ade0af1af36e27511fb82462f33c9236c`.

The fidelity audit proves that the legacy Markdown body is preserved in the new
document's `Core knowledge` section and that the accepted ID, source reference,
`review/pending_review` state and null verification boundary remain intact. It
does not prove that a claim is currently true, legally effective, medically
accurate or suitable for publication.

## Review work allocation

| Priority | Documents | Packets |
|---|---:|---:|
| KR1 | 582 | 24 |
| KR2 | 35 | 2 |
| KR3 | 114 | 5 |
| KR4 | 32 | 2 |
| **Total** | **763** | **33** |

Each packet keeps one priority class, lists the exact knowledge ID, asset,
source reference, knowledge type, owner and review date, and provides a reviewer
receipt. All reviewer and decision fields remain null/pending.

## Validation

- 101 focused migration, catalog, fidelity and review-batch tests passed.
- 22 knowledge-governance tests passed in the preceding catalog closure.
- Markdown-first validator: 80 assets, 836 sources, 763 documents, 320 indexes,
  0 errors.
- Legacy W0 baseline: 91 assets / 260 source files / 765 KB files, drift `0`.
- Settled W0 digest after fidelity and batching tools:
  `sha256:c18cb49d7b45791b704e63cb27db047171075fbd5d71df724e1404dd48499934`.

## Boundary

This receipt makes the corpus ready for responsible review. It grants no right
to set `active`, change `last_verified_at`, create `CURRENT_SELECTION.md`,
publish vectors, call providers, or sync runtime state without a completed
review receipt and the corresponding governed action.

<!-- PAISHU_META updated_at=2026-09-17T20:00:00+08:00 last_verified_at=2026-09-17T20:00:00+08:00 authority_scope=project source_hash=sha256:c18cb49d7b45791b704e63cb27db047171075fbd5d71df724e1404dd48499934 freshness_status=current supersedes=docs/knowledge/evidence/knowledge-refresh-global-catalog-receipt__20260917.md superseded_by=none -->

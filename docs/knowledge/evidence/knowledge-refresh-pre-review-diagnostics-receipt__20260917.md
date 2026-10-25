# Knowledge Refresh Pre-Review Diagnostics Receipt

## Result

- Status: `complete_redacted_diagnostics`
- Documents scanned: `763`.
- Values disclosed in reports: `none`; only flags, counts, IDs and paths to the
  governed knowledge documents are retained.
- Content mutation, desensitization, approval, deprecation, current selection,
  vector or provider action: `none`.
- Diagnostic JSON SHA-256:
  `sha256:d16b3da8c38b09608bc6a91853c6ab3eb1eb36fdd222ae228ff770a35359c577`.
- Human-readable summary SHA-256:
  `sha256:c3b0dcbd866364b4acdda607bc73291e6f767698e83077d7f92cefd53ca52836`.

## Diagnostic classes

| Class | Documents | Meaning |
|---|---:|---|
| KQ0 | 0 | Potential private-key/API-key pattern |
| KQ1 | 560 | Possible personal/contact/local-path exposure |
| KQ2 | 129 | High-risk, rights or quantitative-claim review |
| KQ3 | 74 | Metadata gap, pending marker or duplicate candidate |
| KQ4 | 0 | No deterministic flag beyond ordinary review |

KQ classes are triage labels, not security levels, approval classes, deletion
authority or proof that a matched value is truly sensitive. Pattern matches may
contain false positives and must be checked against the source by a reviewer.

## Flag coverage

| Flag | Documents |
|---|---:|
| Absolute local path | 560 |
| Email-address pattern | 329 |
| Mainland-mobile pattern | 53 |
| Potential private key | 0 |
| Potential API key | 0 |
| External URL | 132 |
| Numeric claim | 600 |
| Rights/licence term | 658 |
| Pending/review marker | 632 |
| Source date missing | 763 |
| Effective-until missing | 763 |
| Normalized-title duplicate candidate | 31 documents / 13 groups |
| Exact-body duplicate | 0 groups |

The high absolute-path count is primarily inherited from preserved legacy
source-location metadata. Fidelity preservation explains its presence but does
not make it suitable for broader distribution. It is routed to review, not
silently removed.

## Reviewer routing

Every diagnostic row carries the existing `KREV-*` batch ID. Reviewers can work
from the 33 bounded packets and use the batch-level flag totals in:

- `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/pre-review-diagnostics/SUMMARY.md`
- `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/pre-review-diagnostics/diagnostics.json`

Any future desensitized version must be created as a new knowledge-document
version; it must not modify or delete SOURCE evidence, and it must retain the
relationship to the reviewed predecessor.

## Validation

- 102 focused migration, catalog, fidelity, review-batch and diagnostic tests
  passed.
- Secret-pattern match values are not written to either diagnostic artifact.
- Legacy W0 baseline remains 91 assets / 260 source files / 765 KB files with
  zero drift.
- Settled W0 digest after diagnostic tooling:
  `sha256:2488844778f17397f710eeb874e795931e5fe2a77b4a1db2ef69e1958fb3d68b`.

<!-- PAISHU_META updated_at=2026-09-17T20:20:00+08:00 last_verified_at=2026-09-17T20:20:00+08:00 authority_scope=project source_hash=sha256:2488844778f17397f710eeb874e795931e5fe2a77b4a1db2ef69e1958fb3d68b freshness_status=current supersedes=docs/knowledge/evidence/knowledge-refresh-review-readiness-receipt__20260917.md superseded_by=none -->

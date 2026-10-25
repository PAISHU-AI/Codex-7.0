# Knowledge Refresh Remediation Proposals Receipt

## Result

- Status: `proposal_complete_no_mutation`
- Documents evaluated: `763`.
- Review batches covered: `33/33`.
- Matched sensitive values emitted: `false`.
- Knowledge/source/status/current/vector/runtime mutations: `none`.
- Proposal JSON SHA-256:
  `sha256:9d6f87223edd156fd404284add8132459de72d0c324292bf0965ae2a6078507e`.
- Summary SHA-256:
  `sha256:3e6d324370a95850a243317fb5156fd5867bb336eb03663b69494d33a5ca9c0e`.

## Context refinement

| Pattern | Header only | Narrative only | Both | None |
|---|---:|---:|---:|---:|
| Absolute local path | 1 | 0 | 559 | 203 |
| Email address pattern | 0 | 329 | 0 | 434 |
| Mainland mobile pattern | 0 | 51 | 2 | 710 |

The result proves that most path findings cannot be fixed by stripping only the
embedded legacy metadata header: 559 documents also repeat the path in the
narrative conversion note. Email and mobile patterns are primarily narrative
content and therefore require context-aware review, not blind regex deletion.

## Date candidates

- Documents with a safe date candidate from recognized metadata fields: `561`.
- Documents still requiring source-date confirmation: `202`.
- A candidate date is not copied into `source_date` automatically. The reviewer
  must verify whether it is the actual source publication date rather than a
  review, extraction or conversion date.

## Proposed action coverage

| Proposed action | Documents |
|---|---:|
| Review source-date candidate | 561 |
| Request or confirm source date | 202 |
| Review r02 header redaction/generalization | 560 |
| Manual contextual narrative redaction review | 559 |
| Confirm rights and distribution scope | 658 |
| Verify quantitative claims and time scope | 600 |
| Resolve or preserve pending markers | 632 |
| Compare same-title distinct content | 31 |

The proposals are stored under:

`knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/remediation-proposals/`

Each of the 33 review batches has a matching `KREV-*-REMEDIATION.md` packet.
No proposal is an approval. An accepted change must create a new `r02` document
version, retain the previous version relationship, preserve SOURCE bytes and
rerun the Markdown-first and retrieval validators.

## Validation

- 103 focused migration, catalog, fidelity, diagnostic and proposal tests
  passed.
- Exact-body duplicates remain `0`; 13 same-title candidate groups remain
  explicit reviewer decisions.
- Legacy W0 baseline remains 91 assets / 260 source files / 765 KB files with
  zero drift.
- Settled W0 digest after proposal tooling:
  `sha256:01626ce5eddaf1204d14c3f495b9cb613c9e517ba62141d055e74634d48c31ac`.

<!-- PAISHU_META updated_at=2026-09-17T20:40:00+08:00 last_verified_at=2026-09-17T20:40:00+08:00 authority_scope=project source_hash=sha256:01626ce5eddaf1204d14c3f495b9cb613c9e517ba62141d055e74634d48c31ac freshness_status=current supersedes=docs/knowledge/evidence/knowledge-refresh-pre-review-diagnostics-receipt__20260917.md superseded_by=none -->

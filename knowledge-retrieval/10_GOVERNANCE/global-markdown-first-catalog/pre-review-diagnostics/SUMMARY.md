# Pre-Review Diagnostics

This report exposes counts and knowledge IDs only; matched sensitive values are never written.
It is a reviewer aid, not an approval, deprecation or desensitization action.

## Diagnostic classes

- KQ0 potential secret pattern: 0
- KQ1 possible personal/contact/local-path exposure: 560
- KQ2 high-risk/rights/quantitative review: 113
- KQ3 metadata/pending/duplicate review: 47
- KQ4 ordinary review only: 43

## Flag counts

| flag | documents |
| --- | --- |
| absolute_local_path | 560 |
| effective_until_missing | 763 |
| email_address | 329 |
| external_url | 132 |
| mainland_mobile | 53 |
| normalized_title_duplicate | 30 |
| numeric_claim | 594 |
| pending_markers | 616 |
| rights_terms | 645 |
| source_date_missing | 717 |

## Review batch flags

| batch_id | flagged_conditions | flag_types |
| --- | --- | --- |
| KREV-20260917-001-KR1 | 146 | absolute_local_path:18, effective_until_missing:25, email_address:9, external_url:6, mainland_mobile:1, normalized_title_duplicate:2, numeric_claim:19, pending_markers:20, rights_terms:22, source_date_missing:24 |
| KREV-20260917-002-KR1 | 174 | absolute_local_path:25, effective_until_missing:25, email_address:16, external_url:5, mainland_mobile:3, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-003-KR1 | 175 | absolute_local_path:25, effective_until_missing:25, email_address:15, external_url:6, mainland_mobile:4, normalized_title_duplicate:1, numeric_claim:24, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-004-KR1 | 170 | absolute_local_path:25, effective_until_missing:25, email_address:15, external_url:3, mainland_mobile:2, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-005-KR1 | 176 | absolute_local_path:25, effective_until_missing:25, email_address:17, external_url:5, mainland_mobile:2, normalized_title_duplicate:2, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-006-KR1 | 171 | absolute_local_path:25, effective_until_missing:25, email_address:15, external_url:4, mainland_mobile:2, normalized_title_duplicate:1, numeric_claim:24, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-007-KR1 | 173 | absolute_local_path:25, effective_until_missing:25, email_address:14, external_url:8, mainland_mobile:2, numeric_claim:24, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-008-KR1 | 174 | absolute_local_path:25, effective_until_missing:25, email_address:16, external_url:7, mainland_mobile:1, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-009-KR1 | 173 | absolute_local_path:25, effective_until_missing:25, email_address:17, external_url:3, mainland_mobile:2, normalized_title_duplicate:1, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-010-KR1 | 180 | absolute_local_path:25, effective_until_missing:25, email_address:14, external_url:11, mainland_mobile:4, normalized_title_duplicate:1, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-011-KR1 | 174 | absolute_local_path:25, effective_until_missing:25, email_address:14, external_url:6, mainland_mobile:4, normalized_title_duplicate:1, numeric_claim:24, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-012-KR1 | 175 | absolute_local_path:25, effective_until_missing:25, email_address:15, external_url:6, mainland_mobile:4, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-013-KR1 | 176 | absolute_local_path:25, effective_until_missing:25, email_address:17, external_url:5, mainland_mobile:4, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-014-KR1 | 171 | absolute_local_path:25, effective_until_missing:25, email_address:12, external_url:6, mainland_mobile:2, normalized_title_duplicate:1, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-015-KR1 | 176 | absolute_local_path:25, effective_until_missing:25, email_address:19, external_url:5, mainland_mobile:2, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-016-KR1 | 169 | absolute_local_path:25, effective_until_missing:25, email_address:12, external_url:7, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-017-KR1 | 174 | absolute_local_path:25, effective_until_missing:25, email_address:18, external_url:4, mainland_mobile:1, normalized_title_duplicate:1, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-018-KR1 | 169 | absolute_local_path:25, effective_until_missing:25, email_address:13, external_url:4, mainland_mobile:3, numeric_claim:24, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-019-KR1 | 170 | absolute_local_path:25, effective_until_missing:25, email_address:12, external_url:5, mainland_mobile:2, normalized_title_duplicate:2, numeric_claim:24, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-020-KR1 | 175 | absolute_local_path:25, effective_until_missing:25, email_address:12, external_url:9, mainland_mobile:3, normalized_title_duplicate:1, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-021-KR1 | 167 | absolute_local_path:25, effective_until_missing:25, email_address:11, external_url:4, mainland_mobile:1, normalized_title_duplicate:1, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-022-KR1 | 172 | absolute_local_path:25, effective_until_missing:25, email_address:15, external_url:6, mainland_mobile:1, numeric_claim:25, pending_markers:25, rights_terms:25, source_date_missing:25 |
| KREV-20260917-023-KR1 | 138 | absolute_local_path:17, effective_until_missing:25, email_address:11, external_url:4, mainland_mobile:3, normalized_title_duplicate:1, numeric_claim:17, pending_markers:18, rights_terms:19, source_date_missing:23 |
| KREV-20260917-024-KR1 | 20 | effective_until_missing:7, normalized_title_duplicate:1, rights_terms:5, source_date_missing:7 |
| KREV-20260917-025-KR2 | 60 | effective_until_missing:25, normalized_title_duplicate:1, numeric_claim:5, pending_markers:7, rights_terms:8, source_date_missing:14 |
| KREV-20260917-026-KR2 | 31 | effective_until_missing:10, pending_markers:6, rights_terms:5, source_date_missing:10 |
| KREV-20260917-027-KR3 | 78 | effective_until_missing:25, normalized_title_duplicate:5, numeric_claim:11, pending_markers:5, rights_terms:8, source_date_missing:24 |
| KREV-20260917-028-KR3 | 31 | effective_until_missing:25, pending_markers:2, rights_terms:1, source_date_missing:3 |
| KREV-20260917-029-KR3 | 90 | effective_until_missing:25, normalized_title_duplicate:2, numeric_claim:11, pending_markers:13, rights_terms:15, source_date_missing:24 |
| KREV-20260917-030-KR3 | 70 | effective_until_missing:25, external_url:2, numeric_claim:5, pending_markers:7, rights_terms:10, source_date_missing:21 |
| KREV-20260917-031-KR3 | 40 | effective_until_missing:14, normalized_title_duplicate:2, pending_markers:3, rights_terms:7, source_date_missing:14 |
| KREV-20260917-032-KR4 | 78 | effective_until_missing:25, external_url:1, normalized_title_duplicate:3, numeric_claim:7, pending_markers:8, rights_terms:13, source_date_missing:21 |
| KREV-20260917-033-KR4 | 23 | effective_until_missing:7, pending_markers:2, rights_terms:7, source_date_missing:7 |

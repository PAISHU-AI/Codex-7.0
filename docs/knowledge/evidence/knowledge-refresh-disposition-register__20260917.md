# Knowledge Refresh Disposition Register

## Non-KB dispositions

These four legacy assets are fully reconciled without inventing an empty formal
knowledge document. Their original locations and bytes remain unchanged.

| Legacy asset | Tree SHA-256 | Final disposition | Reopen trigger |
|---|---|---|---|
| `00_INBOX/ai-export-20260727` | `sha256:84ad9800b8984837bf9753f4d024bd56408053889896aa77fb47789079bb1ddb` | `intake_only; intentional_exemption` | An owner approves a specific desensitized item as formal knowledge. |
| `06_RESEARCH/xiaohongshu-content-operations-timeliness-review` | `sha256:bfe54ad36dcfe5bb510e9eb76dc38f2235c558e1eeefb7998dfb8b7ea6714693` | `source_only; intentional_exemption` | A source-backed review conclusion is written and accepted. |
| `09_RAG_MATERIALS/ai-self-media` | `sha256:3eb732a54625d32c04bf5d321f35807a939e0a6ea1abad434c7f83e12aed5526` | `source_only_parent; intentional_exemption; merged evidence owner` | The composite family source contract changes. |
| `10_GOVERNANCE/paishu-content-execution-standards` | `sha256:99a5739ff6e968441add2393fb8854127b8cebe7f716b22e6094e6cd5be70b7c` | `source_only; intentional_exemption; canonical rule reference` | The Portable canonical execution standard changes or a separate knowledge interpretation is approved. |

## Vector-manifest coverage dispositions

No vector row was created, removed, or changed. The eight legacy assets that
lack direct manifest coverage are reconciled locally as follows:

| Legacy asset | Projection disposition | Local landing state |
|---|---|---|
| `00_INBOX/ai-export-20260727` | `intentional_exemption:intake_only` | No formal KB. |
| `06_RESEARCH/xiaohongshu-content-operations-timeliness-review` | `intentional_exemption:source_only_review_record` | No formal KB. |
| `09_RAG_MATERIALS/ai-self-media` | `intentional_exemption:shared_source_parent` | Parent evidence merged into the eight-document composite. |
| `10_GOVERNANCE/paishu-content-execution-standards` | `intentional_exemption:execution_source_only` | No second execution authority created. |
| `06_RESEARCH/dahhealth-business-format-ai-capability-map-20260809` | `projection_pending:review_and_provenance` | Markdown-first local asset landed; not selected or projected. |
| `06_RESEARCH/fde-industry-observation-practice-2026` | `projection_pending:source_review` | Original/derived sources locally separated; not selected or projected. |
| `06_RESEARCH/health-industry-reports-2026` | `projection_pending:corpus_exception_review` | 559-document transcription-only corpus landed; not selected or projected. |
| `09_RAG_MATERIALS/personal-operating-growth-course` | `projection_pending:manifest_coverage_gap` | Markdown-first local asset landed; not selected or projected. |

Review expiry means `待复核`, not automatic invalidity. Projection-pending is a
closed local-governance disposition and an open downstream publication decision;
it is not evidence that a provider or vector system was updated.

<!-- PAISHU_META updated_at=2026-09-17T17:00:00+08:00 last_verified_at=2026-09-17T17:00:00+08:00 authority_scope=project source_hash=sha256:e7946986a6605413c97bb1fe430862109690fafb61d9a1097405de09e0d91df2 freshness_status=current supersedes=none superseded_by=none -->

# Independent G09 project evidence review

Status: partial / two_document_candidates_ready_not_applied. Mutation authority: false. This review changes only its audit directory.

## Reproduced failures

Both authorized read-only auditors ran without init/repair options. The Python evidence auditor returns exit 1, **1595 evidence rows, 1265 invalidation rows, 13 errors, 0 warnings**. All 13 errors are active `source hash mismatch`; none is a missing source, duplicate ID, broken invalidation reference or missing required ledger field. The Node auditor returns the same 13 failures, plus **6 Markdown metadata failures** and **12 existing documents absent from docs/INDEX.md**. Core files/directories and memory ledger files are present.

The 13 stale evidence IDs refer to **9 distinct source files**. Exact IDs, old recorded hashes, current hashes and target prehashes are in DRIFT-TARGETS.json. They include the three recently changed project audit/package scripts and older references to .ai_project.md, CURRENT_OPERATING_STATE, installed index and skill governance manifests. This establishes byte drift; it does not revalidate the historical summaries or justify replacing their stored hashes.

Legal ledger repair: after Root reviews the findings, append precise drift invalidations supported by this frozen audit and source hashes. If replacement current facts are needed, independently revalidate each fact and append new evidence IDs; do not overwrite historical rows or merely refresh their old source_hash. No ledger candidate was fabricated and no invalidation was applied here.

## Metadata root cause

The canonical `audit-project-memory.mjs:533-541` checks exact substring headings `## Read When`, `## Owner`, `## Update Trigger`, `## Validation`. Its missing-metadata report conflates absent metadata with another representation.

- `docs/knowledge/knowledge-os-2-legacy-coverage.md` and `docs/knowledge/knowledge-os-2-production-benchmark.md` already have all four inline `Field:` entries. The legacy coverage report is generated; `scripts/audit_knowledge_os_2_legacy_coverage.py:71` emits this inline format. Editing only the generated report would create disagreement with its --check generator. Prefer a separately reviewed exact validator-format compatibility change or coordinated generator contract change.
- `docs/memory/evidence/audits/20260811-stale-cleanup-settlement.md` also already has all four inline entries. Preserve historical bytes and recognize its documented format through a reviewed validator change.
- Two historical skill-merge report files lack required Read When/Owner/Update Trigger metadata. Their validation-heading substrings exist. Do not invent historical owner information or modify the frozen reports. A separately defined sidecar inventory can govern present retrieval metadata; the validator must explicitly validate that sidecar rather than silently exempt historical paths. This review did not implement such a policy.
- `docs/operations/wechat-article-typesetting-standard.md` has no matching metadata block, but its existing docs/INDEX.md row already provides all four fields. The candidate copies those exact current fields into the document, preserving its body.

## Frozen minimal document candidates

CANDIDATE-MANIFEST.json binds two targets and prehash/posthash values:

1. `docs/operations/wechat-article-typesetting-standard.md`: inserts the four fields verbatim from its existing index row. No platform compatibility fact or execution permission is added.
2. `docs/INDEX.md`: appends discovery links to the exact 12 existing missing references, expressly stating that indexing does not refresh historical facts or grant execution authority.

Both candidates are under candidate/docs/. All 12 target references exist and are present in the candidate index; all four WeChat metadata fields match their existing index source. These are source-unapplied formatting/index candidates, not a passing G09 result. No evidence/audits historical file is modified. Root must recheck source prehashes and review the candidates before any exact source application.

## Capture and efficiency defect

The first Node run captured stdout through a pipe and produced truncated JSON near byte 65,536. Source line 827 writes a large JSON result and line 852 immediately calls process.exit. This combination is consistent with pending pipe output being lost; no definitive OS-level attribution was attempted. Repeating with stdout directed to a regular temporary file produced complete valid JSON of **1,623,552 bytes**, with exit 1 and stderr 0. Only failure-relevant fields were persisted; the largeSourceFiles inventory and other unrelated output were discarded.

A separate source improvement could use completion-aware stdout handling or a bounded summary mode, plus traversal pruning for the oversized ordinary file inventory. It must not hide any error count. No Node source was changed here.

## Remaining work

After the two candidate docs are independently reviewed/applied, G09 still requires reviewed invalidation/revalidation of the 13 stale evidence rows and a representation-aware/historical-sidecar policy for the remaining metadata cases. The existing Queue MANUAL_CHECK is therefore justified. No full repair or acceptance is claimed.

Evidence: evidence-audit.json, project-audit.json, DRIFT-TARGETS.json and CANDIDATE-MANIFEST.json. No source, Portable, Live, platform memory, Queue or cleanup state was changed. No historical record was overwritten.

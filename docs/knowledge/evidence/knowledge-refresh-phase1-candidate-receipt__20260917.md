# Knowledge Refresh Phase 1 Candidate Receipt

## Result

- Status: `validated_isolated_candidates`
- Business date: `2026-09-17`
- Batch: `PILOT-20260917-01`
- Mutation authority: `false`
- Registered knowledge-root writes: `0`
- Current-selection changes: `0`
- Provider/vector writes: `0`

Phase 1 produced three review-only Markdown-first candidates outside the
registered knowledge root:

`/private/tmp/paishu-kb-refresh-pilot-candidates-20260917`

## Counts And Digests

| Measure | Result |
|---|---:|
| Candidate assets | 3 |
| Copied source files | 4 |
| Markdown knowledge documents | 4 |
| Governance indexes | 12 |
| Total files including receipt | 27 |

- Candidate tree SHA-256:
  `sha256:80cf9c67f680190f9a6669a6c6a6e8bb2fcb07dbfafe74e3c72562bfcf6fe9d5`
- Candidate `RECEIPT.json` SHA-256:
  `sha256:d72d60cf4d4c58eaabf5ae35723b161f8e90e2d23606b0ef05f39487b1cb47ee`
- Builder SHA-256:
  `sha256:6ba1bc85c458032fb37480f94caa0759e03e19a1ff2df850be5c3099e256c70d`
- Tests SHA-256:
  `sha256:2d0742ae12ad85c16b0be8d571f743352d984f6a4f591b1aa10084d81febc0c3`

An independent second build produced the same 27-file tree SHA-256 and
`diff -qr` reported no differences.

## Candidate Mapping Proposals

| Legacy asset | Proposed semantic home | Candidate documents | Status |
|---|---|---:|---|
| `02_SOP/agent-system-prompt-intake-sop` | `65` AI 工作流与智能体协作 | 1 | owner acceptance pending |
| `02_SOP/ai-project-proposal-review-sop` | `51.03` 运营 SOP 集合 | 2 | owner acceptance pending |
| `01_FAQ/ecommerce-operations-faq` | `53` 服务、FAQ 与支持 | 1 | owner acceptance pending |

All candidate knowledge IDs begin with `KB-CANDIDATE-`. They are proposals,
not allocated current identities. Every candidate is `review` and
`pending_review`; none is current in the registered corpus.

## Verification

- `python3 -B -m unittest tests.test_build_markdown_first_refresh_candidate`:
  13/13 passed.
- Python compilation: passed.
- Markdown-first candidate validation: `ok=true`, 3 assets, 4 sources,
  4 knowledge documents, 12 indexes, 0 errors.
- Legacy W0 state before/after candidate generation: identical digest
  `sha256:12b40ffea3055980f4a0e42abaf5330ba0a1f6da2340819bfa384967d0b1040e`
  and identical 91/260/765/46-8-37/91 summary.
- Independent task review: `SPEC_VERDICT: ACCEPTED`,
  `QUALITY_VERDICT: ACCEPTED` after three fix rounds.

## Remaining Boundary

The source owner must accept or change the three semantic homes, final JD
entries, stable knowledge IDs, and exact registered target paths. A later
landing/current-selection transaction requires exact A2 authorization and
fresh pre-hash verification. Vector/provider work remains separate.

Current-selection contract pointer: the complete prospective contract is in
the Phase 1 section of
`docs/knowledge/existing-knowledge-markdown-first-refresh-plan.md`. Its sole
registered-root file,
`knowledge-retrieval/20_治理索引_GOVERNANCE/CURRENT_SELECTION.md`, is created
only by a future approved landing/cutover transaction. This candidate batch
does not create it or make it effective: candidate
`current_selection=not_authorized` is the contract's pre-authorization state,
not a current-selection result.

<!-- PAISHU_META updated_at=2026-09-17T13:55:05+08:00 last_verified_at=2026-09-17T13:55:05+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->

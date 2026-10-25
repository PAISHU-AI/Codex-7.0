# Knowledge Refresh Phase 2 Landing Receipt

## Transaction

- Schema: `paishu/knowledge-refresh-landing-receipt-v1`
- Authorization class: `A2`
- Authorization ID: `user-continue-20260917-phase2-landing`
- Scope: `three_asset_landing_no_cutover_no_vector`
- Business date: `2026-09-17`
- Mutation authority consumed: `true`
- Transaction result: `success`
- Rollback status: `not_needed`
- Current selection changed: `false`
- Vector changed: `false`
- Provider/runtime/vector calls: `not_called`

## Landed Assets

| Target | Final knowledge IDs | Legacy prehash | Transaction-time target tree SHA-256 |
|---|---|---|---|
| `60-AI能力层/65-AI工作流与智能体协作/agent-system-prompt-intake-sop` | `KB-65-AGENT-PROMPT-INTAKE-SOP` | `sha256:58d784a5c0709ebb253655d57011daf72e901c0b80cf31cc5cbc6c2361f85110` | `sha256:6144f4638244911af88cef4e0212beb6f91aa77e6f195305a8da4ea10bf142c2` |
| `50-方法论与交付层/51-方法论与已验证规律/ai-project-proposal-review-sop` | `KB-51-AI-PROJECT-PROPOSAL-REVIEW-SOP`; `KB-51-AI-PROJECT-REVIEW-CARDS` | `sha256:0d2d36741186212c283a1518c84f8551bf87a5bfd35ac19a79785d76c76d0d83` | `sha256:158f3e221ac8f6ed321a6773721245471861b2f6849fea6b740eb1d50b2f5623` |
| `50-方法论与交付层/53-服务FAQ与学员支持/ecommerce-operations-faq` | `KB-53-ECOMMERCE-OPERATIONS-FAQ` | `sha256:ec8c5d511b9f021dacd664abc90e4bddcf1e13fcb851958154b24ca8c2844f02` | `sha256:f89391e99d7bfd8e3de71576f8e49f1e71b0db647af408240b0975c37ca7552c` |

At transaction completion, every target tree equalled its prevalidated staged
tree. These transaction-time hashes are retained as historical landing evidence.
The original legacy assets remain at their original paths with the same tree
hashes.

## Current Post-Normalization Tree Evidence

On `2026-09-17`, the three README files and four knowledge-document wrappers
were normalized to reflect the completed landing: semantic home and stable ID
are `accepted_for_landing`; content applicability review, freshness
verification, and current selection remain pending. Core legacy bodies and
knowledge frontmatter review boundaries were preserved.

The current hashes below were recomputed using
`scripts.apply_markdown_first_refresh_pilot.tree_digest` after normalization.
SOURCE, four indexes, GOVERNANCE, and in-asset LANDING_RECEIPT files were
unchanged. The current hashes supersede the transaction-time hashes only for
describing the current target-tree bytes, not the historical transaction.

| Target | Current post-normalization target tree SHA-256 |
|---|---|
| `60-AI能力层/65-AI工作流与智能体协作/agent-system-prompt-intake-sop` | `sha256:32805bff1f22687f0a2a9a5b9d318fd4b8248bf96e73e78c3c8e6fe3f4173962` |
| `50-方法论与交付层/51-方法论与已验证规律/ai-project-proposal-review-sop` | `sha256:8cf81888d6278b3dc6211c0caa044ff48ab751a4aa2d5a3f6f5be978bda9df30` |
| `50-方法论与交付层/53-服务FAQ与学员支持/ecommerce-operations-faq` | `sha256:a06e1d0f0bb3032e3bac1ee208b1d80cd4fd1c24f00bce4f4959162398bb0731` |

## Acceptance Evidence

- New-contract validator: `ok=true`, 3 assets, 4 sources, 4 Markdown knowledge
  documents, 12 indexes, 0 errors.
- Knowledge governance audit: `ok=true`, 0 findings and 0 audit mutations.
- Knowledge closed-loop validation: `ok=true`.
- `CURRENT_SELECTION.md`: absent.
- Audit-reported normalized `source_manifest_digest`:
  `sha256:ef83f6f4a5eff53f009deff5a428be8f1aa54c9cea7e1ae726f28142ca8c15ec`.
  This is the audit's normalized digest, not a raw file-byte SHA-256.
- Original manifest file-byte SHA-256, rechecked after normalization:
  `sha256:9a903ee8b524966edfbea6519d02f588cf31711cf7a658c4ef16e854b2441493`
  for `knowledge-retrieval/10_GOVERNANCE/vector-publish-manifest.yml`.
  The two digests describe different representations and are not interchangeable.
- Post-normalization Markdown-first validator: `ok=true`, 3 assets,
  4 sources, 4 knowledge documents, 12 indexes, 0 errors.
- All four core bodies matched their pre-normalization SHA-256 and their
  corresponding legacy KB bodies, excluding only terminal newlines already
  removed by the original candidate builder.
- Landing tool review: `SPEC_VERDICT: PASS`, `QUALITY_VERDICT: PASS` after four
  bounded fix rounds.

## Lifecycle Boundary

All four knowledge documents are `review` and `pending_review` with
`last_verified_at: null`. This landing establishes governed source copies,
formal Markdown documents, indexes, stable IDs, and traceability. It does not
establish current retrieval selection, verified applicability, vector
availability, public-use approval, or deletion authority.

<!-- PAISHU_META updated_at=2026-09-17T15:43:17+08:00 last_verified_at=2026-09-17T15:43:17+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->

# Knowledge Owner And Operational Role Separation Receipt

## Result

- Knowledge-base owner remains `PAISHU`.
- Formal knowledge owner coverage remains `763/763`.
- Asset-level knowledge-index owner coverage remains `763/763`.
- Domain and operational responsibility is no longer described as erased or
  merged into the knowledge-base owner.
- Reviewer identity remains independent and all 763 review decisions remain
  pending.

## Role model

```text
knowledge_base_owner: PAISHU
operational_stewards: domain-specific existing roles
reviewer: actual source/applicability reviewer recorded at sign-off
```

The active knowledge workflow, Knowledge OS, vector service, content gate,
course/ecommerce knowledge documentation and project state now distinguish
these three responsibilities. This correction does not change formal knowledge
owner metadata, source evidence, core knowledge, reviewer decisions, CURRENT,
vector projections, providers, Portable, Live, or Runtime.

## Date correction

The earlier owner-normalization pass incorrectly refreshed several governance
documents' `last_verified_at`. Those values have been restored to their prior
verified timestamps. The correction updates `updated_at` only; the dedicated
owner-identity receipt retains its own verification time.

## Exact cleanup

Removed only the following generated residue:

- `scripts/__pycache__/apply_markdown_first_unique_owner.cpython-314.pyc`
- `scripts/__pycache__/build_markdown_first_review_receipt_templates.cpython-314.pyc`
- `scripts/__pycache__/validate_markdown_first_review_receipts.cpython-314.pyc`
- `memory_staging/post-delivery/20260917-215652-188663-知识库负责人身份统一为-PAISHU.md`

No broader cleanup scan or deletion was performed. The append-only project
evidence history remains preserved.

## Validation

- Focused tests: `108/108` passed.
- Markdown-first assets: 80 assets, 836 sources, 763 documents, 320 indexes,
  zero errors.
- Knowledge closed-loop validator: passed.
- Settled W0 digest:
  `sha256:df5d730f8d25501f6bc2b5cfe9a831d6f56256ef2230ff0fd5a4d49fc6f067f4`.

<!-- PAISHU_META updated_at=2026-09-17T22:16:41+08:00 last_verified_at=2026-09-17T22:16:41+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=docs/knowledge/evidence/knowledge-refresh-owner-identity-receipt__20260917.md superseded_by=none -->

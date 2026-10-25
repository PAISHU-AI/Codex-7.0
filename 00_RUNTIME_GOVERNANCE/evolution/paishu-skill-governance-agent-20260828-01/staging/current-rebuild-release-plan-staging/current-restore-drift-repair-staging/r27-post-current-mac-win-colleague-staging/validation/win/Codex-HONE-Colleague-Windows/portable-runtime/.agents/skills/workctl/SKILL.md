---
name: workctl
description: Use when the user explicitly selects Alibaba.com Work Agent, or when `commerce-operations-workbench` selects the reviewed `workctl` adapter after confirming an available and authorized seller account for store, product, advertising, inquiry, sourcing, logistics, transaction, messaging, or marketplace-data operations.
---

# Workctl Adapter

Execute the already selected Alibaba.com seller capability. <UserName> owns the commercial
goal, provider choice, metric, scope, approval, and verification; this Skill owns only
the current `workctl` schema, command execution, artifacts, and task state.

## Capability Gate

1. Check `command -v workctl`, `workctl version --format json`, non-secret auth status,
   and cache status.
2. Classify the dependency `available-authorized`, `available-unauthorized`, `missing`,
   or `unknown`.
3. For the last three states, report the exact gap and stop. Do not install, authenticate,
   refresh cache, or upgrade automatically.
4. Read [install-and-bootstrap.md](references/install-and-bootstrap.md) or
   [auth-and-env.md](references/auth-and-env.md) only when the user separately authorizes
   setup or authentication.

## Discover Before Execute

Use `workctl schema --search` and the exact command schema before depending on a command,
flag, field, limit, or mutation marker. Do not infer capabilities from older Skills,
product marketing, cached examples, or provider names. Read
[schema-and-dynamic-commands.md](references/schema-and-dynamic-commands.md) for the
current discovery and structured-output rules.

## Safe Workflow

1. Receive the bounded operating contract from `commerce-operations-workbench`.
2. Resolve the exact seller account, store, time window, target objects, fields, row
   limit, spend limit, data/export boundary, and expected postcondition.
3. Use `--dry-run` when the current schema supports it. Parallelize only independent,
   bounded reads; keep ID-dependent steps sequential. Keep each mutation batch at or
   below the current provider limit and <UserName>'s approved blast radius.
4. Before messages, ads, publishing, product edits, stock/status changes, transactions,
   exports, or deletions, show the object IDs, count, material parameters, cost,
   reversibility, and mutation summary. Obtain fresh target-specific confirmation.
5. Preserve returned product, campaign, order, inquiry, artifact, batch, request, and
   task IDs. For async work, inspect status before retrying; never create duplicates
   because a client timed out.
6. Verify through an independent read-back or terminal task state. A dry-run, queued
   state, artifact ID, request ID, or zero exit code is not final business success.

## Provider References

Load only the needed reference:

- business/data diagnosis: [business-data-analysis.md](references/business-data-analysis.md)
- ads: [business-ads-marketing.md](references/business-ads-marketing.md)
- product publishing/editing: [business-product-publish.md](references/business-product-publish.md)
- sourcing: [business-market-sourcing.md](references/business-market-sourcing.md)
- logistics/transactions/risk: [business-logistics-trade-risk.md](references/business-logistics-trade-risk.md)
- messages/knowledge/research: [business-communication-knowledge.md](references/business-communication-knowledge.md)
- async recovery: [recovery-and-troubleshooting.md](references/recovery-and-troubleshooting.md)

Vendor creative/storefront commands do not replace <UserName> content and design owners.
Route copy, images, video, and storefront design through the applicable <UserName> Skill
before using a remote publishing adapter.

## <UserName> Result Envelope

Return `capability`, `provider=workctl`, `availability`, `authorization`, `operation`,
`target`, `data_leaves_device`, `cost`, `mutation`, `confirmation`, `result`,
`verification`, and `cleanup`, plus business metric, affected-object count, ID lineage,
and terminal task state.

Read [source-provenance.md](references/source-provenance.md) before upgrade or
redistribution decisions.

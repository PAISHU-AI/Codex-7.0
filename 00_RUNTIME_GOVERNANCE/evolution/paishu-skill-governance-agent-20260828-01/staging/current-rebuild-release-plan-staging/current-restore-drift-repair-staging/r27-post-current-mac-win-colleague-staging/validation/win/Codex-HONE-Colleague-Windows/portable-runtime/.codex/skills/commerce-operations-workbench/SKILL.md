---
name: commerce-operations-workbench
description: Use when a task requires governed seller, marketplace, store, product, advertising, inquiry, conversion, sourcing, logistics, transaction, customer-message, or catalog operations; when business diagnosis must lead to a remote commerce action; or when Alibaba.com Work Agent or another commerce provider must remain an optional adapter.
---

# Commerce Operations Workbench

Own commerce decisions and operating outcomes for <UserName>. Start from the business goal,
metric, scope, and risk; never let a vendor command catalogue become the operating plan.

## Boundary

- Use `operations-growth-commander` for strategy, lifecycle, funnel, and growth diagnosis
  when no store data or remote operation is required.
- Use `ecommerce-content-factory` for copy, images, detail pages, livestream scripts, and
  other content that does not operate a store backend.
- Use this Skill when authorized marketplace data, seller resources, or remote actions
  are required, or when a portable operating contract must be designed first.

## Workflow

1. Define the commercial outcome, metric, marketplace/store scope, time window,
   baseline, decision owner, non-goals, and stop condition. Separate diagnosis from the
   action it may recommend.
2. Inventory the provider, CLI/SDK/connector, authentication, account, region, data,
   billing, and allowed actions. Classify each dependency `available-authorized`,
   `available-unauthorized`, `missing`, or `unknown`; do not install or log in merely
   because the request concerns commerce.
3. Read [provider-contract.md](references/provider-contract.md). If no provider is
   selected, produce a provider-neutral metric/query/action contract. Once selected,
   invoke the vendor adapter explicitly and use its live schema/help for command names,
   parameters, limits, and result shapes.
4. For diagnosis, minimize reads: bound dates, accounts, products, rows, fields, spend,
   and exported data. Preserve the lineage of product, campaign, order, inquiry, task,
   and artifact IDs.
5. Before messages, ads, publishing, product edits, repricing, stock/status changes,
   transactions, broad exports, or deletions, preview target, count, business impact,
   data leaving the device, cost, reversibility, batch/chunk plan, and exact confirmation
   boundary.
6. Execute only the approved slice. Parallelize independent reads when the adapter
   supports bounded batches; keep ID-dependent steps sequential. For async work, retain
   task IDs and inspect current status before retrying.
7. Verify by independent read-back and business postcondition. A request ID, queued
   state, dry-run, or zero exit code is not final success.

## Adapter Boundary

`workctl` is the current Alibaba.com execution adapter. It owns current schema, flags,
IDs, auth behavior, artifacts, and async commands. This workbench owns the business
intent, provider choice, approval, verification, and fallback. Future commerce adapters
may replace it without changing the <UserName> contract.

## Output

Return the standard provider envelope plus commercial objective, metric baseline,
decision, affected objects, ID lineage, batch plan, confirmation state, observed
postcondition, and next operating decision.

Read [source-attribution.md](references/source-attribution.md) for the retained mechanisms
and license boundary.

**<UserName>** | Copyright © 2026 by <UserName>. All rights reserved.

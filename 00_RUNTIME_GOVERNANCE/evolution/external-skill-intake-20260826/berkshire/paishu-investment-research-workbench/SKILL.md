---
name: paishu-investment-research-workbench
description: Build evidence-bounded public-company investment research workflows with source sufficiency grading, two-source financial reconciliation, exact Decimal checks, explicit bear and failure-path analysis, thesis tracking, drift review, and pre-release sampling. Use for investment research memos and monitoring; do not use for trade execution, personalized investment advice, or unsupported price calls.
metadata:
  version: "0.1.0-candidate"
  active_route: "PAISHU Source Route"
  activation: "explicit-or-owner-selected"
  primary_owner: "paishu-cfo-agent"
  support_owners: "paishu-cdo-agent,paishu-cro-agent,paishu-cqo-agent"
  authority_scope: "project-staging-candidate"
---

# PAISHU Investment Research Workbench

Produce a decision-support research packet whose claims can be traced, recalculated, challenged, and refreshed. This candidate is for research and learning. It does not provide personalized investment advice, place orders, connect brokerage accounts, or authorize provider access.

## Route and ownership

- CFO owns the research decision frame and final analytical memo.
- CDO supports data definitions, provenance, and reconciliation.
- CRO supports downside scenarios, failure paths, and risk-register quality.
- CQO may independently review release evidence.
- Reuse existing `financial-statement-analysis`, `dcf-model`, `comps-analysis`, `3-statement-model`, `official-data-research-workbench`, and `content-evidence-auditor` when their narrow capability is needed. Do not reproduce their full methods inside this Skill.

## Select one mode

| Mode | Use when | Required result |
|---|---|---|
| `SCREEN` | Excluding weak candidates before deep work | evidence-bounded quality screen and unresolved-data list |
| `RESEARCH` | Building or refreshing a company memo | research packet, bear case, valuation assumptions, and release verdict |
| `TRACK` | Establishing or checking a thesis | versioned thesis baseline, observable assumptions, red lines, next check |
| `DRIFT` | Comparing two thesis snapshots | evidence-linked improved/unchanged/weakened decisions |

If the company, security, market, decision date, research horizon, or intended audience is missing, ask only for the missing fields that materially change the work. Never infer the user's risk tolerance, portfolio size, cost basis, tax status, or authority to trade.

## Mandatory workflow

1. Record the current date and a data cutoff. Live market, filing, management, regulatory, and price claims require current authoritative verification.
2. Grade source sufficiency `A`, `B`, or `C` using [workflow.md](references/workflow.md). A lower grade limits the conclusion; it does not automatically make the company good or bad.
3. Build a source register before drafting. Prefer filings, exchange disclosures, investor-relations material, and regulators. Search snippets are discovery only.
4. For every material financial metric, capture period, currency, unit, accounting basis, primary value, independent secondary value, retrieval date, and any reconciliation note.
5. Use deterministic arithmetic for material calculations. `scripts/financial_checks.py` may validate market capitalization, source differences, and percentage changes without network access. Use the existing `dcf-model` or `comps-analysis` Skill for full valuation models.
6. Separate facts, calculations, assumptions, inferences, and recommendations. An estimated value cannot silently become a reported fact.
7. Run an explicit bear case and failure-path review. State what would falsify the thesis, which signals are leading versus lagging, and what evidence is still missing.
8. Before a memo is shareable, validate the evidence ledger with `scripts/validate_evidence_ledger.py`. A `revise` or `block` verdict must remain visible.
9. For `TRACK` and `DRIFT`, compare evidence and assumptions, not prose. Price movement alone changes valuation context, not the business thesis.

Read [workflow.md](references/workflow.md) for the staged method and output contract. Read [deep-research-gate.md](references/deep-research-gate.md) only when a user requests a paid, long-running, or dedicated Deep Research service. Read [source-attribution.md](references/source-attribution.md) when reviewing provenance or redistribution.

## Hard boundaries

- No brokerage login, transaction, order suggestion tailored to the user, portfolio mutation, automated monitoring daemon, paid database access, credential use, or provider call without a separate exact authorization and platform permission.
- Do not use celebrity or living-investor impersonation as evidence or authority. Methods may be described neutrally and attributed.
- Do not promise returns or treat repository backtests, screenshots, or historical performance as future evidence.
- Do not use stale prices, market caps, management roles, filings, laws, or regulations without current verification.
- Do not write to a fixed home-directory report path. Use the user-approved project output path.
- Do not run upstream installers or copy upstream Skills into Live. This Skill remains a staging candidate until separately reviewed and promoted Portable-first.

## Delivery

Return:

1. decision question and data cutoff;
2. source sufficiency grade and source register;
3. verified facts and reconciled metrics;
4. business quality, financial quality, management/capital allocation, industry, and valuation analysis;
5. bear case, failure paths, disconfirming evidence, and unknowns;
6. thesis baseline or drift table when applicable;
7. evidence-ledger verdict: `pass`, `revise`, or `block`;
8. a prominent statement that the work is research support, not personalized investment advice.

<!-- PAISHU_META updated_at=2026-08-26T09:30+08:00 last_verified_at=2026-08-26T09:30+08:00 authority_scope=project source_hash=sha256:83d61e57f9068a3102af2a53e5ef6403ed143ea78ac51382c683b93e9e1755c3 freshness_status=intake-candidate supersedes=none -->

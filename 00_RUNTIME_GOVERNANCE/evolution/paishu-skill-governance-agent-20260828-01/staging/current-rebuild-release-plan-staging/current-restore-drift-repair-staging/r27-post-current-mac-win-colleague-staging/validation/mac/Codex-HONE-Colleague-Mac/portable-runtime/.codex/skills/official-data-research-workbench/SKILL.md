---
name: official-data-research-workbench
description: Plan and review source-backed research using official public statistics and institutional datasets such as national statistics bureaus, government open-data portals, industry regulators, World Bank, IMF, OECD, UN, central banks, customs, and recognized industry associations. Use when <UserName> needs data to prove a scheme, report, proposal, market judgment, policy claim, industry trend, regional comparison, or KPI assumption; it does not grant website login, paid database access, API credentials, scraping authority, or automatic data export.
metadata:
  active_route: "<UserName> Source Route"
  activation: "explicit-or-owner-selected"
  owner: "paihang-cdo-agent"
---

# Official Data Research Workbench

Use this skill to turn a business or content claim into a bounded official-data research plan and evidence packet. It is a research workbench, not a connector, crawler, login agent, paid-data license, or data-access grant.

## Start With The Decision

Capture:

- the claim or decision the data must prove;
- audience, geography, industry, period, and comparison baseline;
- required precision: directional proof, estimate, formal report, or investment-grade evidence;
- accepted source classes and excluded sources;
- whether the output needs citations, tables, charts, or a data evidence card.

If the task is a <UserName> file, proposal, report, deck, article, or decision memo, apply the data-proof rule: use data for important judgments, but avoid numeric clutter.

## Source Priority

Prefer primary and official sources:

1. National, provincial, municipal, or regional statistics offices.
2. Government open-data portals and regulators.
3. Central banks, customs, tax, commerce, industry, transport, health, education, or labor authorities.
4. International institutions such as World Bank, IMF, OECD, UN, WTO, WHO, and ILO.
5. Recognized industry associations and exchange/public-company disclosures.
6. Secondary reports only when they clearly cite a primary source or when the task asks for market sentiment rather than official statistics.

Do not treat search snippets, unsourced charts, generated summaries, or old memory as source truth.

## Evidence Card

For every data point selected for final use, record:

- source name and URL or file path;
- publisher and publication date;
- dataset/table/report title;
- metric name and unit;
- geography, industry, population, time window, and statistical definition;
- extraction date;
- transformation or calculation performed;
- what conclusion it supports;
- caveats, missingness, and freshness limits.

If the source is not opened or inspected, mark it as a candidate source rather than evidence.

## Workflow

1. Define the claim-to-data map.
2. List candidate official sources and expected tables or endpoints.
3. Check whether browsing, local files, APIs, or connectors are available and authorized.
4. If source access is available, inspect the source and extract only the data needed for the claim.
5. Reconcile units, time windows, geography, definitions, and denominators.
6. Package a small set of high-signal proof points and caveats.
7. Hand off to CDO, Content Design, Office, CMO, CFO, CRO, or another owner as appropriate.

## Boundaries

- No provider login, paid database access, credential use, or account administration.
- No unbounded scraping, bulk download, anti-bot bypass, or rate-limit evasion.
- No personal data extraction unless a separate lawful basis and owner path exists.
- No invented ROI, market size, percentages, saved hours, rankings, or case results.
- No claim that a data point is official unless the source was actually verified.

When direct access is not available, return a source plan, query/API sketch, and evidence gaps instead of pretending the research ran.


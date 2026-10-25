---
name: public-statistics-data-adapter
description: Design and execute bounded read-only access plans for public statistics websites, open-data APIs, CSV/XLS downloads, and official dataset pages after the user or selected owner has named a source or data need. Use for national statistics bureau endpoints, government open data, World Bank/IMF/OECD/UN public APIs, and similar public datasets; it never grants login, credential access, paid-provider use, bulk scraping, anti-bot bypass, mutation, or data export beyond the approved task scope.
metadata:
  active_route: "<UserName> Source Route"
  activation: "explicit-or-owner-selected"
  owner: "paihang-cdo-agent"
---

# Public Statistics Data Adapter

Use this skill only after there is a concrete source, dataset, endpoint, or official-data need. It is a bounded read-only adapter pattern, not a standing connection to national databases or other websites.

## Capability Reality Check

Before accessing anything, state:

- target source and why it is relevant;
- allowed access method: web page, public API, CSV/XLS download, local file, or unexecuted query plan;
- whether authentication, payment, cookies, or provider account action would be required;
- row/date/geography/result limits;
- expected output format and where data will be used;
- privacy, copyright, redistribution, and citation constraints.

If authentication, paid access, broad export, or account action is needed, stop and hand off to the proper owner. Do not ask for pasted credentials.

## Allowed Operations

- Open and inspect public pages or documentation.
- Read official API documentation and produce a bounded request plan.
- Execute a public read-only request only when the current tool surface and user authorization allow it.
- Download or parse a public file only within the named task scope.
- Normalize units, dates, regions, categories, and table fields.
- Produce a reproducible extraction note and evidence card.

## Forbidden Operations

- Login, paywall access, account administration, cookies, credential handling.
- Bulk crawling, mirror downloads, anti-bot bypass, or rate-limit evasion.
- Hidden background refresh, scheduled polling, or provider-side mutation.
- Upload, modify, delete, publish, or export data beyond the approved result.
- Personal data extraction or re-identification.
- Claiming source coverage, freshness, or official status without inspection.

## Access Plan Template

```text
Source:
Purpose:
Claim supported:
Access method:
Auth/payment required:
Scope limit:
Fields/metrics:
Time/geography:
Output:
Caveats:
Execution status: executed / not executed
```

## Execution Rules

1. Prefer official APIs or documented downloads over fragile page scraping.
2. Prefer the smallest source slice that supports the claim.
3. Preserve raw source identifiers, request URLs, parameters, and extraction date when available.
4. Validate units and definitions before using the data in a final file.
5. If the endpoint is unstable or documentation changed, refresh the official docs before execution.
6. If network/tool access is unavailable, return an unexecuted adapter plan and clearly mark it.

The selected owner, usually `paihang-cdo-agent`, decides whether the extracted data actually proves the business or content claim.


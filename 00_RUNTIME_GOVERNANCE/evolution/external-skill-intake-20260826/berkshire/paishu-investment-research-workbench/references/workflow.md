# Workflow and output contract

## 1. Intake

Lock the decision question, company/legal entity, ticker and exchange, audience, horizon, base currency, cutoff date, accepted source classes, and output path. Distinguish research for learning from a request for personalized action. If the user asks for a transaction or individualized allocation, stop at neutral research and hand off to the appropriate regulated human professional.

## 2. Source sufficiency

| Grade | Evidence available | Allowed conclusion |
|---|---|---|
| A | Current primary filings plus independent corroboration for material metrics and claims | Full research workflow, with residual uncertainty |
| B | Primary evidence is partial, stale, or only some material metrics have independent corroboration | Conditional analysis; identify claims that cannot pass release |
| C | Mostly secondary summaries, missing primary filings, or material facts cannot be reconciled | Research brief and evidence-gap list only; no confident valuation or action conclusion |

Information volume is not business quality. An A-grade company may be poor; a C-grade company may be promising but unverified.

## 3. Source register

For each source record: source ID, publisher, title, URL/path, source class, publication date, retrieval date, covered period, currency/unit, claim IDs, and caveats.

Priority:

1. regulator, exchange, statutory filing, audited report;
2. company investor relations and official management communication;
3. official statistics or recognized industry body;
4. high-quality secondary data that states methodology and links primary evidence;
5. commentary, news, and social material only for sentiment or a clearly attributed claim.

Two pages repeating the same upstream database are not independent sources. Reconcile GAAP/non-GAAP, fiscal/calendar year, restatements, split adjustments, ADR ratios, currency, consolidation scope, lease/debt definitions, and point-in-time versus period measures before comparing numbers.

## 4. Research stages

### Stage A: quality screen

Use normalized, sector-appropriate indicators to identify candidates requiring no further work. Hard thresholds are hypotheses, not universal laws; banks, insurers, REITs, cyclicals, early-stage firms, and acquisitive businesses need sector-specific treatment. A missing value is `unknown`, never a pass.

### Stage B: evidence packet

Collect business segments, financial statements and footnotes, cash conversion, balance-sheet resilience, dilution, capital allocation, competitive position, customers/suppliers, management incentives, litigation/regulation, and current valuation inputs. Map every material statement to source IDs.

### Stage C: deterministic checks

Use exact arithmetic for market cap, ratios, percentage changes, currency/unit conversions, and scenario outputs. Preserve the inputs and formula. Run:

```bash
python3 scripts/financial_checks.py market-cap --price 10.50 --shares 1000000 --reported 10500000
python3 scripts/financial_checks.py reconcile --values '{"filing":"100.0","provider":"100.8"}' --warn-pct 1 --block-pct 5
python3 scripts/financial_checks.py percent-change --old 100 --new 112
```

These commands validate arithmetic only. They do not validate that the input source is authentic, current, or correctly defined.

### Stage D: bull, base, bear, and failure paths

For each scenario record assumptions, supporting evidence, disconfirming evidence, leading indicators, probability as an explicit judgment rather than a measured fact, and consequences. Include at least:

- the strongest credible bear argument;
- how the business could fail operationally, financially, competitively, or through regulation;
- what a smart skeptic would dispute;
- what evidence would falsify the base thesis;
- which risks are reversible and irreversible.

### Stage E: valuation

Use existing Skills rather than embedding another valuation system:

- `financial-statement-analysis` for statement interpretation;
- `3-statement-model` for linked forecasts;
- `dcf-model` for intrinsic-value scenarios and sensitivities;
- `comps-analysis` for peer multiples and outlier checks.

The memo must show assumptions and sensitivities. A model output is not a price promise. When inputs are weak, return a range or state `not reliably calculable`.

### Stage F: thesis baseline and drift

A baseline contains 3-7 observable assumptions, red lines, valuation anchors, source IDs, cutoff date, and next review triggers. Preserve snapshots rather than overwriting history.

For drift, compare fixed dimensions: valuation anchor, core assumptions, red lines, management/capital allocation, and competitive position. Each dimension is `improved`, `unchanged`, `weakened`, or `insufficient evidence`. Non-unchanged decisions require new evidence. Separate price-only change from fundamental change.

### Stage G: pre-release audit

Create an evidence ledger using `references/evidence-ledger.example.json`, then run:

```bash
python3 scripts/validate_evidence_ledger.py evidence-ledger.json
```

`pass` requires every material metric to have period/unit/accounting context and two independent values within the warning threshold. A difference above the block threshold blocks release unless a primary-authority reconciliation is documented and independently reviewed. Random sampling may supplement this gate but cannot replace full checks for material metrics.

## 5. Output sections

1. Scope, cutoff, and source grade.
2. Executive conclusion with confidence and evidence limits.
3. Source register and reconciled metric table.
4. Business/financial/management/industry analysis.
5. Valuation assumptions, scenarios, and sensitivity.
6. Bear case, failure paths, and falsifiers.
7. Thesis baseline or drift analysis.
8. Evidence ledger verdict and unresolved blockers.
9. Research-only and no-personalized-advice boundary.

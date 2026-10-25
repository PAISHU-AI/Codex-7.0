# Decision Reporting

Read When: Turning governed data into a chart plan, dashboard, KPI report, or monthly/weekly business review.
Owner: `data-platform-workbench`.
Update Trigger: Audience, decision cadence, metric contract, data source, or visualization surface changes.
Validation: Reconcile every displayed metric to its declared source and denominator; verify chart/table output on the requested surface.

## Workflow

1. Define the audience, decision, cadence, period, comparison baseline, metric owner, and refresh boundary.
2. Lock metric formulas, grain, units, time zone, denominators, targets, exclusions, and known quality limits before choosing visuals.
3. Choose the smallest useful presentation: one chart, a KPI table, a dashboard, or an operating-review packet.
4. For each chart, bind the exact data fields, aggregation, encoding, sorting, units, and annotation purpose. Avoid decorative charts that do not support a decision.
5. Separate observed performance, interpretation, risks/opportunities, and proposed actions. Do not imply causality from a trend or correlation alone.
6. Include missing data, stale data, changed definitions, outliers, and reconciliation gaps as visible exceptions.
7. Hand off rendering to the applicable table/chart/report surface only after the data contract is validated.

## Output

Return the metric contract, source map, chart/dashboard layout, KPI or review table, evidence-bound commentary, actions with owners, and validation checklist.

## Source Intake Note

This mechanism consolidates owner-supplied PAI-zong-NB signals from `business-kpi-report`, `monthly-business-review`, `dashboard-reporting`, and `chart-production`; those near-duplicate Skills are not installed separately.

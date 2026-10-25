---
name: data-platform-workbench
description: Design and review provider-neutral analytical data platforms and workflows across local files, SQL engines, warehouses, lakehouses, analytics APIs, semantic layers, governed queries, metrics, AI/ML analytics, data quality, privacy, cost, lineage, and impact analysis. Use for CSV/Parquet/SQLite/PostgreSQL analytics, self-hosted or cloud data systems, BigQuery, Snowflake, Databricks, Redshift, Synapse, ClickHouse, or an undecided provider; first inspect the data, client, connector, credentials, and authority actually available, and do not use for OLTP schema migrations or imply remote data access from skill instructions alone.
---

# Data Platform Workbench

Turn an analytical question into a governed and reproducible data workflow without assuming a warehouse, vendor, connector, or credential that Codex does not have.

## Start With Capability Reality

Inventory:

- authorized local files, schemas, databases, notebooks, and code;
- installed SQL/warehouse clients and SDKs;
- callable MCP servers, plugins, connectors, and APIs;
- authenticated identities, data scopes, and permitted outputs;
- compute/billing owner, region, privacy, retention, and export constraints.

Classify dependencies as `available-and-authorized`, `available-not-authorized`, `missing`, or `unknown`. A skill supplies a workflow, not data access. When a remote adapter is absent, use local/synthetic data or return an unexecuted query and validation plan.

Read [provider-contract.md](references/provider-contract.md) before loading a provider-specific reference.
Read [decision-reporting.md](references/decision-reporting.md) when metrics must become a chart, dashboard, KPI report, or operating review.
Read [training-data-curation.md](references/training-data-curation.md) when preparing text, image, video, or audio corpora for model training or evaluation.

## Action Tiers

| Tier | Examples | Default behavior |
|---|---|---|
| A — Design / metadata | analytical contract, schema review, metric definition, query plan, approved metadata inspection | Proceed with minimal scope and evidence |
| B — Data read or paid compute | local/remote query, report, lineage traversal, analytical model inference | Require explicit source, purpose, privacy basis, result boundary, and cost/row/byte limit |
| C — Remote mutation | enable service, create dataset/table/view/model, load/export data, schedule work, change retention | Preview exact target and idempotent plan; obtain explicit approval |
| D — Privilege or destructive change | IAM change, overwrite/drop/delete, broad export, unbounded sensitive access | Require fresh exact confirmation and refuse unnecessary exposure |

Read-only operations can still cost money or expose sensitive data.

## Workflow

### 1. Define the analytical contract

Capture the business question and decision, metric definitions, dimensions, grain, time zone, date window, filters, comparison baseline, freshness, expected volume, owners, known quality limits, privacy classification, audience, retention, and requested stage.

Treat identifiers as scope, not proof of access. Never request pasted credentials.

### 2. Select the data context

Choose among local processing, operational read replica, warehouse, lake/lakehouse, semantic/metrics layer, analytics API, or federated query based on:

- source ownership and update pattern;
- latency and concurrency;
- compute, scan, storage, egress, and operating cost;
- governance, residency, tenant isolation, and retention;
- connector availability in the current Codex runtime;
- portability and reproducibility.

Keep OLTP constraints, indexes, transactions, and migrations with `database-pro`. Keep repeated text extraction with `structured-text-pipeline`. Keep report visualization with the applicable data-visualization or document skill.

### 3. Design queries and metrics safely

Before execution:

- inspect authorized schema, partitioning, clustering/indexing, and freshness metadata;
- specify engine, location, compute/billing context, and result destination;
- use explicit columns, bounded dates/results, partition filters, parameters, and dry-run/plan estimates when supported;
- set bytes, rows, duration, concurrency, or spend limits;
- prefer aggregates or redacted outputs over raw personal, regulated, secret, or tenant data;
- state null, duplicate, late-arrival, time-zone, attribution, and denominator assumptions;
- verify metric/dimension compatibility and reconcile important totals to a source baseline.

### 4. Govern analytical AI/ML

For forecasting, anomaly detection, key-driver analysis, classification, generation, or other analytical models:

- verify the actual engine/function/model, region, data-transfer behavior, and cost;
- define baseline, holdout, leakage checks, protected slices, calibration, and acceptance thresholds;
- record training/inference data scope and reproducible configuration;
- label generated explanations or text as model output rather than source truth;
- require paid-compute approval before execution.

### 5. Map lineage and impact

For a focal dataset, table, report, metric, model, or field:

1. Normalize identity and granularity.
2. Record systems, environments, locations, direction, depth, result cap, and collection time.
3. Traverse upstream and downstream separately when an authorized tool supports it.
4. Separate observed nodes/links from inferred workflow meaning.
5. Report sources, transformations, focal asset, consumers, gaps, cycles, truncation, and confidence.
6. Include reproducibility metadata and distinguish lineage summary from downstream blast-radius analysis.

Do not broaden cross-project, cross-region, date, or export scope without approval. If no lineage connector exists, return the neutral query plan and mark it unexecuted.

### 6. Apply a provider adapter only when selected

Load a provider reference only when explicitly selected or proven by project evidence. For Google data products, read [provider-google.md](references/provider-google.md). For other engines/providers, refresh their official documentation and use the same provider contract.

### 7. Validate and package

Return the relevant subset:

- capability and authority matrix;
- analytical/metric contract;
- source, semantic, and lineage map;
- schema/query/report design;
- privacy, access, location, retention, and cost controls;
- data-quality, reconciliation, model, and reproducibility checks;
- implementation plan with Tier B/C/D gates;
- observed/redacted result or explicitly unexecuted artifact.

Never claim a query ran, data is complete, lineage is exhaustive, or a metric is compatible without observed evidence.

## Source Record

Read [source-attribution.md](references/source-attribution.md) when auditing origin, license, redistribution, retained mechanisms, or the migration from the former Google-only skill.

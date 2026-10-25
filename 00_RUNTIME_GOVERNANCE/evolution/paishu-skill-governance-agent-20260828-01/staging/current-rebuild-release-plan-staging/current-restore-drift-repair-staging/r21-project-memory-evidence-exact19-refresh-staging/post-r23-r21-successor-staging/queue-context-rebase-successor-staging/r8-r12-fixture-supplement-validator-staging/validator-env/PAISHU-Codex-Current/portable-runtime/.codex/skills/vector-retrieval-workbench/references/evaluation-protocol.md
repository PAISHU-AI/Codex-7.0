# Retrieval Evaluation Protocol

## Frozen inputs

Pin corpus, query set, relevance judgments, embedding model/revision, dimension,
normalization, distance, top-k, filters, tenants, hardware, concurrency, warmup, and index
parameters.

## Minimum metrics

- quality: recall@k against exact search; MRR/nDCG when ranked relevance applies;
- filters: filtered recall and false cross-tenant results;
- performance: build time, p50/p95/p99, throughput, RAM/disk;
- lifecycle: add/update/delete, read-after-write, persistence/restart, backup/restore;
- governance: freshness, embedding-version drift, location, privacy, replacement/export.

## Failure cases

Test dimension and metric mismatch, missing or stale IDs, duplicate IDs, filter drift,
deleted records, empty results, service restart, partial write, provider outage, and tenant
isolation. Never trade a hidden correctness regression for latency.


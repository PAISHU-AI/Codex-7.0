# Grounding and Evaluation Flywheel

Read When: The Agent uses RAG, grounded generation, private corpora, model-based grading, or an iterative evaluation program.

## Grounding Lifecycle

Define the full lifecycle before choosing a provider:

1. **Source** — approved corpus, ownership, authority, privacy, retention, and deletion.
2. **Prepare** — parsing, chunking, metadata, stable IDs, deduplication, and versioning.
3. **Index** — embedding/model assumptions, index configuration, tenant isolation, refresh, and cost.
4. **Retrieve** — query construction, filters, top-k, hybrid/reranking, context budget, and no-result behavior.
5. **Generate** — citation/provenance format, abstention, conflicting evidence, prompt/tool boundaries, and output policy.
6. **Operate** — freshness, invalidation, re-index/delete triggers, access reviews, tracing, and incident response.

Measure retrieval coverage, precision/relevance, grounding/citation quality, unsupported claims, latency, cost, and access-policy violations. Retrieval, generation, import, and deletion are separate authorized actions.

## Evaluation Flywheel

Use a traceable five-stage loop:

1. **Prepare** — freeze a versioned manifest with task IDs, inputs, expected behavior, protected cases, dataset lineage, splits, and configuration hash.
2. **Infer** — execute only with compute/data approval; record provider/model/runtime, prompt/tool versions, run ID, latency, cost, and errors.
3. **Grade** — prefer deterministic checks; document rubric, judge configuration, calibration, uncertainty, and human-review sampling for model graders.
4. **Analyze** — report aggregate and slice metrics, critical failures, regressions, variance, cost, latency, and excluded/failed cases.
5. **Optimize** — change one declared variable, rerun the frozen evaluation, and accept only improvement above the noise threshold and regression floors.

Keep development/tuning examples separate from held-out evaluation. Never fabricate scores, silently drop failures, or claim improvement without recorded comparison outputs.

## Deliverables

- corpus and access contract;
- retrieval/generation architecture and failure modes;
- frozen evaluation manifest and data lineage;
- grader/rubric contract;
- scorecard with slices, uncertainty, cost, and latency;
- accepted/rejected change decision and next experiment.

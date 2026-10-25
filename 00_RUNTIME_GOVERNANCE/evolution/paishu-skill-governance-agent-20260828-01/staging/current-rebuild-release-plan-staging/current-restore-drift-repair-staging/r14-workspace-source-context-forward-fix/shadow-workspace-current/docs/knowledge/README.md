# Knowledge Docs

## Read When

Before changing local knowledge-base workflow, category rules, or knowledge-skill compilation policy.

## Owner

Project assistant + Knowledge Base Architect.

## Update Trigger

New knowledge workflow docs are added, moved, or superseded.

## Validation

`.ai_project.md` and `docs/INDEX.md` point to active knowledge docs.

This folder stores durable documentation for `knowledge-retrieval/` and related knowledge-base compilation workflows.

Start with `paishu-knowledge-os-2.0.md` for the current authority-first typed
knowledge, hybrid retrieval and context-compilation architecture. It separates
A1 source readiness from A2 deployed runtime activation.

Use `knowledge-os-2-legacy-coverage.md` and its JSON review queue for the
source-backed manual migration of pre-2.0 metadata; they never authorize or
perform automatic typing. Use `knowledge-os-2-production-benchmark.md` and the
30-question JSONL dataset for offline benchmark structure validation; do not
report Recall@5, MRR, NDCG, or other production metrics until human relevance
labels and a separately authorized runtime evaluation exist.

Start with `knowledge-skill-closed-loop-run-card.md` when deciding whether a
task should stop at governed source assets, use structured extraction, publish
to the current default text collection `paishu-global-v4-siliconflow-qwen3-text06b`, ground content production, or compile an installable
knowledge `.skill`.

For the platform-matrix ecommerce domain, read
`ecommerce-platform-matrix-knowledge-base.md` and enter retrieval through
`knowledge-retrieval/09_RAG_MATERIALS/ecommerce-operations-hub/`.

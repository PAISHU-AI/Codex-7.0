# Knowledge OS 2.0 Production Benchmark

Read When: evaluating Knowledge OS 2.0 retrieval quality or preparing a provider-authorized benchmark run.
Knowledge Base Owner: PAISHU.
Operational Stewards: PAISHU Knowledge Steward + Quality owner.
Update Trigger: retrieval modes, governance filters, corpus authority, or benchmark labels change.
Validation: `python3 -B scripts/validate_knowledge_os_2_benchmark.py`.

The frozen dataset contains at least 30 real-work questions across exact IDs,
paraphrases, relationships, effective-time conflicts, access boundaries,
no-result cases and embedding failure. This version freezes structure and user
questions only. Ground-truth relevance labels remain `pending_human_label` and
all production metrics remain `not_run`.

The offline validator performs no network call, embedding, search, re-index or
database write. Recall@5, MRR/NDCG, traceability and violation rates may be
reported only after source-backed human labels and a separately authorized
runtime evaluation exist. Unit tests and route receipts cannot substitute for
production metrics.

Dataset: `services/paishu-vector-knowledge-service/evals/knowledge-os-2-production-benchmark-v1.jsonl`.

<!-- PAISHU_META updated_at=2026-09-17T22:16:41+08:00 last_verified_at=2026-08-13T01:20+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

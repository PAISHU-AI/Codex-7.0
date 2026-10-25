# Vector Retrieval Plan Contract

Use schema `paihang-vector-retrieval-plan/v1`.

```json
{
  "schema_version": "paihang-vector-retrieval-plan/v1",
  "mode": "ANN_EVAL",
  "corpus": {"sha256": "sha256:...", "count": 1000},
  "queries": {"sha256": "sha256:...", "count": 100},
  "relevance": {"sha256": "sha256:...", "method": "judged"},
  "embedding": {"model": "model-id", "revision": "pinned", "dimension": 384, "normalized": true, "distance": "cosine"},
  "baseline": {"kind": "exact", "artifact_sha256": "sha256:..."},
  "adapter": {"name": "faiss", "availability": "available-unauthorized", "location": "local"},
  "commands": [{"command": "...", "effects": [], "executed": false}],
  "evaluation": {"metrics": ["recall_at_k", "p95_ms", "filter_recall"], "floors": {"recall_at_k": 0.95}, "stop_condition": "explicit"},
  "lifecycle": {"freshness": "tested", "persistence": "tested", "delete_semantics": "tested", "tenant_isolation": "tested", "replacement": "documented"},
  "authorization": {"downloads": false, "auth": false, "data_leaves_device": false, "spend": false, "remote_mutation": false},
  "observed_result": "UNEXECUTED"
}
```

The exact baseline and relevance set must be frozen before an ANN candidate is scored.


# Search Content Brief v1

```json
{
  "schema_version": "search-content-brief/v1",
  "status": "ready",
  "asset": "support/article-password-reset",
  "audience": "existing account owners",
  "primary_intent": "recover access safely",
  "target_market": "global English",
  "source_date": "2026-07-18",
  "verified_sources": [
    {"id": "S1", "reference": "official/account-recovery", "last_checked": "2026-07-18"}
  ],
  "query_clusters": [
    {"id": "Q1", "intent": "troubleshooting", "questions": ["How do I reset my password?"]}
  ],
  "entities": ["account", "password reset", "recovery email"],
  "content_gaps": [
    {"id": "G1", "gap": "No recovery-email delay guidance", "source_ids": ["S1"]}
  ],
  "page_plan": [
    {"section": "Reset steps", "purpose": "Complete the task", "source_ids": ["S1"]}
  ],
  "internal_links": [],
  "structured_data_candidates": [],
  "technical_handoff": [],
  "measurement_plan": ["baseline relevant impressions", "track successful next actions"],
  "risks": []
}
```

Statuses are `needs-input`, `needs-review`, and `ready`. A `ready` brief still requires the
content owner and technical owner to implement and validate their respective changes.


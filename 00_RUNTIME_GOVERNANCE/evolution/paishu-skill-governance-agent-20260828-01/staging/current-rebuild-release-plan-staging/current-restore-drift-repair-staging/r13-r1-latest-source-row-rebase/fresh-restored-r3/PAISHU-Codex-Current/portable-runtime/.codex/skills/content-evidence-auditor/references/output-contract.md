# Content Evidence Audit v1

```json
{
  "schema_version": "content-evidence-audit/v1",
  "artifact_id": "article-v7",
  "scope": "Public product explainer",
  "audit_status": "complete",
  "release_decision": "revise",
  "sources": [
    {
      "id": "S1",
      "reference": "https://example.com/official-source",
      "source_class": "official",
      "published_at": "2026-06-01",
      "last_checked": "2026-07-18"
    }
  ],
  "claims": [
    {
      "id": "C1",
      "text": "The feature is available in all regions.",
      "claim_type": "fact",
      "risk": "medium",
      "verdict": "qualified",
      "source_ids": ["S1"],
      "replacement": "The feature is available in the regions listed by the provider."
    }
  ],
  "blockers": [],
  "unresolved": [],
  "required_expert_reviews": [],
  "recheck_trigger": "provider availability page changes"
}
```

`audit_status` is `needs-input` or `complete`. `release_decision` is `pass`, `revise`, or
`block`. A complete audit may validly block release; the decision describes the content,
not whether the audit process finished.


# Brand Voice Contract v1

Use this JSON shape when the voice system must pass between tools, writers, or review
stages. Human-readable documents may use the same fields as headings.

```json
{
  "schema_version": "brand-voice-contract/v1",
  "brand": "Example Brand",
  "scope": "Public product education in Chinese",
  "status": "ready",
  "approved_sources": [
    {"id": "S1", "reference": "approved/about-v3", "rights_status": "approved"},
    {"id": "S2", "reference": "approved/newsletter-12", "rights_status": "approved"}
  ],
  "core_invariants": [
    {"id": "V1", "rule": "Lead with the user's concrete situation.", "source_ids": ["S1"]},
    {"id": "V2", "rule": "Qualify performance claims.", "source_ids": ["S1", "S2"]},
    {"id": "V3", "rule": "Use direct verbs and restrained adjectives.", "source_ids": ["S2"]}
  ],
  "channel_overlays": [],
  "forbidden_patterns": ["unsupported superlatives"],
  "scorecard": [
    {"id": "C1", "criterion": "Evidence discipline", "weight": 0.5, "blocker": true},
    {"id": "C2", "criterion": "Reader relationship", "weight": 0.5, "blocker": false}
  ],
  "holdout_tests": [
    {"id": "H1", "result": "pass", "evidence": "approved sample ranked above counterexample"},
    {"id": "H2", "result": "pass", "evidence": "email overlay preserved core rules"}
  ],
  "unknowns": [],
  "version": "1.0.0",
  "approval_owner": "brand lead"
}
```

Statuses:

- `needs-input`: material authority or source evidence is absent.
- `needs-review`: a complete draft exists but rights, weights, conflicts, or tests need review.
- `ready`: the contract passes the machine and human gates.


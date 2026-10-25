# Multilingual Transcreation Packet v1

Use this JSON shape when writing, review, design, implementation, or publication stages
need a meaning-locked multilingual handoff.

```json
{
  "schema_version": "transcreation-governance/v1",
  "project_id": "TR-021",
  "source_locale": "zh-CN",
  "target_locale": "en-US",
  "market": "United States",
  "channel": "product education page",
  "status": "ready",
  "approved_sources": [
    {"id": "S1", "reference": "approved/source-v3"}
  ],
  "claims": [
    {"id": "C1", "source_wording": "A governed review path reduces ambiguity.", "target_wording": "A governed review path can reduce ambiguity.", "status": "qualified", "source_ids": ["S1"]}
  ],
  "units": [
    {"id": "U1", "source_text": "One owner, one review path.", "target_text": "One accountable owner. One clear review path.", "treatment": "adapted", "claim_ids": ["C1"]}
  ],
  "glossary": [
    {"source_term": "审核责任人", "target_term": "accountable review owner", "status": "approved"}
  ],
  "deltas": [
    {"unit_id": "U1", "kind": "intentional", "rationale": "Added explicit accountability for target-market clarity.", "approved_by": "brand owner"}
  ],
  "reviews": [
    {"gate": "language", "status": "passed", "evidence": "native reviewer approved"},
    {"gate": "brand", "status": "passed", "evidence": "voice contract checked"},
    {"gate": "domain", "status": "passed", "evidence": "operations owner approved"}
  ],
  "unknowns": [],
  "version": "1.0.0",
  "approval_owner": "localization lead"
}
```

Statuses:

- `needs-input`: source authority, locale brief, terminology, or review ownership is missing.
- `needs-review`: a target artifact exists but semantic or local review remains open.
- `ready`: the packet passes machine checks and named human review gates.


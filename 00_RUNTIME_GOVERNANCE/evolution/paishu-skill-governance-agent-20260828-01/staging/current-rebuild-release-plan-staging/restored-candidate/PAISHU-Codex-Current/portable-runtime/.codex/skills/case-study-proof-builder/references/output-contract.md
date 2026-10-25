# Case Study Proof Packet v1

Use this JSON shape when research, writing, sales, design, review, or publication stages
need a claim-locked case handoff.

```json
{
  "schema_version": "case-study-proof/v1",
  "case_id": "CASE-017",
  "title": "Reducing Review Ambiguity in a Regional Operations Team",
  "subject_display": "Regional services company",
  "audience": "Operations leaders",
  "status": "ready",
  "consent_status": "approved",
  "anonymized": true,
  "sources": [
    {"id": "S1", "reference": "approved/interview-1"},
    {"id": "S2", "reference": "approved/metrics-export"}
  ],
  "baselines": [
    {"id": "B1", "metric": "review cycle", "value": 5, "unit": "days", "timeframe": "2026-Q1", "source_ids": ["S2"]}
  ],
  "interventions": [
    {"id": "I1", "action": "Defined one accountable review owner.", "owner": "operations team", "timeframe": "2026-Q2", "source_ids": ["S1"]}
  ],
  "outcomes": [
    {"id": "O1", "metric": "review cycle", "baseline_id": "B1", "result_value": 3, "unit": "days", "timeframe": "2026-Q2", "source_ids": ["S2"], "attribution": "contributing"}
  ],
  "claims": [
    {"id": "C1", "text": "The workflow contributed to a shorter measured review cycle.", "status": "qualified", "source_ids": ["S1", "S2"]}
  ],
  "quotes": [],
  "variants": ["full-case", "one-page-summary"],
  "approvals": [
    {"gate": "evidence", "status": "passed", "evidence": "metrics reconciled"},
    {"gate": "rights", "status": "passed", "evidence": "release approved"},
    {"gate": "editorial", "status": "passed", "evidence": "case v1 approved"}
  ],
  "unknowns": [],
  "version": "1.0.0",
  "approval_owner": "case-study owner"
}
```

Statuses:

- `needs-input`: evidence, baseline, identity, or release authority is materially missing.
- `needs-review`: the case is complete but proof, rights, or editorial approval remains open.
- `ready`: the packet passes the machine contract and named human approval gates.


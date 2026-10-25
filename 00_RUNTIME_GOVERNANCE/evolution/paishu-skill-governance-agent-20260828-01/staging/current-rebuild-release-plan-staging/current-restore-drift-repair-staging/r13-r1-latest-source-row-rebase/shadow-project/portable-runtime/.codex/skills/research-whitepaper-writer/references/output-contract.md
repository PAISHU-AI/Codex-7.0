# Research Whitepaper Packet v1

Use this JSON shape when research, drafting, review, formatting, or publication stages need
a machine-checkable handoff.

```json
{
  "schema_version": "research-whitepaper/v1",
  "title": "Operational AI Adoption: Evidence and Boundaries",
  "research_question": "Which operating practices improve adoption without weakening review?",
  "audience": "Operations leaders",
  "scope": "Desk research, 2024-2026, selected public and approved internal sources",
  "status": "ready",
  "sources": [
    {"id": "S1", "reference": "official/report-2026", "source_type": "official"},
    {"id": "S2", "reference": "internal/research-note-7", "source_type": "internal"}
  ],
  "claims": [
    {"id": "C1", "text": "Defined review ownership reduces release ambiguity.", "status": "supported", "source_ids": ["S1"], "section_id": "findings"},
    {"id": "C2", "text": "Local controls remain necessary for sensitive workflows.", "status": "supported", "source_ids": ["S1", "S2"], "section_id": "findings"},
    {"id": "C3", "text": "Adoption guidance must match the evidence scope.", "status": "qualified", "source_ids": ["S2"], "section_id": "conclusion"}
  ],
  "methodology": {
    "approach": "Bounded desk-research synthesis",
    "inclusion_criteria": ["authoritative or approved source", "date and scope available"],
    "exclusion_criteria": ["unverifiable summary"],
    "limitations": ["Source set is not a systematic review."]
  },
  "sections": [
    {"id": "executive-summary", "title": "Executive Summary"},
    {"id": "method", "title": "Method"},
    {"id": "findings", "title": "Findings"},
    {"id": "limitations", "title": "Limitations"},
    {"id": "conclusion", "title": "Conclusion"}
  ],
  "figures": [],
  "reviews": [
    {"gate": "evidence", "status": "passed", "evidence": "claim ledger reviewed"},
    {"gate": "subject-matter", "status": "passed", "evidence": "domain owner approved"},
    {"gate": "editorial", "status": "passed", "evidence": "approved manuscript v1"}
  ],
  "unknowns": [],
  "version": "1.0.0",
  "approval_owner": "research lead"
}
```

Statuses:

- `needs-input`: the research question, source set, or method is materially incomplete.
- `needs-review`: a complete packet exists but one or more review gates remain open.
- `ready`: the packet passes the machine contract and named human review gates.


# Podcast Production Packet v1

Use this JSON shape when research, recording, editing, packaging, review, or publication
stages need one provider-neutral episode contract.

```json
{
  "schema_version": "podcast-production/v1",
  "show": "Operational Practice",
  "episode_id": "EP-012",
  "title": "How Review Ownership Changes the Work",
  "objective": "Help operations leaders define one accountable review path.",
  "audience": "Operations leaders",
  "format": "host-and-guest interview",
  "duration_minutes": 30,
  "status": "release-ready",
  "guest_release": "approved",
  "sources": [
    {"id": "S1", "reference": "official/research-note"},
    {"id": "S2", "reference": "approved/guest-brief"}
  ],
  "claims": [
    {"id": "C1", "text": "Named ownership reduces review ambiguity.", "status": "qualified", "source_ids": ["S1"]}
  ],
  "segments": [
    {"id": "SEG1", "title": "Opening and context", "start_min": 0, "end_min": 4, "owner": "host"},
    {"id": "SEG2", "title": "Guest experience and counterpoints", "start_min": 4, "end_min": 24, "owner": "host and guest"},
    {"id": "SEG3", "title": "Practical synthesis and close", "start_min": 24, "end_min": 30, "owner": "host"}
  ],
  "rights_items": [
    {"id": "R1", "asset": "guest recording and approved clips", "use": "episode and promotion", "status": "cleared"}
  ],
  "chapters": [
    {"title": "Why ownership matters", "start_min": 0},
    {"title": "Practical operating pattern", "start_min": 12}
  ],
  "assets": ["transcript", "show-notes", "chapter-map"],
  "reviews": [
    {"gate": "research", "status": "passed", "evidence": "claim ledger reviewed"},
    {"gate": "rights", "status": "passed", "evidence": "release recorded"},
    {"gate": "editorial", "status": "passed", "evidence": "episode cut approved"},
    {"gate": "accessibility", "status": "passed", "evidence": "transcript reviewed"}
  ],
  "unknowns": [],
  "version": "1.0.0",
  "approval_owner": "podcast editor"
}
```

Statuses:

- `needs-input`: objective, source, participant, rights, or production information is missing.
- `needs-review`: the packet exists but a required decision remains open.
- `production-ready`: research, consent, rundown, and production gates pass before recording.
- `release-ready`: final assets and release review gates pass after production.


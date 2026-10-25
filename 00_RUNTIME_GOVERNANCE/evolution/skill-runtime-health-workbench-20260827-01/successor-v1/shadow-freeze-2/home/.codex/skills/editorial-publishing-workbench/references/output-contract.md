# Editorial Publish Packet v1

```json
{
  "schema_version": "editorial-publish-packet/v1",
  "status": "approved",
  "artifact_id": "newsletter-42",
  "version": "sha256:example",
  "source_ref": "deliverables/newsletter-42.html",
  "owner": "editorial lead",
  "channel": "email newsletter",
  "release_window": "2026-07-19T09:00:00+08:00",
  "checks": {
    "evidence": {"status": "pass", "evidence": "audit EA-42"},
    "rights": {"status": "pass", "evidence": "asset register AR-8"},
    "legal": {"status": "not-applicable", "evidence": "no regulated claim"},
    "accessibility": {"status": "pass", "evidence": "preview QA"},
    "metadata": {"status": "pass", "evidence": "subject and sender approved"},
    "links": {"status": "pass", "evidence": "12 links checked"},
    "preview": {"status": "pass", "evidence": "desktop and mobile preview"}
  },
  "approvals": [
    {"role": "editorial", "approver": "named owner", "status": "approved", "at": "2026-07-18T18:00:00+08:00"}
  ],
  "blocking_issues": [],
  "rollback": {"owner": "channel operator", "trigger": "wrong version or broken link", "action": "unpublish and restore prior approved item"},
  "publish_action": {"mode": "local-packet", "authorized": false, "provider": ""},
  "publication_receipt": null
}
```

Statuses: `draft`, `needs-review`, `approved`, `published`, `blocked`. Check statuses:
`pending`, `pass`, `fail`, `not-applicable`.


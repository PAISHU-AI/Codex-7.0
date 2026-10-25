# Cross-artifact consistency defect report

Return `brand-consistency-defect-report/v1`.

```json
{
  "schema": "brand-consistency-defect-report/v1",
  "identity_lock_digest": "verified sha256",
  "artifacts": [
    {
      "artifact_id": "stable ID",
      "version_or_hash": "known version or hash",
      "context": "target use",
      "evidence_ref": "inspectable reference"
    }
  ],
  "defects": [
    {
      "defect_id": "BCD-001",
      "severity": "blocker|high|medium|low",
      "affected_artifact_ids": [],
      "violated_lock_rule": "exact rule or controlled element",
      "evidence": "observable difference with references",
      "confidence": "high|medium|low",
      "owner": "CBO|Content Design|Multimedia|Office/file owner",
      "required_action": "bounded correction request",
      "retest": "comparison needed after correction"
    }
  ],
  "allowed_variations_confirmed": [],
  "unknowns": [],
  "merge_recommended": false,
  "status": "complete|waiting_input|manual_check",
  "mutation_authority": false
}
```

Use stable defect IDs within one report revision. Preserve prior IDs on retest;
mark a defect resolved only when the corrected artifact evidence passes the same
lock comparison. An empty defect list is valid. If the capability adds no
repeatable value beyond the current owners' QA, set `merge_recommended=true`.


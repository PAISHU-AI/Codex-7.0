# Schema · Optimization Log v1.2

Standard and Pro runs must emit JSON so the bundled validator can check gate discipline.
Field names below are normative; extra evidence fields are allowed.

```json
{
  "schema_version": "1.2",
  "run": {
    "doc_name": "string",
    "scoring_criterion": "string",
    "metric_direction": "higher_is_better",
    "minimum_effect": 0.02,
    "train_size": 30,
    "heldout_size": 20,
    "test_slice_size": 0,
    "round_budget": 5,
    "source_doc_sha256": "64 lowercase hex characters",
    "evaluation_manifest": {
      "task_manifest_sha256": "64 lowercase hex characters",
      "evaluator_version": "string",
      "harness_version": "string",
      "model_config_sha256": "64 lowercase hex characters",
      "seeds": [11, 29, 47],
      "protected_metrics": {"safety_pass_rate": 1.0},
      "critical_task_ids": ["task-007"]
    }
  },
  "rounds": [
    {
      "round": 1,
      "source_doc_sha256": "64 lowercase hex characters",
      "candidate_doc_sha256": "64 lowercase hex characters",
      "candidate_artifact": "relative/or/absolute/path",
      "edits": [
        {
          "id": "edit-001",
          "op": "add",
          "rule": "operational rule text",
          "targets_symptom": "failure-cluster",
          "expected_effect": "measurable expectation"
        }
      ],
      "heldout_before": 0.41,
      "heldout_after": 0.79,
      "measured_gain": 0.38,
      "verdict": "accept",
      "reason": "gain clears threshold and regression checks pass",
      "heldout_reuse_count": 1,
      "rotation_recorded": false,
      "protected_metric_regressions": [],
      "new_critical_failures": []
    }
  ],
  "rejected_edit_log": [],
  "epochs": [],
  "final": {
    "final_doc_sha256": "64 lowercase hex characters",
    "doc_token_estimate": 900,
    "total_accepted": 1,
    "total_rejected": 0,
    "stop_condition": "budget_exhausted",
    "test_slice_score": null
  }
}
```

## Gate Invariants

- `minimum_effect` must be greater than zero.
- Accepted rounds require `measured_gain > minimum_effect`, no protected-metric
  regressions, and no new critical failures.
- `measured_gain` must equal `heldout_after - heldout_before` within numeric tolerance.
- Each round has 1–4 edits with stable IDs and valid add/delete/replace operations.
- Source and candidate hashes must be valid and different.
- Held-out reuse above 3 requires `rotation_recorded: true`.
- Final accepted/rejected totals must match round verdicts.

Validate:

```bash
python3 scripts/validate_optimization_log.py path/to/optimization-log.json
```

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**

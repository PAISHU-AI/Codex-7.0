# LLM Training Plan Contract

Use schema `paihang-llm-training-plan/v1`.

Required fields:

```json
{
  "schema_version": "paihang-llm-training-plan/v1",
  "profile": "POST_TRAIN",
  "goal": "bounded behavior target",
  "model": {"id": "model-id", "revision": "pinned"},
  "tokenizer": {"id": "tokenizer-id", "revision": "pinned"},
  "dataset": {"id": "dataset-id", "revision": "pinned", "license": "verified", "split_hashes": {"train": "sha256:...", "dev": "sha256:...", "test": "sha256:..."}},
  "compute": {"topology": "planned", "precision": "bf16", "budget_limit": "explicit"},
  "adapters": ["PEFT"],
  "commands": [{"command": "...", "effects": ["DOWNLOAD", "GPU"], "executed": false}],
  "checkpoint": {"format": "planned", "resume_test": "required", "retention": "bounded"},
  "evaluation": {"baseline": "frozen", "held_out": "frozen", "metrics": ["task_metric"], "protected_metrics": ["capability_regression"], "stop_condition": "explicit"},
  "authorization": {"downloads": false, "gpu": false, "auth": false, "spend": false, "remote_mutation": false},
  "observed_result": "UNEXECUTED"
}
```

Hashes may be `sha256:unknown` only while the plan is explicitly incomplete. A ready plan
must pin real revisions and split hashes before execution.


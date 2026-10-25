# Structured Output Plan Contract

Use schema `paihang-structured-output-plan/v1`.

```json
{
  "schema_version": "paihang-structured-output-plan/v1",
  "mode": "SCHEMA",
  "consumer": "bounded downstream consumer",
  "constraint": {"kind": "json-schema", "revision": "v1", "sha256": "sha256:..."},
  "fixtures": [{"id": "happy", "kind": "positive", "sha256": "sha256:..."}],
  "adapter": {"name": "none", "availability": "missing", "provider": "none"},
  "commands": [{"command": "...", "effects": [], "executed": false}],
  "evaluation": {"metrics": ["schema_valid_rate", "semantic_valid_rate"], "retry_limit": 0, "stop_condition": "explicit"},
  "authorization": {"downloads": false, "auth": false, "data_leaves_device": false, "spend": false, "remote_mutation": false},
  "observed_result": "UNEXECUTED"
}
```

Positive, negative, and adversarial fixtures are required. An adapter is not
`available-authorized` unless current tool and identity evidence proves it.


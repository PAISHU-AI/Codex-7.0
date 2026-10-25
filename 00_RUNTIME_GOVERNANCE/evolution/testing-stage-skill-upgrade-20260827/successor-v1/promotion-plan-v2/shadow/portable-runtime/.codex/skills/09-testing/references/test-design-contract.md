# Test Design Contract

Use this contract when the task needs a structured test-authoring or repair record.

```json
{
  "scope": {"symbols_or_modules": [], "observable_behavior": "", "risk": []},
  "framework_discovery": {"framework": "", "evidence_refs": [], "conventions": []},
  "contract_seams": [
    {"boundary": "", "inputs": [], "outputs": [], "state": [], "failures": [], "side_effects": []}
  ],
  "cases": {
    "normal": [],
    "error": [],
    "boundary": [],
    "regression": []
  },
  "test_artifacts": [],
  "commands": [["tool", "arg"]],
  "results": [],
  "coverage_delta": {"status": "measured|estimated|unavailable|not_applicable", "before": null, "after": null, "unit": null, "evidence_refs": []},
  "untestable_or_unverified": [],
  "status": "complete|partial|waiting_input|manual_check|blocked"
}
```

Commands are inert data until an authorized caller deliberately executes them. A string command is invalid. Do not interpret token content through a shell.

Coverage delta must name its unit and evidence source. If no coverage instrument ran, use `unavailable` or an explicitly bounded estimate. Untestable items remain visible and do not become passing results.

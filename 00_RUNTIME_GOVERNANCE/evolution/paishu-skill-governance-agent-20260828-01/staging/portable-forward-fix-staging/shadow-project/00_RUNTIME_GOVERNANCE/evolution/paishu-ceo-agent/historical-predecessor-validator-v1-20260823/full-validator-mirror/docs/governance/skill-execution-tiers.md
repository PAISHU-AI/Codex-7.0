# Skill Execution Tiers

## Read When

Auditing runtime skill selection, importing external skills, or reviewing whether an asset may be activated automatically.

## Owner

Rule Governor + Runtime Agent Expert.

## Update Trigger

The execution-tier policy, generated catalog, source-only inventory, or automatic-activation boundary changes.

## Validation

Run `python3 scripts/audit_skill_execution_tiers.py` and `python3 scripts/audit_portable_runtime.py`.

The generated catalog at `00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json` distinguishes:

- `foundation`: trusted runtime routing foundations.
- `intent-routed`: active skills selected only when the request clearly matches their declared scope.
  Intent-routed skills may still be forced explicitly with `$skill-name`; implicit selection
  must satisfy the skill description and PAISHU intent/centrality gates.
- `explicit-only`: installed skills available only when the user names them. The generated
  tier is derived from `agents/openai.yaml` entries that set
  `policy.allow_implicit_invocation: false`; their default prompt must name `$skill-name`.
- `source-only`: reviewed source material outside the portable runtime; it is never an active skill until selectively promoted.

Generate and verify the catalog with:

```bash
python3 scripts/generate_skill_execution_tiers.py
python3 scripts/audit_skill_execution_tiers.py
```

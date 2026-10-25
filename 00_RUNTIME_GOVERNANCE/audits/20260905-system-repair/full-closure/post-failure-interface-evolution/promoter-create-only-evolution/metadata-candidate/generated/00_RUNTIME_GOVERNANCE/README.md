# Runtime Governance Index

Read When: Before global runtime remediation, migration packaging, skill restructuring, memory refresh, or prompt governance.
Owner: Rule Governor + Project assistant.
Update Trigger: Any prompt, rule, memory, skill source, installed skill, or runtime mirror changes.
Validation: Re-run `python3 scripts/generate_runtime_governance_manifests.py` and `python3 scripts/audit_portable_runtime.py`.

## Principle

This folder is the governance ledger. It does not replace live Codex runtime paths.

Live installed skills must remain flat under `$HOME/.codex/skills/<skill-name>/SKILL.md` until nested skill discovery is proven safe.

## Key Files

- `manifests/runtime-governance-manifest.json`
- `manifests/custom-agents-portable.json`
- `manifests/custom-agents-live.json`
- `manifests/prompts-manifest.md`
- `manifests/rules-manifest.md`
- `manifests/memories-manifest.md`
- `manifests/skill-sources-manifest.md`
- `manifests/installed-skills-manifest.md`
- `skills/installed-by-compatibility-group/Engineering/README.md`
- `skills/installed-by-compatibility-group/Content Creative/README.md`

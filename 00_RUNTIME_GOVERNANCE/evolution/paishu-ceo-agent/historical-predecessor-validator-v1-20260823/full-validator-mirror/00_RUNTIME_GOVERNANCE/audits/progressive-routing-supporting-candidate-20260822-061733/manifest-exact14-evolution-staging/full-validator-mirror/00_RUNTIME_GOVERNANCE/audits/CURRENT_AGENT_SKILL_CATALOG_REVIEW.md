# Current Agent Skill Catalog Review

Read When: Before revisiting `VoltAgent/awesome-agent-skills`, reviewing large Agent Skill catalogues, or deciding whether to bulk-install external skill indexes.
Owner: Rule Governor.
Update Trigger: The upstream catalogue, `agent-skill-catalog-intake`, routing policy, or source-review manifest changes.
Validation: `python3 scripts/audit_portable_runtime.py` and `python3 scripts/generate_skill_source_review.py --check` pass.

## Source

- Upstream repository: `https://github.com/VoltAgent/awesome-agent-skills`
- Reviewed commit: `c97eda5e3406670f3285c6bf9eb7639a7ecc03cc`
- License: MIT
- Reviewed files: `README.md`, `CONTRIBUTING.md`, `LICENSE`

## Finding

The upstream repository is a curated link catalogue, not an installable skill pack. At the reviewed commit it had four tracked files and no `SKILL.md` folders. A local parse found 1182 markdown skill-link rows, 582 `officialskills.sh` links, and 609 `github.com` links.

## Decision

Judgment: `Adapt`.

The catalogue was not bulk-installed. PAISHU absorbed the reusable intake discipline into one narrow local skill:

- `portable-runtime/.codex/skills/agent-skill-catalog-intake/`
- live mirror: `$HOME/.codex/skills/agent-skill-catalog-intake/`

The skill routes only large external Agent Skill catalogues, awesome lists, marketplace indexes, or link-only skill repositories. It classifies future candidates as `skip`, `study`, `adapt`, `install-local`, or `distribute` and preserves the PAISHU-first provider-adapter boundary.

## Not Absorbed

The 1182 linked third-party skill entries were not installed or copied. Each future candidate must be fetched, licensed, reviewed, deduplicated against PAISHU owners, and validated independently.

The temporary checkout `/private/tmp/awesome-agent-skills-intake` is an intake artifact and must be removed after validation.

## Validation

- `python3 scripts/generate_skill_source_review.py --check`
- `python3 scripts/evaluate_vendor_agent_routing.py 00_RUNTIME_GOVERNANCE/evals/vendor-agent-routing/evaluation-manifest.json 00_RUNTIME_GOVERNANCE/evals/vendor-agent-routing/candidate-responses.json --output 00_RUNTIME_GOVERNANCE/evals/vendor-agent-routing/candidate-report.json`
- `python3 scripts/audit_portable_runtime.py`

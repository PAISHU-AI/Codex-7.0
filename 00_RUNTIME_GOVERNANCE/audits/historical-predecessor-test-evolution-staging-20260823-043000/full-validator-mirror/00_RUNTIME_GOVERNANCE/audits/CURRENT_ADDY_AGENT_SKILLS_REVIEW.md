# addyosmani/agent-skills Review

Read When: Before revisiting `addyosmani/agent-skills`, skill-governance intake, the four PAISHU adaptations, or the absorbed `using-agent-skills` checklist mechanisms.
Owner: Rule Governor.
Update Trigger: The upstream repository is reviewed again, one of the adapted skills changes materially, or cleanup policy changes.
Validation: `python3 scripts/audit_portable_runtime.py`, route verification, source-review generation, and final release gate pass.

## Source

| Field | Value |
|---|---|
| Repository | `https://github.com/addyosmani/agent-skills` |
| Commit reviewed | `c1974de476a39cb002a3b8e51e6a7e8e57b808c6` |
| License | MIT |
| Install strategy | Selective PAISHU adaptation |

## Decision

The repository was not installed wholesale. It contains useful engineering skills, but most are already present in the PAISHU portable runtime, and the plugin root includes hooks/scripts/eval assets that are not needed for Codex skill execution.

Installed as PAISHU-owned adaptations:

- `doubt-driven-development`
- `idea-refine`
- `interview-me`
- `observability-and-instrumentation`

Already covered by existing installed skills and not duplicated:

- `api-and-interface-design`
- `browser-testing-with-devtools`
- `ci-cd-and-automation`
- `code-review-and-quality`
- `code-simplification`
- `context-engineering`
- `debugging-and-error-recovery`
- `deprecation-and-migration`
- `documentation-and-adrs`
- `frontend-ui-engineering`
- `git-workflow-and-versioning`
- `incremental-implementation`
- `performance-optimization`
- `planning-and-task-breakdown`
- `security-and-hardening`
- `shipping-and-launch`
- `source-driven-development`
- `spec-driven-development`
- `test-driven-development`

Not installed as a skill:

- `using-agent-skills`: conflicts with PAISHU's existing routing authority (`routing-core.md`, `skill-router-style.md`, visible assistant and host gates). Its non-conflicting pre-invocation checklist mechanisms were selectively merged into the existing user-skills layer; no new active skill, route, or startup hook was created.

## Checklist Absorption

The accepted mechanisms are now owned by PAISHU:

- task-intent and project-evidence matching instead of isolated keyword matching;
- host-confirmed minimum skill selection;
- complete reading of each selected `SKILL.md` before skill-driven action;
- bounded loading of only directly needed linked resources;
- selected-skill workflow, conflict, and verification checks;
- lifecycle rejection of external meta-routers as a second startup or routing authority.

The mapping and exclusions are recorded in `docs/operations/using-agent-skills-compat-task.md`.

Excluded from runtime:

- `.codex-plugin/` metadata
- `hooks/`
- `scripts/`
- `evals/`
- root repository files not required by the four adapted skills

## Safety Boundary

- No upstream hooks, background scripts, cross-model CLI behavior, automatic subagents, remote services, or plugin root behavior were installed.
- No upstream start-of-session authority, automatic full-lifecycle chaining, or meta-router folder was installed.
- The four installed skills retain source attribution and MIT license notice in their `SKILL.md`.
- The upstream checkout is temporary intake material and must be deleted after validation.

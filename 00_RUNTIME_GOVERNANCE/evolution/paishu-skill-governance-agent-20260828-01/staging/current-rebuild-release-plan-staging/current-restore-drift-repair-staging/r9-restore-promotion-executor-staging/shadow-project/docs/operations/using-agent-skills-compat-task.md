# using-agent-skills Compatibility Record

## Read When

Before revisiting, extending, or trying to install `using-agent-skills` from `addyosmani/agent-skills`.

## Owner

Rule Governor.

## Update Trigger

The PAISHU routing model changes, or the user explicitly asks to add a meta skill-discovery helper.

## Validation

`node portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs` and `python3 scripts/audit_portable_runtime.py` pass.

Status: Completed on 2026-07-17 from reviewed commit `c1974de476a39cb002a3b8e51e6a7e8e57b808c6`.

## Decision

Do not install upstream `using-agent-skills` as a normal active skill.

Reason: it is a meta-router for skill discovery and invocation. Installed unchanged, it would overlap with:

- `INDEX.md`
- `routing-core.md`
- `skill-router-style.md`
- visible assistant startup
- host narrowing and risk gate
- `agent-skill-catalog-intake`

## Completed Absorption

The non-conflicting mechanisms were merged into existing PAISHU user-skills rather than installed as a new active skill.

| Mechanism | PAISHU destination | Result |
|---|---|---|
| Check task intent before selecting a skill | `routing-core.md`, `skill-router-style.md` | Added an intent-and-evidence match; isolated keywords are insufficient. |
| Read a selected skill before use | `skill-router-style.md` | Requires the execution role to read every selected `SKILL.md` completely before skill-driven action. |
| Avoid unrelated loading | `skill-router-style.md` | Requires bounded loading of only directly needed linked resources. |
| Keep the selected set small | `skill-router-style.md` | Preserves one primary plus up to two supporting skills unless distinct phases justify more. |
| Preserve ordered workflow and verification | `skill-router-style.md` | Requires applicable workflow gates and equivalent verification when higher rules force a deviation. |
| Handle conflicting meta-routers safely | `skill-lifecycle-governance-style.md` | Adds a selective mechanism-merge rule and rejects a second startup/router authority. |

Not absorbed:

- start-of-session or all-skills authority;
- automatic full-lifecycle skill chaining;
- an active `using-agent-skills` folder;
- upstream hooks, scripts, evals, or plugin metadata.

## Acceptance Criteria

- No second active route is introduced.
- The visible assistant remains the startup router.
- The host remains the narrowing and risk gate.
- No external hook, script, plugin metadata, or automatic skill execution behavior is imported.
- Existing installed skills remain discoverable and duplicate-free.
- The upstream meta-router remains absent; its accepted checklist mechanisms live in the existing PAISHU user-skills owner.

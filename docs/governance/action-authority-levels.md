# PAISHU Action Authority Levels

## Read When

Before asking the user for permission, classifying an action as automatic,
continuing a frozen repair plan, or explaining historical A3/A4 evidence under
the current V7.0 interaction model.

## Owner

Host + Rule Governor + Project assistant.

## Update Trigger

The user-facing action levels, A2 continuation boundary, platform permission
rules, or historical A3/A4 mapping changes.

## Validation

Check this file agrees with `automation-boundary-style.md`,
`docs/CURRENT_OPERATING_STATE.md`, `docs/release/V6.0_HARDENING.md`, and
`AGENTS.md`. Run:

```bash
python3 -B scripts/paishu_runtime_health.py --format json
python3 -B scripts/score_review_system.py --format json
```

## Current Model

Prompt Revision 6.0.1 keeps exactly two user-facing actionable levels:

| Level | Meaning | Default Behavior | Examples |
|---|---|---|---|
| A1 | Safe automatic work | Execute without asking when it is task-relevant, local, non-destructive, and inside the current workspace rules. | Read-only checks, local docs edits, tests, narrow script fixes, project memory/index updates, scoring reports. |
| A2 | Explicit authorization required | Ask before execution; after approval, continue within the same frozen plan while bindings remain unchanged. | Live sync, Current rebuild, deletion/move/cleanup, overwrite, migration, deployment, provider action, permission change, durable memory union. |

## Historical Mapping

Older machine evidence and Queue artifacts may still mention A3/A4:

| Historical Interaction Label | Current User-Facing Meaning |
|---|---|
| former A1-A3 | A1 automatic, when local and non-destructive. |
| former A4 | A2 authorization required. |

Historical A3/A4 labels may remain in audits, Queue records, debug reports, and
older release documentation. They are evidence labels, not a third or fourth
user-facing permission tier.

For the current execution Queue only, the compatibility bridge is
`A1 -> legacy/internal A3` and `A2 -> legacy/internal A4`. This bridge lets the
existing Queue engine keep its internal phases; it does not rewrite the meaning
of historical interaction evidence or expose A3/A4 to the user.

## A2 Continuation Rule

Once the user grants A2 approval for a frozen plan, the run may continue without
re-asking only while all bindings stay the same:

- Queue ID;
- catalog hash;
- plan digest;
- target bindings;
- target pre-hashes;
- action class;
- platform permission envelope.

Ask again when there is drift, stale evidence, target expansion, deletion or
overwrite not already bound, provider action, Live sync, Current rebuild, data
movement, or a changed platform permission boundary.

## Platform Permission Boundary

Conversation approval and Codex host/platform permission are separate controls.

- A2 approval means the user approved the plan.
- Platform permission means the runtime/sandbox/tool has permission to execute
  the exact command or filesystem action.
- Neither one manufactures the other.

If platform permission is missing or denied, the action must stop with a stable
blocked/failure result instead of claiming execution.

## Forbidden Interpretations

- Do not treat a score review, health dashboard, Governance Master route-plan,
  Cleaner scan, or G01-G15 audit as mutation authority.
- Do not treat historical A3/A4 text as a current user-facing approval flow.
- Do not turn one A2 approval into permission for a different plan, target,
  action class, provider, Live sync, Current rebuild, deletion, or migration.
- Do not claim `GLOBAL_CLOSED`, release acceptance, package freshness, restore
  readiness, or fresh-session discovery without current evidence.

<!-- PAISHU_META updated_at=2026-08-04T01:37+08:00 last_verified_at=2026-08-04T01:37+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

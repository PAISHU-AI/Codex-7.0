# SOP Runbook Builder Governance

## Read When

Before changing, routing, testing, packaging, or using `sop-runbook-builder` to compile real operating evidence into an executable SOP/runbook packet.

## Owner

Rule Governor + Office Expert + Coder + Project assistant.

## Update Trigger

The Skill boundary, `sop-runbook/v1` schema, readiness status, evidence rule, rollback/drill contract, route, or live-action boundary changes.

## Validation

Run `python3 -B scripts/validate_sop_runbook_builder.py`, `python3 scripts/audit_portable_runtime.py`, and `bash scripts/final_release_check.sh`.

## Authority And Install State

- Canonical authority: `portable-runtime/.codex/skills/sop-runbook-builder/`.
- Live execution mirror: `$HOME/.codex/skills/sop-runbook-builder/`.
- Active route: `PAISHU Source Route` only.
- Compatibility lookup: `Content / Creative`; this is not a second route.
- Invocation: bounded intent routing plus explicit `$sop-runbook-builder` calls.

## Ownership Boundary

`sop-runbook-builder` owns the transformation from oral walkthroughs, transcripts,
recordings, screenshots, existing material, and observed work into a versioned operating
packet. It owns roles, prerequisites, ordered steps, evidence, checkpoints, stop conditions,
exceptions, escalation, rollback, approvals, drills, and change control.

It does not own:

- company policy, employee rules, rights, obligations, penalties, or legal conclusions;
- approved-SOP taxonomy, metadata, search, RAG, or knowledge-base publishing;
- implementation of scripts, schedulers, bots, or integrations;
- login, upload, deletion, payment, publishing, permission mutation, remote command, or
  production operation.

These boundaries route respectively to `policy-drafting-expert`,
`knowledge-base-architect`, `runtime-automation-scripting`, or a separately authorized
domain owner and provider adapter.

## Packet And Status Contract

The machine-readable artifact is `sop-runbook/v1`. It binds the current runbook version to
its source ledger, roles, prerequisites, steps, exception branches, rollback, drills,
approvals, unresolved items, and version history.

- `needs-input` requires an explicit blocking unknown.
- `draft` may contain inferred or unverified content, but it cannot be presented as ready.
- `drill-ready` requires source evidence, no inferred step, no blocker, verified
  prerequisites, and a complete rollback or non-reversible contract.
- `approved` adds a traceable approval for the exact current version.
- `operational-ready` adds a passed, evidenced drill for the exact current version.

The validator proves internal consistency only. It cannot prove source truth, operator
authority, legal sufficiency, system access, or real-world execution.

## Safety Boundary

Every packet keeps `execution.mode: documentation-only` and
`live_action_performed_by_skill: false`. A user request to document or validate a procedure
does not authorize the procedure itself. High or critical risk requires an executable
rollback contract; a planned drill, dry run, command return code, or tool request ID is not
completion evidence.

## Permanent Validation

```bash
python3 /Users/hinchamtsang/.codex/skills/.system/skill-creator/scripts/quick_validate.py \
  portable-runtime/.codex/skills/sop-runbook-builder
python3 -B scripts/validate_sop_runbook_builder.py
node portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs
python3 scripts/audit_skill_lifecycle.py
python3 scripts/audit_portable_runtime.py
bash scripts/final_release_check.sh
```

Package acceptance requires every full gate, including Live/Portable platform-memory
parity. Skill installation success must not be reported as package release success.

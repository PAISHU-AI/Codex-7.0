# Project Control Mode A1 Frozen Plan — 2026-08-11

## Read When

Before applying, reviewing, or extending the scoped Project Control Mode
absorption recorded by the 2026-08-11 `CEO_SCOPE_V1` remediation handoff.

## Owner

`paishu-ceo-agent` as bounded integrator; Rule Governor and Project Assistant
own the Portable-rule and project-memory surfaces.

## Update Trigger

The Project Control Mode trigger, role/acceptance boundary, durable-task ledger
rule, or its Portable-first implementation changes.

## Validation

Re-hash every target before apply; run the focused Portable CEO, runtime-routing,
runtime-version, and project-memory checks recorded below.  These checks do not
prove Live parity, fresh discovery, Current freshness, restore readiness, or
release acceptance.

## Frozen Scope And Authority

Host handoff (copied unchanged):

```json
{"route_contract":"CEO_SCOPE_V1","mode":"REMEDIATE","match_reason":"cross_layer_runtime_governance_requires_ceo","scope":"GLOBAL_CONTROL_PLANE"}
```

- Phase before this record: `PLAN`.
- User-facing authority: `A1` for local, reversible, Canonical-Portable and
  project-document absorption only.
- Explicitly excluded: Live synchronization, Current/package rebuild, deletion,
  move, provider call, permission change, external action, registry/catalog
  mutation, and any A2 action.
- Existing queue check: `queue-28961c860b713acf23e6efca` is a separate,
  `AUDIT`-target queue at `CLOSEOUT/COMPLETE`; it is not reused or advanced.
- Current catalog evidence: `1.4.0`, 104 tasks, SHA-256
  `8fe9a402be56eb229143df789612a794b925d797217092971f1c4b661ea232fe`.
- Current internal-capability registry evidence: SHA-256
  `73fd39009a4cd0ed556d4ddfaf375c225549f85b92c9905a7134e51f0608fe71`.

## Exact Targets And Preconditions

| Target | SHA-256 before apply | Planned bounded change |
|---|---|---|
| `portable-runtime/.codex/agents/paishu-ceo-agent/AGENT_RUNTIME.md` | `ab60d5a9e5e0738a8b4b1c9786be034a39f98338eb4ee1d299bb2aada2f337d7` | Add a scoped overlay, not a new primary mode, route, Agent, Skill, queue, or scheduler. |
| `docs/governance/paishu-ceo-agent.md` | `5a6902e66d03b257f6f898284c8388a65c8425a7ac79441e4f2cd6e8c6bad423` | Document trigger, task brief, reuse check, role separation, and acceptance boundary. |
| `docs/governance/paishu-system-map.md` | `c6ecd9262302045996dc6c03021d5114001ba552a29e06de82b8256bd3f3aad4` | Make the existing CEO-control-plane map entry discover the overlay without creating a new system. |
| `.ai_project.md` | `17526bb94e355d312420a195b0a168e0c518e8493b6a58684beb2cecf9f05d43` | Add a compact L3 project-memory pointer to the governing source and plan. |
| `portable-runtime/MANIFEST.md` | `2f95f0201fb4fbae0a57e0af3b270b308bae39135c4adc8440398c9f9d1e5297` | Record Canonical Portable source change and the deferred A2 boundary. |
| `00_RUNTIME_GOVERNANCE/remediation/project-control-mode-20260811/FROZEN-PLAN.md` | `absent` | Create this frozen plan only. |

Any pre-hash, target, scope, or authority drift invalidates this plan.

## Required Behavioral Contract

1. Activate only for actual multi-task, multi-executor/multi-Agent,
   long-running/resumable, or materially high-risk project coordination.  Keep
   simple, single-owner work on the normal direct path.
2. Reuse an active compatible task, owner, queue, or handoff when one exists;
   never create parallel control work merely because a task sounds complex.
3. For a durable coordinated task, bind a concise brief containing goal,
   acceptance evidence, allowed and prohibited scope, owner/executor,
   dependencies, verification, action boundary, and plain-language status.
4. Separate implementation, review, and final acceptance only when the risk,
   impact, or user contract requires it.  Automated checks and an implementer's
   own reread are not an independent review.
5. A task result is stage evidence, never final acceptance.  Only a distinct
   acceptance decision against the frozen evidence may mark the requested
   outcome accepted.
6. Update a task ledger only for a durable/resumable task; avoid per-step
   memory or log noise.  Never self-approve, fabricate an independent review,
   create a third route, or elevate the control overlay above Host/CEO/Owner/Skill.

## Validation Plan

1. Re-check exact target hashes before apply.
2. Run `python3 -B scripts/validate_runtime_routing_controls.py --format json`.
3. Run `python3 -B scripts/audit_runtime_version_contract.py`.
4. Run `python3 -B scripts/validate_paishu_ceo_agent.py --portable-only`.
5. Run `python3 -B scripts/audit_project_memory_evidence.py` and focused
   textual checks for the new mode's mandatory negative boundaries.

Independent review is **not** pre-authorized or scheduled for this A1 change.
Validation is evidence, not a claim of independent review.

<!-- PAISHU_META updated_at=2026-08-11T22:59+08:00 last_verified_at=2026-08-11T22:59+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

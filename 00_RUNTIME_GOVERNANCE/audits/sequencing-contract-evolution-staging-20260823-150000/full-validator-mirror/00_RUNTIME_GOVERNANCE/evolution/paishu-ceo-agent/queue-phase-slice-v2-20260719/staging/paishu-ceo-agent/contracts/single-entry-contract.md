# CEO Same-Class Single Entry Contract

Read When: every host routing decision and every `paishu-ceo-agent` run.
Owner: `paishu-ceo-agent` plus the independent Rule Governor.
Update Trigger: `CEO_SCOPE_V1`, an absorbed capability, an overlapping Skill
boundary, or the internal capability registry changes.
Validation: run `scripts/validate_internal_capabilities.py`, all Agent tests, and
the top-level `scripts/validate_paishu_ceo_agent.py` gate.

## Sole Gateway

`paishu-ceo-agent` is the only user-facing and host-facing entrypoint for every
task that matches one of these `CEO_SCOPE_V1` outcomes:

- `OWNER_CAPSULE`;
- `GLOBAL_CONTROL_PLANE`;
- `SKILL_EVOLUTION`;
- `CEO_EVOLUTION`.

After a match, the host must spawn exactly one `paishu-ceo-agent`, suppress same-class professional-Skill routing, and preserve the selected mode, reason,
scope, permissions, and approval boundary. The Agent must not dispatch the same
work to an overlapping Skill, ask the user to invoke one, or return ownership to
one. It executes the absorbed mechanisms through Agent-owned contracts, scripts,
task owners, validators, and state.

This is foreground routing, not a startup daemon, scheduler, global meta-router,
or permission expansion. Near-miss tasks remain with their narrow owner.

## Internal Capability Families

The machine-readable authority is
`contracts/internal-capability-registry.json`. It defines four Agent-owned
capability families:

1. `ceo-runtime-asset-governance` — authority matrices, capsule boundaries,
   package/restore/freshness/parity controls, repair sequencing, and Current
   release gates.
2. `ceo-evidence-readiness-audit` — local evidence collection, missing-evidence
   handling, risk classification, G01-G15 findings, and same-gate re-audit.
3. `ceo-skill-factory` — repetition qualification, owner search, concise Skill
   structure, isolated staging, frozen evaluation, bounded edits, held-out gain,
   protected metrics, lifecycle gates, and Portable-first promotion.
4. `ceo-agent-evolution` — typed Agent loop, durable state, async/recovery
   boundaries, tool action classes, frozen evaluation, shadow, dual control, and
   current-only release.

Source Skill names in the registry are provenance only. Every source row must set
`runtime_dependency=false`, `dispatch_allowed_in_ceo_scope=false`, and
`provenance_only=true`. A source Skill is never an Agent subroutine or second
owner inside CEO scope.

## Residual Skill Boundary

Absorption does not delete a Skill whose non-CEO use remains distinct:

| Source capability | Allowed residual use outside CEO scope |
|---|---|
| `codex-asset-pack-operator` | Retired after its personal/colleague/daily, fusion, restore, freshness, repair, and release mechanisms were absorbed. Project scripts remain Agent-owned execution surfaces, not a Skill entrypoint. |
| `production-audit` | Production-readiness review of an ordinary application, repository, deployment, or release surface. |
| system `skill-creator` | A direct standalone Skill creation/update request without repeated-work CEO lifecycle ownership. |
| `skill-optimizer-loop` | Explicit measurable optimization of one non-CEO instruction document with supplied tasks and scoring. |
| `agent-product-delivery-lead` | Delivery of another Agent product; it does not own this CEO Agent's gateway, queue, or evolution. |

If a request crosses from a residual use into a CEO outcome, the host re-evaluates
`CEO_SCOPE_V1` and the CEO Agent becomes the sole entry. No source Skill may claim
complete G01-G15 runtime governance, complete owner-environment packaging,
repeated-work Skill factory ownership, or CEO self-evolution.

The legacy `codex-asset-pack-manager` alias is also retired. Neither name may
remain under canonical Portable, Live, the active compatibility index, or package
post-install instructions.

## Enforcement

- The canonical queue may use Agent internal capability IDs as task owners; it
  may not use any absorbed Skill name as an owner.
- Findings use `ceo-runtime-asset-governance`, another current internal/role
  owner, or `manual-user-action`; an absorbed Skill is not a Finding owner.
- Agent runtime text may name absorbed Skills only in the registry and source
  attribution as provenance or in an explicit residual-scope explanation.
- The registry hash is bound into the executable task catalog and validated
  before queue execution.
- Positive routing controls must cover attempts to name an overlapping Skill for
  CEO work. Negative controls must preserve each residual non-CEO boundary.
- Any source Skill edit that reintroduces a CEO-scope trigger is release-blocking.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.

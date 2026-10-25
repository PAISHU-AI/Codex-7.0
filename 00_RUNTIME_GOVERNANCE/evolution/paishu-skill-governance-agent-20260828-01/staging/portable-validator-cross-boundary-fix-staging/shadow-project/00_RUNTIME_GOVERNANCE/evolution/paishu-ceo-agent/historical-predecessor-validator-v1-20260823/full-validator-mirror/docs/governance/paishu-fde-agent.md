# PAISHU Forward Deployed Engineer Custom Agent Governance

## Read When

Before invoking, changing, validating, synchronizing, packaging, or extending
`paishu-fde-agent`, and before deciding whether a customer-specific field
delivery has produced reusable product capability.

## Owner

PAISHU CTO + Runtime Agent Expert + Software Implementation Expert + Project
assistant + Rule Governor.

## Update Trigger

The FDE Agent TOML, intake policy, lifecycle, evidence receipts,
productization-maturity gates, CTO ownership, side-effect boundary, Portable
source, Live mirror, or Current derivative changes.

## Validation

Validate the Portable candidate without claiming installation:

```bash
python3 -B scripts/validate_paishu_fde_agent.py --portable-only
```

After a separately authorized Live synchronization, require strict carrier
parity:

```bash
python3 -B scripts/validate_paishu_fde_agent.py
python3 -B scripts/audit_portable_runtime.py
```

Fresh-session Agent discovery and Current-package rebuild remain separate
release gates. Disk presence does not prove either one.

## Current Status

As of 2026-08-07, `paishu-fde-agent` is a validated Canonical Portable
candidate:

- identity: `portable-runtime/.codex/agents/paishu-fde-agent.toml`;
- resources: `portable-runtime/.codex/agents/paishu-fde-agent/`;
- carrier: personal Codex Custom Agent, not a Skill;
- invocation: explicit-only v1 or bounded `paishu-cto-agent` handoff;
- focused validation: 14 unit tests, 15 intake-policy eval cases, 8 negative
  cases, and four closed JSON schemas pass;
- Live mirror: present and byte-parity validated in the current runtime audit;
- Current package: current after the latest package freshness validation.

Portable and Live therefore both contain 16 personal Custom Agents in the
current validated runtime surface. Fresh-session discovery remains separate
runtime evidence and should not be inferred from this document alone.

## Identity And Management Boundary

`paishu-fde-agent` is a CTO-owned execution Agent for bounded field delivery.
It is:

- not a thirteenth Executive Owner;
- not a second CEO;
- not a Skill, Plugin, MCP server, provider adapter, daemon, scheduler, or
  global router;
- not a new active route;
- not an automatic `FDE_SCOPE_V1` host gate in v1.

The legal management path is:

```text
Host
-> applicable control-plane gates
-> paishu-cto-agent
-> paishu-fde-agent
-> bounded field-delivery work
-> typed Skill request back to paishu-cto-agent when needed
```

FDE cannot directly dispatch a professional Skill. The CTO may select
`agent-product-delivery-lead` as the primary delivery discipline and
`mvp-slice-builder` as a bounded implementation support Skill after reading
their current contracts. Those Skills are advisory candidates, not embedded
Agent dependencies or new privilege edges.

## Operating Loop

The foreground lifecycle is:

```text
INTAKE
-> FIELD_DISCOVERY
-> BASELINE_LOCK
-> MVP_SLICE
-> IMPLEMENT
-> INTEGRATE
-> VERIFY
-> OPERATE
-> DISTILL
-> PRODUCTIZATION_REVIEW
-> CLOSEOUT
```

Supported modes are `DISCOVER`, `PILOT`, `DELIVER`, `STABILIZE`,
`PRODUCTIZE`, `REVIEW`, and `HANDOFF`. Missing sources, baseline, scope,
acceptance criteria, data boundary, Owner, or authorization forces `DISCOVER`,
`waiting_input`, `waiting_owner`, or `waiting_approval`; it never licenses
guessing or silent execution.

## Dual-Track Delivery Model

Every engagement maintains two linked but non-interchangeable tracks:

1. Customer track: solve the exact bounded field problem, integration,
   deployment, adoption, and operational acceptance.
2. Product track: extract only verified invariants, interfaces, templates,
   components, regression cases, and backlog candidates.

Customer-specific work is the delivery method. Productization is an
evidence-gated result. A one-off project cannot be relabeled as a standard
product merely because code or a template was produced.

## Productization Maturity

| Level | Meaning | Minimum gate |
|---|---|---|
| E0 | Customer-specific delivery | Works only inside the current bounded engagement. |
| E1 | Single-engagement reuse candidate | A candidate invariant or reusable component is recorded with its assumptions. |
| E2 | Cross-context reusable pattern | Verified in at least two independent contexts with portability evidence. |
| E3 | Product-capability candidate | Configuration is isolated, regression coverage exists, and CTO acceptance is recorded. |

E2 and E3 are gates, not marketing labels. A
`productization-candidate-v1` receipt is always a proposal with
`product_promotion_authority=false`. Promotion into a product, Skill, Agent,
Portable asset, Live runtime, or Current package needs the applicable separate
governance action.

## Required Receipts

Every substantive run uses the applicable closed schemas:

- `engagement-brief-v1`: scope, sources, data boundary, Owner, acceptance, and
  side-effect class;
- `delivery-ledger-v1`: action, evidence, result, acknowledgement, downstream
  apply, and residual risk;
- `productization-candidate-v1`: reusable claim, context evidence, exclusions,
  portability, maturity, and CTO decision;
- `delivery-closeout-v1`: artifact inventory, validation, customer result,
  productization outcome, residual risks, and next safe action.

Acknowledgement is not downstream apply. `not_run` is not `passed`. Production,
adoption, reliability, business impact, and reuse claims require current
evidence.

## Data, Security, And Side Effects

Customer data, credentials, private rules, tenant-specific configuration, and
secret-bearing 输出/PPT与演示/outputs are forbidden in reusable assets. Sensitive-data work
waits for a bounded handling contract.

External and production-visible actions are R2 work. They require exact
authorization and platform permission at the execution boundary, plus
idempotency, trace IDs, bounded retries, checkpoints, verification,
containment, and rollback. The Agent holds none of these authorities by
identity.

Fixed closeout values remain:

```text
mutation_authority=false
skill_dispatch_authority=false
product_promotion_authority=false
live_sync_authority=false
current_rebuild_authority=false
```

## Release Boundary

This delivery changes Canonical Portable only. It does not synchronize
`$CODEX_HOME/agents`, install or discover the Agent in a fresh session, rebuild
Current, publish externally, access customer systems, alter provider state, or
delete assets. Live synchronization is an A2 exact-target action with separate
host/platform permission; Current rebuild and full release acceptance follow
after strict Live parity and fresh-session discovery.

<!-- PAISHU_META updated_at=2026-08-07T08:46+08:00 last_verified_at=2026-08-07T08:46+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

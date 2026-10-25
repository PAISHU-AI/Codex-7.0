# Runtime Routing Controls

## Read When

Before claiming CEO_SCOPE_V1, CLEANER_SCOPE_V1, GOVERNANCE_MASTER_SCOPE_V1,
CONTENT_DESIGN_SCOPE_V1, or EXECUTIVE_OWNER_DISPATCH_V1 routing is
script-backed with positive and negative controls, or reviewing the static
Project Control Host-discipline boundary.

## Owner

Runtime Agent Expert + Rule Governor + Project assistant.

## Update Trigger

CEO routing, Cleaner routing, Governance Master routing, Content Design routing,
Executive Owner dispatch, negative-control expectations, or the host gate order
changes; or Project Control eligibility, pre-dispatch reuse, durable-ledger, or
honest review/acceptance boundaries change.

## Validation

Run:

```bash
python3 -B scripts/validate_runtime_routing_controls.py --format json
python3 -B -m unittest tests/test_validate_runtime_routing_controls.py
```

## Purpose

`scripts/validate_runtime_routing_controls.py` is the Phase 2 routing-control
entrypoint. It imports the existing routing policies and validates bounded
structured cases for:

- CEO positive and negative routing;
- Cleaner positive and negative routing;
- Governance Master positive and negative routing;
- Content Design positive, waiting-input, and redirect routing.
- Executive Owner positive dispatch, semantic owner decision coverage for all
  12 registered C-Level Owners,
  final-artifact-domain precedence, upstream-precedence, single-primary,
  ambiguity failure, no-coordination negative routing, and discovery failure
  routing.
- Project Control Host-discipline static cases for evidenced qualifying work,
  reuse before a new retained Agent/Owner dispatch, normal simple-single-owner
  non-trigger behavior, and `not_performed` when independent review has not
  actually occurred.

It does not replace the deeper per-Agent validators. It provides a compact
front-door check that the four control-plane gates plus the post-gate Executive
Owner dispatch contract preserve their basic positive and negative behavior.
The Project Control result is a static Host-discipline receipt, not a sixth gate,
route contract, dispatcher, or execution policy. It has
`is_active_route=false` and `new_dispatch_authority=false`.
`EXECUTIVE_OWNER_DISPATCH_V1` remains a Host dispatch contract, not an active
Skill route or a replacement for the deeper executive-Agent validator.

## Boundary

The validator has:

```text
mutation_authority=false
direct_dispatch=false
```

It must not:

- spawn Agents;
- create or advance Queues;
- synchronize Live;
- rebuild Current;
- delete, move, archive, overwrite, install, or change permissions;
- call providers;
- treat a positive routing result as execution authority.

## Phase 2 Acceptance

Phase 2 routing is acceptable when:

- the validator covers `CEO_SCOPE_V1`, `CLEANER_SCOPE_V1`,
  `GOVERNANCE_MASTER_SCOPE_V1`, and `CONTENT_DESIGN_SCOPE_V1`;
- the validator covers `EXECUTIVE_OWNER_DISPATCH_V1` with exactly one registered
  primary Owner, semantic owner derivation across all 12 C-Level Owners,
  final-artifact-domain precedence, upstream gate precedence,
  ambiguity/no-coordination negatives, and
  undiscovered-Agent failure;
- the static Project Control discipline proves qualifying eligibility,
  reuse-before-dispatch, simple-single-owner non-trigger behavior, and honest
  `not_performed` review/acceptance state without producing routing or dispatch
  authority;
- each route contract has at least one positive case and at least two negative
  cases;
- the CLI exits zero;
- the unit tests pass;
- deeper Agent validators remain the release-grade evidence for full route
  coverage.

<!-- PAISHU_META updated_at=2026-08-11T23:14+08:00 last_verified_at=2026-08-11T23:14+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

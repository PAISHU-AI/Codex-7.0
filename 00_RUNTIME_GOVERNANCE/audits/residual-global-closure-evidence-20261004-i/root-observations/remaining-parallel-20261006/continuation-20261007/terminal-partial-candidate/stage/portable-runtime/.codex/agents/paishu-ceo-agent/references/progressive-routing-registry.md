# PAISHU Progressive Routing Registry — shadow view

This is a human-readable projection of `../contracts/progressive-routing-registry.json`. It is not routing authority and grants no action permission.

Registry version: `0.1.0-shadow`  
Prompt Revision: `7.0.0`  
Skill source route: `PAISHU Source Route` (professional Skill assets only)  
Mutation authority: `false`

## Gate order

`CEO_SCOPE_V1` → `CLEANER_SCOPE_V1` → `GOVERNANCE_MASTER_SCOPE_V1` → `CONTENT_DESIGN_SCOPE_V1` → `EXECUTIVE_OWNER_DISPATCH_V1` → Owner selects the minimum Skill set.

Cleaner has two ordinary scan tiers, `S1_FAST` and `S2_DEEP`. `AUDIT_HIGH_RISK` is an independent governed-asset mode, not a third scan tier.

## Transition rules

- Host policy may semantically delegate; delegation never authorizes mutation.
- Legal execution chains are `Host → Owner Agent → Skill` and `CEO → Owner Agent → Skill`.
- Every dispatch has exactly one primary Owner.
- Host→Skill, CEO→professional Skill, Skill→Owner, Owner→CEO and a second primary Owner fail closed.
- `Next-Read` reads within an authority boundary; `Next-Route` changes control through policy; `Next-Action` needs its own A1/A2 and platform-permission evidence.

## Human projection rule

Any `📍 Next-Read Recommendations` block must be generated from or validated against the machine Registry, source hash and stable IDs. Markdown cannot add a route edge, Owner, action ceiling or approval.

## Current status

The machine Registry is present as a `shadow` registry. This human-readable view does not activate progressive routing, change the single source route, or grant execution or mutation authority. Current source bindings are verified against the machine Registry, not inferred from this document.

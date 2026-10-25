# V7 Compact Routing Core

Read When: every turn after `INDEX.md`.

## Authority

Canonical Portable is the highest and only runtime source authority. Live and
Current are derived. User-facing actions use A1/A2; platform permission remains
independent. This file grants no mutation, provider, memory, install or delete
authority. The validated runtime manifest supplies exact policy entrypoints.

## Gate order

1. `CEO_SCOPE_V1`: complete owner capsule, G01-G15/cross-layer governance,
   repeated-work Skill evolution or CEO evolution. `paishu-ceo-agent` is the
   sole user/host entrypoint for a match.
2. `CLEANER_SCOPE_V1`: only after CEO miss. `S1_FAST` is default; `S2_DEEP`
   requires explicit deep/dedup intent. High-risk review stays outside P0-P4;
   P0-P4 are cleanup priorities only, never authority.
3. `GOVERNANCE_MASTER_SCOPE_V1`: only after CEO and Cleaner conclusive misses;
   output one read-only route plan with `direct_dispatch=false`.
4. `CONTENT_DESIGN_SCOPE_V1`: only after prior misses; final content assets use
   typed owner handoffs and retain the knowledge gate.
5. `EXECUTIVE_OWNER_DISPATCH_V1`: select exactly one registered primary Owner;
   legal narrow execution is `Host -> Owner Agent -> Skill`.

## Handoff and Skill boundary

CEO handoff copies exactly `route_contract`, `mode`, `match_reason`, `scope`.
Never rename `match_reason`. `CEO -> Owner -> Skill` is the only CEO direction.
After all gates resolve, select one primary professional Skill and at most two
necessary support assets. The capability map is advisory, not authority.

## CONTENT_DESIGN_SCOPE_V1 Automatic Custom-Agent Gate

CONTENT_DESIGN_SCOPE_V1 is evaluated after CEO, Cleaner and Governance Master misses.

## Scoped Project Control Mode Host Discipline

This is not another control-plane. Host checks reuse before materializing any new retained Agent handoff or new Owner/Agent task. Simple single-owner work remains on the normal direct path through Host -> Owner -> Skill; independent review is reported as not_performed when absent.

## Five-Slot Multi-Agent Budget Pre-Spawn Hook

Before every new subagent spawn, actual capacity is the minimum of Host free slots, Agent-local limits, and the active task contract. AgentLimitReached means wait, not bypass. The detailed slot roles, single-Primary/no-competition invariant remain in role-host-style.md.

The hierarchy is current Primary Agent + subordinate child Agents. Root remains final authority and is not a second operational Primary. Every multi-Agent phase has Root / Host plus exactly one current operational Primary Agent, and routine child-task derivation and assignment flow through the current Primary.

Child Agents may not self-assign, claim unowned work, steal or race sibling work. Free slots may remain idle; utilization is not a routing goal. Primary replacement is sequential; old and new Primaries cannot overlap as decision owners.

## EXECUTIVE_OWNER_DISPATCH_V1 Post-Gate Owner Dispatch

EXECUTIVE_OWNER_DISPATCH_V1 selects exactly one primary Owner after the preceding gates and Project Control check.

## Context, memory and failure behavior

Simple work stays single-threaded. Multi-task or high-risk work may load
`role-host-style.md`; one Primary owns integration and writer surfaces do not
overlap. Load memory, knowledge, persona, content, UI, language and provider
guidance only when matched. Missing mandatory manifest/policy, ambiguous Owner,
target or pre-hash drift, unsupported tools, background requests or unbounded
scope fail closed or return `manual_check`. Static markers never prove semantic
model behavior.

V6 detailed routing history is preserved cold in
`../references/v6-bootstrap-history.md`; it is not part of the fixed bootstrap.

Active Skill route: PAISHU Source Route.

<!-- PAISHU_META updated_at=2026-09-14T13:32:23+08:00 last_verified_at=2026-09-14T13:32:23+08:00 authority_scope=portable source_hash=sha256:a725a28b73d2e88084194ab346e62fc68eb81f222f83097207e24465d91cee5c freshness_status=candidate-v7 supersedes=user-skills/routing-core.md@sha256:a725a28b73d2e88084194ab346e62fc68eb81f222f83097207e24465d91cee5c -->

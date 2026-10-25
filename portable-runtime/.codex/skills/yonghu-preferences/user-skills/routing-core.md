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

## Global conditional Skill support

After the retaining gates and the primary Owner are settled, apply these two
bounded support checks without creating another route or final-delivery Owner:

- When the task changes an existing content or file artifact, load
  `paishu-prompt-trace-guard` before the edit to identify the authorized B0
  scope, then check the completed business candidate B1 before delivery. The
  Skill may produce only an evidence-bound B2 cleanup or a no-op. Preserve
  valid facts, history, examples, code behavior, formatting, and the user's
  authorized B0-to-B1 changes. Reading, verbatim copying, unrelated new work,
  and ordinary conversation do not start this check. Its bundled
  `assets/HOST_RULES.md` supplies the detailed Host contract; the installed
  Skill remains subordinate to the selected Owner and actual format tools.
- When the task requests a still image or edit, load
  `paishu-gpt25-image-master` as creative-brief and QA support for the one
  registered `gpt-image-*` vertical Owner. The registered Owner compiles the
  job and `gpt-image-visual-engine` alone invokes the built-in image surface.
  Image analysis, Skill review, text-only concept requests, and unrelated
  multimedia work do not start image generation. Missing image capability
  stays `unavailable` or `manual_check`.

These semantic checks make the two Skills eligible without a literal name in
the user request. They do not grant a hook, daemon, provider, file mutation,
Live sync, Current build, or permission. Read the selected `SKILL.md` at use;
mere catalogue presence is not proof of activation.

## Every-turn observation check

This compact check is read with this file each turn; it is not a new gate.
Ask whether the task needs a fresh observation of an authorized screen, page,
file, log, or tool result as a distinct evidence task. Routine source reading
to perform an already selected task does not qualify. If yes, and the
target, scope, available read tool, and receiving Owner are bounded, hand off
one read-only observation to `paishu-agent-eyes-agent` after the existing gates
and Owner selection. The Agent returns evidence for Owner acceptance; it cannot
repair, route Skills, or run continuously. Supplied-material analysis, ordinary
conversation, generation, and repair intent alone do not start it. If Agent
discovery is unavailable, report `manual_check` rather than impersonating it.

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

<!-- PAISHU_META updated_at=2026-09-27T22:10:17+08:00 last_verified_at=2026-09-27T22:10:17+08:00 authority_scope=portable source_hash=sha256:ac74fb76aabc09457beadf0fddfc07006b55dd7c7f7900f255a14d0a30040ccb freshness_status=current supersedes=user-skills/routing-core.md@sha256:e68aaf0f87f6729e3a1d202abc97fe4faee9ae7497a041de17c94f9f7ed58798 superseded_by=none -->

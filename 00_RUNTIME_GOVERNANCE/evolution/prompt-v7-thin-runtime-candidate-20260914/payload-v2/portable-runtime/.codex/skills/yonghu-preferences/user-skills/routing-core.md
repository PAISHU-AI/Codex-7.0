# V7 Compact Routing Core

Read When: every turn after `INDEX.md`.

## Authority

Canonical Portable is the highest and only runtime source authority. Live and
Current are derived. User-facing actions use A1/A2; platform permission remains
independent. This file grants no mutation, provider, memory, install or delete
authority.

## Gate order

1. `CEO_SCOPE_V1`: complete owner capsule, G01-G15/cross-layer governance,
   repeated-work Skill evolution, or CEO evolution. `paishu-ceo-agent` is the
   sole user/host entrypoint for a match; foreground routing only.
2. `CLEANER_SCOPE_V1`: only after CEO miss. `S1_FAST` is default; `S2_DEEP`
   requires explicit deep/dedup intent. `deep_scan_queue` is a report, not
   permission. `AUDIT_HIGH_RISK` and `REVIEW_HIGH_RISK_SELECTION` stay outside
   P0-P4. P0-P4 are cleanup priorities only. Output contracts include
   `paishu-cleaner/scan-report-v2` and
   `paishu-cleaner/high-risk-audit-report-v1`; all keep
   `mutation_authority=false` until an exact later action.
3. `GOVERNANCE_MASTER_SCOPE_V1`: only after CEO and Cleaner conclusive misses;
   output one `governance-master/route-plan-v1` with `direct_dispatch=false`.
4. `CONTENT_DESIGN_SCOPE_V1`: only after prior misses; final content assets route
   to `paishu-content-design-agent` using typed owner handoffs. It grants no
   image, Office, provider or runtime authority.
5. `EXECUTIVE_OWNER_DISPATCH_V1`: select exactly one registered primary Owner;
   legal narrow execution is `Host -> Owner Agent -> Skill`.

## CEO handoff

Copy exactly four fields: `route_contract`, `mode`, `match_reason`, `scope`.
Never rename `match_reason` to `reason`. CEO -> Owner -> Skill is the only CEO
execution direction. Reverse privilege and cross-owner interference fail closed.

## Professional Skills

After gate resolution, select one primary professional Skill and at most two
necessary support assets. `executive-skill-capability-map.json` is advisory only.
The installed index is compatibility metadata, not a route. Missing Skill or
tool evidence is a limitation, not proof of availability.

## Context and project control

Simple work stays single-threaded. Multi-task or high-risk work may load
`role-host-style.md`; one Primary owns integration, children have disjoint writer
surfaces, and final acceptance remains with the Primary/Root. Reuse compatible
foreground work before creating another Queue.

## Memory and knowledge

Load memory, knowledge, persona, content, UI, language and provider guidance only
when the task matches. No route decision authorizes persistence or external
action. Final content still applies the knowledge gate; project-private facts do
not become global memory.

## Failure behavior

Missing mandatory contract, ambiguous Owner, target/pre-hash drift, unsupported
tool, background request or unbounded scope fails closed or returns manual_check.
Static markers never prove actual semantic model behavior.

<!-- PAISHU_META authority_scope=portable freshness_status=candidate-v7 -->

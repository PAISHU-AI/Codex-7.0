# Frozen V7 Implementation Plan

Plan status: `reviewable_front_half_complete`

Mutation status: this plan created only files inside its isolated staging
directory. It did not modify active Runtime/Full prompts, Canonical Portable,
Live, Current, permissions, providers, installed Skills, or Queue ledgers.

## Phase 0 — Baseline Freeze — Complete

- Bound Prompt Revision 6.0.4 and compatibility version 6.0.
- Recorded source identity, SHA-256, bytes, and lines for active prompts,
  project rules, startup user-skills, and current validators.
- Recorded the current routing golden-case summary.
- Re-ran prompt-slimming and routing validators plus their 11 focused tests.

## Phase 1 — Rule Ownership — Complete

- Assigned one canonical owner to each major rule family.
- Separated always-loaded invariants, machine-only facts, conditional workflows,
  project overlays, and live Host evidence.
- Marked the rule families that may never be Skill-only.

## Phase 2 — Behavior Acceptance — Complete

- Frozen 26 old/new behavior cases.
- Preserved zero-regression floors for authority, security, privacy, routing
  order, no-bypass behavior, and evidence freshness.
- Required real token/dependency-closure measurement and fresh-session shadow.

## Phase 3 — Candidate Architecture — Complete

- Created the four-layer architecture.
- Prepared a non-active thin runtime candidate and non-active manifest candidate.
- Added a staging validator that verifies this package and the frozen 6.0.4
  hashes without writing source state.

## Phase 4 — Formal G01-G15 Audit And Plan Binding — Blocked By Current Boundary

Root acceptance found the Queue directory changing concurrently and observed
more than one non-terminal rights-selected Current-release lineage. The Queue
snapshot is therefore intentionally not frozen as a unique current Queue. Queue
coordinator resolution is a prerequisite, not a prompt-migration side task.

Before any governed source edit, the next foreground transaction must:

1. rediscover and validate all current Queue candidates;
2. resolve the authoritative foreground coordinator and all non-terminal
   lineage conflicts without mutating them from this staging task;
3. prove there is still no compatible active prompt-migration Queue;
4. create or reuse exactly one G01-G15 Queue as allowed by the Host;
5. generate the strict seven-artifact current audit;
6. issue stable Findings for prompt duplication, loader boundaries, dead paths,
   token measurement, routing parity, and release dependencies;
7. freeze the exact target realpaths and current pre-hashes;
8. bind the final plan digest and Finding-to-target map;
9. obtain the required current A1 approval for project/Portable companion-source
   changes.

The likely target families below are impact candidates, not an authorized exact
target set:

- Runtime/Full prompt pair;
- `runtime-version.json`;
- prompt-slimming contract and validator;
- canonical routing/role dependencies;
- future V7 machine manifest and its schema/validator;
- project `AGENTS.md` only if project-specific duplication is actually removed.

## Phase 5 — Portable-First Candidate Promotion — Waiting For Formal Plan

Apply only Finding-bound A1 targets whose pre-hashes still match. Run static
schema, dependency closure, routing golden, prompt injection, token budget,
project scope, and focused unit tests. Any drift cancels the approval.

## Phase 6 — Fresh-Session Shadow — Waiting For Phase 5

Run all 26 acceptance cases against 6.0.4 baseline and V7 candidate. Static
marker equality is insufficient. Record tool availability, route decision,
loaded dependency set, context size, mutation boundary, and acceptance result.

## Phase 7 — Live And Current — Separate A2 Boundary

Only after Portable verification may a separate exact-target A2 authorization
permit Live synchronization, fresh-session discovery, Current rebuild, restore,
freshness, checksum, and final release verification. A1 approval cannot be
reused for this phase.

## Stop Condition

Stop now at `waiting_approval` for the formal Queue-bound target plan. The
current staging package is reviewable evidence, not an activation or release.

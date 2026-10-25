# Project Control Mode A1 Host-Reachability Rebase Plan — 2026-08-11

## Read When

Before applying, reviewing, or extending the Host-reachability repair for the
scoped Project Control Mode absorption.

## Owner

`paishu-ceo-agent` as bounded integrator; the Host owns routing discipline,
while Rule Governor and Project Assistant own the Portable-rule and
project-memory surfaces.

## Update Trigger

Project Control Mode needs to cover a qualifying `Host -> Owner -> Skill` run,
its pre-dispatch reuse discipline changes, or its current evidence/hash receipt
needs review.

## Validation

Re-hash every target before apply; run the focused Host-discipline static cases,
runtime-routing, Portable CEO, runtime-version, and project-memory checks named
below. These checks do not prove Live parity, fresh discovery, Current
freshness, restore readiness, release acceptance, or an independent review.

## Lineage, Scope, And Authority

This is the current successor plan for the original immutable historical record:

- Historical plan retained unchanged:
  `00_RUNTIME_GOVERNANCE/remediation/project-control-mode-20260811/FROZEN-PLAN.md`
  (SHA-256 `0304b4e2beafc707c5fe826dbf4e450cc3f15305b292742026d899d16f3c1bef`).
- It is not overwritten or deleted. This rebase supersedes only its active scope
  because independent review found the CEO-only overlay unreachable for
  qualifying non-CEO Host coordination.

Host handoff (copied unchanged):

```json
{"route_contract":"CEO_SCOPE_V1","mode":"REMEDIATE","match_reason":"cross_layer_runtime_governance_requires_ceo","scope":"GLOBAL_CONTROL_PLANE"}
```

- User-facing authority: `A1` for local, reversible, Canonical-Portable and
  project-document remediation only.
- Explicitly excluded: Live synchronization, Current/package rebuild, deletion,
  move, provider call, permission change, external action, registry/catalog
  mutation, Queue mutation, and any A2 action.
- No new Agent, Skill, queue type, active route, Host gate, global router,
  scheduler, approval source, or dispatch authority is in scope.

## Exact Targets And Fresh Preconditions

| Target | SHA-256 before apply | Planned bounded change |
|---|---|---|
| `portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md` | `b527f632c5cc11566c6bd0c0999f72966231ee43e74ada2db9505c49374a6b0a` | Add the non-route Host coordination discipline after higher-precedence gates and before any new Owner/Agent dispatch. |
| `portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-host-style.md` | `1b6073ae802b7cab4e85f0326452393d6f84eec13fe3354a8b7df80e30829f82` | Give the Host a concise implementation, reuse, brief, ledger, review, and acceptance duty. |
| `portable-runtime/.codex/agents/paishu-ceo-agent/AGENT_RUNTIME.md` | `cd776b4e95e39cd125e7f27df0e5d6d3245a8f7c201870cfba3c9ea4392cdcf3` | Clarify that the CEO overlay specializes the general Host discipline only after CEO scope matches. |
| `docs/governance/paishu-ceo-agent.md` | `095355b0ed3ef0c01be094fc46f51fc8d4fa75b7d65ef076f77924f1e31d2404` | Document the Host-wide discipline and CEO specialization accurately. |
| `docs/governance/paishu-system-map.md` | `da755970e20679c9638b426c0b7f3a81a189512c9695c364165b9a3a0236fdfb` | Correct the ledger wording and expose the Host/CEO split without inventing a new system. |
| `docs/governance/runtime-routing-controls.md` | `bcba5bb420f5bf9b3ba936227d5cde3c0f8eb35dce88ffdbc3e19b08d46912af` | Document the narrow static Host-discipline validation surface. |
| `scripts/validate_runtime_routing_controls.py` | `f483ab0a2c172632eb7d6baa20b55a855602e5645e1154a207249327dc83e2b9` | Add read-only static contract cases; no dispatch, Queue, or runtime policy is added. |
| `tests/test_validate_runtime_routing_controls.py` | `5ce567564493c77ca74ffcfa1f62914a50a46afba79a40d7a05e2b5cc664a920` | Assert qualifying, reuse-before-dispatch, simple-single-owner non-trigger, and honest review state. |
| `.ai_project.md` | `373bc6f83cae6e3ff5fabf1ee7f73f009ef98a0182267b444eedf8865edd376e` | Repoint L3 project memory to this current plan and receipt. |
| `portable-runtime/MANIFEST.md` | `478e3ae453a40c1a79d0ecfb062feb6691e8b2d0edbd65aa807e7fed3f1834c4` | Record the Portable Host source surface and the same A2 deferral. |
| `00_RUNTIME_GOVERNANCE/remediation/project-control-mode-20260811/FROZEN-PLAN-HOST-REBASE.md` | `absent` | Create this exact successor plan. |
| `00_RUNTIME_GOVERNANCE/remediation/project-control-mode-20260811/POST-APPLY-HASH-RECEIPT.md` | `absent` | Create an append-only current-repair receipt with this plan hash, target pre/post hashes, and validation evidence. |

Any pre-hash, target, scope, or authority drift invalidates this rebase plan.

## Required Behavioral Contract

1. After all applicable higher-precedence Host control-plane gates resolve
   without retaining work, and before a new Owner/Agent handoff or dispatch, the
   Host applies this as a coordination discipline, not an additional route or
   gate.
2. First check the current foreground task, compatible active Owner handoff, and
   durable Queue. Reuse a compatible current record; do not spawn or create a
   parallel task solely because coordination is complex.
3. Apply it only when current evidence establishes at least one of: independent
   dependent tasks, multiple executors/Owners/Agents, long-running or resumable
   coordination, or materially high-risk project work. A project label or one
   isolated "multi-Agent" phrase is insufficient.
4. Simple single-owner work remains on normal direct execution: no Project
   Control brief, durable ledger, separate reviewer, or multi-Agent flow is
   required.
5. Eligible coordination uses one concise brief with goal, acceptance evidence,
   allowed/prohibited scope, owner/executor, dependencies, action boundary,
   verification, acceptance decision, and plain-language status. A durable
   ledger is updated only for genuinely resumable/auditable work.
6. Separate implementation, review, and final acceptance only when risk, impact,
   or the user contract requires it. Independent review must be actually
   distinct and evidenced; otherwise it is `not_performed`. A task result is
   stage evidence, never final acceptance.
7. The CEO-side overlay remains a specialization for matched CEO tasks; it
   preserves `CEO -> Owner -> Skill`. The Host discipline preserves
   `Host -> Owner -> Skill` after control-plane precedence resolves.

## Validation Plan

1. Re-check every exact pre-hash before apply.
2. Run `python3 -B scripts/validate_runtime_routing_controls.py --format json`.
   Its narrow static Host-discipline cases must prove qualifying eligibility,
   reuse-before-new-dispatch, simple-single-owner non-trigger, and an honest
   `not_performed` independent-review state without becoming a router.
3. Run `python3 -B -m unittest tests/test_validate_runtime_routing_controls.py`.
4. Run `python3 -B scripts/audit_runtime_version_contract.py` and
   `python3 -B scripts/validate_paishu_ceo_agent.py --portable-only`.
5. Re-hash all touched targets and create `POST-APPLY-HASH-RECEIPT.md` bound to
   this plan's hash. The receipt records only this repair's current evidence; it
   does not mass-rewrite historical project-evidence records.
6. Run `python3 -B scripts/audit_project_memory_evidence.py` and report current
   versus historical source-hash drift honestly.

No independent review is performed by this implementation task. The reviewer
must make a separate read-only decision after the repair.

<!-- PAISHU_META updated_at=2026-08-11T23:13+08:00 last_verified_at=2026-08-11T23:13+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=00_RUNTIME_GOVERNANCE/remediation/project-control-mode-20260811/FROZEN-PLAN.md -->

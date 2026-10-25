# PAISHU Runtime Authority Hierarchy Contract

Read When: every cross-layer Runtime governance run, every owner handoff, and
every Skill promotion or dispatch decision.
Owner: the independent Rule Governor plus `paishu-ceo-agent` as bounded
execution integrator.
Update Trigger: canonical source authority, A3/A4 policy, owner registration,
Skill dispatch, active routes, or Portable/Live/Current lifecycle changes.
Validation: run `scripts/audit_runtime_version_contract.py`, the authority
hierarchy negative tests, `tests/test_agent_definition.py`, and the ordinary
Portable/Live/Current release gates after separately authorized promotion.

## Authority And Precedence

Canonical Portable is the highest and only runtime source authority. This is a
source-of-truth rule, not permission to ignore system, developer, current user,
project, sandbox, provider, or platform controls. Those external controls remain
enforceable and cannot be lowered by this contract, an Agent, an Owner, or a
Skill.

`portable-runtime/` is the primary root of this one authority domain.
`00_RUNTIME_GOVERNANCE/state/runtime-version.json` and the active prompt/runtime
rules under `skill_system/codex-v5/` are governed companion sources in that same
Canonical Portable authority domain, are delivered with the workspace migration
source, and do not create a second project source authority. The authority
identity and precedence are invariant; governed contents are evolvable only
through A3. A change becomes active only through this ordered A3 Portable-first
promotion boundary:

```text
current audit -> exact target pre-hashes -> frozen plan digest
-> current plan-bound user approval -> host/platform permission
-> Portable-first apply -> focused verification -> post-audit
```

Candidate staging is A2 evidence only. A candidate, test pass, plan, checksum,
or platform permission does not manufacture A3 approval. A3 approval does not
manufacture platform permission.

Live and Current are derived surfaces, never competing sources:

- Live is the A4 execution mirror derived from verified Canonical Portable.
- Current is the A4 delivery derivative built from the verified source and
  authorized mirror state.
- Neither may write backward, override Portable, or become source authority.
- A stale old Current does not block construction of its exact-target,
  authorized replacement; the replacement must still pass post-build parity,
  restore, freshness, checksum, and release gates.

## Execution Entry And Management Hierarchy

There are two bounded entry paths:

```text
Host routing -> registered Domain Owner -> Skill
paishu-ceo-agent management -> registered Domain Owner -> Skill
```

The Host path applies only after `CEO_SCOPE_V1` returns `NARROW_OWNER`, the
remaining Host gates resolve, and one registered Domain Owner matches the narrow
task. The Host is a coordination and routing entry, not a Domain Owner, source
authority, approval authority, or platform authority. It cannot dispatch a Skill
directly or acquire the selected Owner's domain authority.

The CEO management path applies only to a bounded CEO-owned cross-layer scope
after `CEO_SCOPE_V1` delegates. Within that scope, the management direction is
`paishu-ceo-agent -> Domain Owner -> Skill`; it is not the required entry path for
ordinary narrow-owner work.

`paishu-ceo-agent` is the highest bounded execution integrator. It may classify,
sequence, and integrate work through registered Owners, but it is not source
authority, approval authority, platform authority, a global router, or a
cross-owner superuser. It cannot skip A3/A4, expand the sandbox, create platform
permission, or directly turn a Skill into a parallel owner.

A Domain Owner is the department director for a registered domain. The active
dispatch of one Skill has exactly one director. A director may select and review
subordinate Skills inside that domain, return evidence to the active entry
coordinator, and request a separately governed cross-owner handoff. It may not
silently interfere with another director's domain or inherit that director's
authority.

A Domain Owner may also be a registered vertical Custom Agent. The current
executive Domain Owner Agents are `paishu-cto-agent`, `paishu-cfo-agent`,
`paishu-cio-agent`, `paishu-coo-agent`, `paishu-cro-agent`, `paishu-cmo-agent`,
`paishu-cdo-agent`, `paishu-cco-agent`, `paishu-cbo-agent`,
`paishu-cno-agent`, `paishu-cqo-agent`, and `paishu-cgo-agent`. They are real
Codex Custom Agents, not Skills, not second CEOs, and not additional routes.
Their legal dispatch path is
`paishu-ceo-agent -> Owner Agent -> Skill` or, after a CEO miss and Host routing,
`Host -> Owner Agent -> Skill`. They may select, read, and invoke professional
Skills only inside their owned domain and only as subordinate capabilities with
one active owner per dispatch.

A Skill is a subordinate execution capability. It performs only the bounded
work selected by its active director and returns a result upward. A Skill cannot
dispatch the CEO, overrule its Owner, select a different Owner, escalate action
class, manufacture approval or permission, mutate Canonical Portable by itself,
or interfere across owner boundaries.

The visible assistant and Host are coordination roles, not Domain Owners. Host
routing does not make the CEO a global entrypoint and does not turn the Host into
an execution owner. Internal CEO capability families remain Agent-owned
same-class mechanisms and are not professional Skills. The same-class exclusion
rule continues to apply: an absorbed source Skill is provenance only and never a
shortcut around the execution hierarchy.

## Cleanup Governance Ownership

`cleanup_governance_owner=paishu-cleaner-agent` binds ordinary P0-P4 cleanup
triage and plan-bound continuation to the Cleaner workflow owner. This is process
ownership only and sets `mutation_authority=false`; it does not authorize a
deletion, write, synchronization, installation, or Current rebuild. Every actual
mutation still requires its applicable A3/A4 authority, exact plan, independent
platform permission, and proven engine capability.

P0-P4 are cleanup-priority labels, not action or permission classes. The CEO,
Domain Owner, and Skill layers may not use a P0-P4 label, the execution-management
chain, or their own role to perform Cleaner-owned cleanup.

## Fail-Closed Edges

For CEO-owned management, the legal execution edges are
`paishu-ceo-agent -> Domain Owner` and `Domain Owner -> Skill`. For an ordinary
narrow-owner task, `Host -> Domain Owner` is a bounded coordination-routing edge;
the registered Owner then controls `Domain Owner -> Skill`. The following are
denied:

- reverse privilege from Skill to Owner or CEO;
- Owner-to-CEO privilege escalation;
- direct CEO-to-professional-Skill dispatch that bypasses a registered Owner;
- direct Host-to-Skill dispatch that bypasses a registered Owner;
- reverse privilege from Owner or Skill into the Host coordination role;
- direct Skill escalation, Owner replacement, or self-registration;
- vertical Custom Agent self-registration or same-named Skill shims;
- unregistered cross-owner interference or authority inheritance;
- Live/Current backward override of Canonical Portable;
- approval or platform-permission manufacture;
- a second or third active Skill route;
- conversion of CEO, Governance Master, a Skill, or a vendor adapter into an
  unbounded global router.

`PAISHU Source Route` remains the one active route. Compatibility groups,
Custom-Agent names, owner names, package profiles, and provider adapters are not
additional routes.

## Machine Authority

`contracts/authority-hierarchy-registry.json` is the machine-readable authority
for the source/derived-surface model, registered Domain Directors, CEO management
edges, Host coordination-routing edges, entry conditions, and deny rules in this
contract. It is a direct runtime dependency, not a sixth internal capability
family, new Agent, Skill, route, permission class, or task queue.
`contracts/internal-capability-registry.json` continues to own the five existing
CEO capability families and remains separately hash-bound to the executable
catalog.

## Executive Domain Owner Agents

`paishu-ceo-agent` may coordinate the registered executive owner Agents below,
but this coordination is execution management only. It does not grant source,
approval, platform, provider, Live, Current, cleanup, deletion, or account
authority.

| Agent | Domain | Skill Dispatch Boundary |
|---|---|---|
| `paishu-cto-agent` | Technology strategy, architecture, engineering delivery, and technical risk. | May dispatch technical professional Skills through Owner -> Skill only. |
| `paishu-cfo-agent` | Finance strategy, budget, cost, capital planning, and financial risk. | May dispatch finance, analysis, reporting, and risk Skills through Owner -> Skill only. |
| `paishu-cio-agent` | Information systems, data governance, enterprise IT, security coordination, and digital transformation. | May dispatch IT, data, cloud, integration, collaboration, and security-coordination Skills through Owner -> Skill only. |
| `paishu-coo-agent` | Operating strategy, operating cadence, process execution, and cross-functional coordination. | May dispatch operations, process, project, SOP, workflow, and automation-planning Skills through Owner -> Skill only. |
| `paishu-cro-agent` | Enterprise risk strategy, market risk, financial-risk coordination, and operational risk. | May dispatch risk, compliance-support, financial-risk, security-risk, and operational-risk Skills through Owner -> Skill only. |
| `paishu-cmo-agent` | Marketing strategy, market insight, campaign growth, and customer acquisition. | May dispatch marketing, content strategy, campaign, audience, and acquisition Skills through Owner -> Skill only. |
| `paishu-cdo-agent` | Data strategy, analytics, metrics decisioning, and data-governance coordination. | May dispatch data, analytics, KPI, metric, report, and data-platform-planning Skills through Owner -> Skill only. |
| `paishu-cco-agent` | Compliance strategy, regulatory controls, policy governance, and compliance risk. | May dispatch compliance, policy, regulated-claim, privacy, and control-evidence Skills through Owner -> Skill only. |
| `paishu-cbo-agent` | Brand strategy, brand identity, brand voice, and brand communications. | May dispatch brand, voice, identity, visual-brand, narrative, and communications Skills through Owner -> Skill only. |
| `paishu-cno-agent` | Negotiation strategy, deal structure, partnership negotiation, and stakeholder alignment. | May dispatch negotiation, business strategy, legal-support, finance-support, and stakeholder packet Skills through Owner -> Skill only. |
| `paishu-cqo-agent` | Quality strategy, quality management, standards assurance, and service quality. | May dispatch QA, code/content/process quality, standards, testing, and production-readiness support Skills through Owner -> Skill only. |
| `paishu-cgo-agent` | Growth strategy, funnel optimization, user growth, and revenue growth. | May dispatch growth, funnel, product-business analysis, marketing-support, UX, and analytics-support Skills through Owner -> Skill only. |

Each executive owner Agent is registered by a standalone TOML file under
`portable-runtime/.codex/agents/` and mirrored to `$HOME/.codex/agents/` only
after separate authorization and parity verification. None may create a
same-named Skill, compatibility-index entry, or active route. `PAISHU Source
Route` remains the only route-bearing Skill source.

The read-only capability matrix at
`contracts/executive-skill-capability-map.json` documents likely core Skills,
support Skills, provider adapters, handoff Owners, and forbidden capabilities for
the 12 executive Owner Agents. It is advisory-only: it does not write TOML
`skills` grants, modify Skill frontmatter/triggers/runtime logic, change existing
Skill routing, or authorize any execution. The matrix can narrow Owner-level
Skill selection only after CEO/Host routing has selected an Owner, and every
active dispatch still binds exactly one Owner and must read the selected
Skill's own `SKILL.md`.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.

# PAISHU Executive Domain Owner Agents

## Read When

Before creating, routing to, validating, installing, packaging, or changing
PAISHU executive Domain Owner Custom Agents such as CTO, CFO, CIO, COO, CRO,
CMO, CDO, CCO, CBO, CNO, CQO, or CGO.

## Owner

Runtime Agent Expert + Rule Governor + Project assistant.

## Update Trigger

Executive Domain Owner Agent TOML, authority registry, Skill dispatch boundary,
CEO -> Owner -> Skill hierarchy, or Portable/Live/Current boundary changes.

## Validation

Run `python3 -B scripts/validate_paishu_executive_agents.py --portable-only` for
Portable-only changes, including the read-only executive Skill capability
matrix. After separately authorized Live mirror work, run
`python3 -B scripts/validate_paishu_executive_agents.py`,
`python3 -B scripts/audit_portable_runtime.py`, fresh-session discovery, and the
Current package gates only when a Current rebuild is explicitly authorized.

## Decision: These Are Agents

PAISHU executive Domain Owner Agents are personal Codex Custom Agents. Their
canonical definitions are standalone TOML files under:

```text
portable-runtime/.codex/agents/
```

Their live execution mirror, after separate authorization, is:

```text
$HOME/.codex/agents/
```

They are not Skills, compatibility groups, active routes, Plugins, MCP servers,
or background automations. Their resource directories must not contain
`SKILL.md`, and no same-named Skill shim may exist under
`portable-runtime/.codex/skills/` or `portable-runtime/.agents/skills/`.

The optional capability matrix is a read-only advisory contract at:

```text
portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-skill-capability-map.json
```

It lists `core_skills`, `support_skills`, provider-adapter Skills,
handoff Owners, and forbidden capabilities for each executive Owner. It is not a
TOML `skills` grant, does not bind or modify any Skill, does not change Skill
frontmatter/triggers/runtime logic, and does not create a second route.

## Responsibilities

| Agent | PAISHU Binding | Domain | Skill Dispatch Boundary |
|---|---|---|---|
| `paishu-cto-agent` | Chief Technology Officer | Technology strategy, architecture, engineering delivery, and technical risk. | Can dispatch technical professional Skills through Owner -> Skill only. |
| `paishu-cfo-agent` | Chief Financial Officer | Finance strategy, budget, cost, capital planning, and financial risk. | Can dispatch finance, analysis, reporting, strategy, and risk Skills through Owner -> Skill only. |
| `paishu-cio-agent` | Chief Information Officer | Information systems, data governance, enterprise IT, security coordination, and digital transformation. | Can dispatch IT, data, cloud, integration, collaboration, and security-coordination Skills through Owner -> Skill only. |
| `paishu-coo-agent` | Chief Operating Officer | Operating strategy, operating cadence, process execution, and cross-functional coordination. | Can dispatch operations, process, project, SOP/runbook, workflow, and automation-planning Skills through Owner -> Skill only. |
| `paishu-cro-agent` | Chief Risk Officer | Enterprise risk strategy, market risk, financial-risk coordination, and operational risk. | Can dispatch risk, compliance-support, financial-risk, security-risk, and operational-risk Skills through Owner -> Skill only. |
| `paishu-cmo-agent` | Chief Marketing Officer | Marketing strategy, market insight, campaign growth, and customer acquisition. | Can dispatch marketing, content strategy, campaign, audience, and acquisition Skills through Owner -> Skill only. |
| `paishu-cdo-agent` | Chief Data Officer / Chief Digital Officer | Data assets, data strategy, data governance, analytics, metrics decisioning, data-value realization, and enterprise digital transformation. | Can dispatch data, analytics, KPI, metric, reporting, data-governance, data-platform-planning, and digital-transformation-planning Skills through Owner -> Skill only. |
| `paishu-cco-agent` | Chief Compliance Officer | Compliance strategy, regulatory controls, policy governance, and compliance risk. | Can dispatch compliance, policy, regulated-claim, privacy, and control-evidence Skills through Owner -> Skill only. |
| `paishu-cbo-agent` | Chief Brand Officer | Brand strategy, brand identity, brand voice, and brand communications. | Can dispatch brand, voice, identity, visual-brand, narrative, and communications Skills through Owner -> Skill only. |
| `paishu-cno-agent` | Chief Negotiation Officer | Negotiation strategy, deal structure, partnership negotiation, and stakeholder alignment. | Can dispatch negotiation, business strategy, legal-support, finance-support, and stakeholder packet Skills through Owner -> Skill only. |
| `paishu-cqo-agent` | Chief Quality Officer | Quality strategy, quality management, standards assurance, and service quality. | Can dispatch QA, code/content/process quality, standards, testing, and production-readiness support Skills through Owner -> Skill only. |
| `paishu-cgo-agent` | Chief Growth Officer | Growth strategy, funnel optimization, user growth, and revenue growth. | Can dispatch growth, funnel, product-business analysis, marketing-support, UX, and analytics-support Skills through Owner -> Skill only. |

For this system, the abbreviations above are user-bound definitions. In
particular, CRO means Chief Risk Officer, CDO means Chief Data Officer / Chief
Digital Officer, CCO means Chief Compliance Officer, and CNO means Chief
Negotiation Officer.

## Skill Capability Matrix

`executive-skill-capability-map.json` is the current owner-capability map for
the 12 C-Level Owner Agents. It is designed to make the 300+ installed Skills
usable without granting every Owner every Skill. Each Owner gets:

- `core_skills`: likely first-choice Skills for that Owner's domain;
- `support_skills`: helper Skills that may participate under that Owner;
- `provider_adapter_skills`: explicit adapter Skills that still require provider
  and permission gates;
- `handoff_owners`: where the task should move when another Owner becomes
  primary;
- `forbidden_capabilities`: actions the Owner may not perform or imply.

The map is validated but advisory. The actual runtime dispatch still follows
the existing gates: CEO/Host chooses one Owner, that Owner selects the smallest
useful Skill set, and every selected Skill's own `SKILL.md` must be read before
it influences work. Some Skills are naturally cross-functional, but undeclared
shared core ownership is a validator error; every active dispatch still has
exactly one Owner.

Shared core Skills must be explicitly listed under
`intentional_shared_core_skills` with the exact owner set, primary-owner rule,
and support rule. The rule is final-artifact or final-decision domain first,
then one active primary Owner, then bounded support handoffs for all non-primary
Owners. Shared core status grants no direct Skill dispatch, A2 authorization,
platform permission, Live sync, Current rebuild, provider action, cleanup,
deletion, archive, or quarantine authority.

## EXECUTIVE_OWNER_DISPATCH_V1

This is a Host dispatch contract, not an active Skill route. Evaluate it only
after the applicable CEO, Cleaner, Governance Master, and Content Design gates
have resolved without retaining the task. It applies when substantive work maps
to a registered C-Level domain and requires Owner coordination or professional
Skills.

Select exactly one primary Owner Agent from the 12 registered Agents based on
the final decision or artifact domain. The routing-control validator includes
semantic owner derivation cases for all 12 C-Level Owners and gives
final-artifact domain precedence over supporting task or decision domains.
Ambiguous or missing semantic owner evidence returns `manual_check`; tasks that
do not require Owner coordination remain narrow-owner work.

Supporting Owners return bounded typed handoffs. The handoff contract is
machine-checked through the linked JSON Schema and inline schema hash in
`executive-owner-collaboration-rules.json`; required fields are
`schema_version`, `primary_owner`, `support_owner`, `request_reason`,
`source_context_summary`, `requested_artifact`, `evidence_refs`,
`forbidden_actions`, `validation_gates`, `decision_needed`, and
`return_contract`.

After a CEO match the legal path is
`paishu-ceo-agent -> Owner Agent -> professional Skill`; after a conclusive CEO
miss and resolution of the remaining gates it is
`Host -> Owner Agent -> Skill`. Neither Host nor CEO may bypass the selected
Owner and dispatch directly to a professional Skill.

The capability matrix is consulted only after primary Owner selection. A
missing or undiscovered target Agent returns `manual_check`; a visible Role
Mesh label must not be used as evidence that a spawned-session Agent ran.

## Authority Boundary

The legal paths are:

```text
paishu-ceo-agent -> Owner Agent -> professional Skill
Host routing -> Owner Agent -> professional Skill
```

The second path is available only after `CEO_SCOPE_V1` does not delegate and the
Host routes a narrow owner task. The Owner Agent may select, read, and invoke
professional Skills only inside its domain. The selected Skill remains a
subordinate capability with exactly one active owner for that dispatch.

These Agents do not own:

- Canonical Portable source authority;
- approval authority or A2 authorization;
- host/platform filesystem or tool permission;
- Live synchronization;
- Current rebuild;
- cleanup, deletion, archive, or quarantine actions;
- provider login, account administration, spending, or credential access;
- global routing or second/third active route creation.

`PAISHU Source Route` remains the only active route for route-bearing Skill
assets. Custom Agent names are not routes.

## CEO Relationship

`paishu-ceo-agent` remains the highest bounded execution integrator. It may
coordinate these executive Owner Agents, but it still cannot bypass them and
dispatch directly to a professional Skill. A direct CEO -> Skill edge remains
forbidden except for internal CEO-owned mechanisms already registered in the CEO
capability registry; those mechanisms are not professional Skills. Routine COO,
CRO, CMO, CDO, CCO, CBO, CNO, CQO, or CGO work does not trigger `CEO_SCOPE_V1`
just because it names an executive title; after a CEO miss, the Host may route
the narrow task through `Host -> Owner Agent -> Skill`.

## Closeout

Each executive Agent must return changed artifacts, invoked Skills, validation,
residual risk, and next safe action. If source material, acceptance criteria,
permission, or owner boundary is unclear, the Agent returns `waiting_input`,
`manual_check`, `blocked`, or `waiting_approval` rather than inventing authority.

<!-- PAISHU_META updated_at=2026-08-11T10:30+08:00 last_verified_at=2026-08-11T10:30+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

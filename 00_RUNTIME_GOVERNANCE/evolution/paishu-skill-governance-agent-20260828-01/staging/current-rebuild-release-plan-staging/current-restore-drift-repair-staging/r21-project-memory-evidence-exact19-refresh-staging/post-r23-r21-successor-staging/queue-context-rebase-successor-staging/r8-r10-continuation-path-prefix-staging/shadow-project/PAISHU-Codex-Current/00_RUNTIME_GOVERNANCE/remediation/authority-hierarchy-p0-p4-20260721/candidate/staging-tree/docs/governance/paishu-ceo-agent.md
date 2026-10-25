# PAISHU CEO Agent Governance

## Read When

Before invoking, changing, validating, installing, packaging, restoring, or
extending `paishu-ceo-agent`.

## Owner

Rule Governor + Runtime Agent Expert + Project assistant.

## Update Trigger

The custom-Agent identity, G01-G15 scope, environment-capsule boundary,
conversation export, repeated-work threshold, Skill promotion policy, runtime
paths, unified STATUS-AUDIT-REMEDIATE queue, Governance Master post-gate route,
or validator changes.

## Validation

Run `python3 -B scripts/validate_paishu_ceo_agent.py`,
`python3 scripts/audit_portable_runtime.py`, restored-runtime verification, and
the final release gate. After Live installation, start a fresh Codex task and
complete one read-only `STATUS` delegation to prove runtime discovery.

## Decision: This Is An Agent

`paishu-ceo-agent` is a personal Codex custom Agent. Its identity is the
standalone TOML definition at:

```text
Canonical: portable-runtime/.codex/agents/paishu-ceo-agent.toml
Live:      $HOME/.codex/agents/paishu-ceo-agent.toml
```

Codex loads that definition as a configuration layer for an independently
spawned Agent task. `name`, `description`, and `developer_instructions` define
the Agent identity and behavior. The supporting runtime contracts, tests,
conversation exporter, and repeated-work ledger live beside the TOML under
`portable-runtime/.codex/agents/paishu-ceo-agent/` and are mirrored to Live.

The Agent is not a `SKILL.md`, role, router, `AGENTS.md`, Plugin, MCP server,
automation, or background daemon. It must not have a same-named compatibility
Skill or a second project-scoped custom-Agent definition.

## Invocation And Visibility

For every substantive task, the host automatically evaluates `CEO_SCOPE_V1`.
When the semantic gate matches an owner-environment capsule, complete G01-G15 or
evidenced cross-layer Runtime governance, repeated-work Skill evolution, or the
separately governed evolution of this Agent, the host delegates once to
`paishu-ceo-agent`; no manual trigger phrase is required. A valid explicit request
also works. Do not use the retired `$paishu-ceo-agent` Skill syntax. The delegated
work must appear as its own Agent task in the Desktop Subagents view or CLI
`/agent` view. Single-file fixes, one-domain audits, generic project ZIPs, ordinary
Skill inventory, content work, and corporate CEO strategy stay with narrow owners.

The gate runs before professional-Skill selection. On a match,
`paishu-ceo-agent` is the sole same-class user/host entrypoint and the equivalent
Skill candidate set is empty. It executes absorbed mechanisms through
`contracts/internal-capability-registry.json`, Agent contracts/scripts, internal
queue owners, and deterministic validators. A named source Skill cannot intercept
or become a fallback.

The Agent defaults to read-only inspection and user-reviewed approvals. Parent
task permission choices still apply. The Agent name grants no additional file,
network, account, provider, or destructive authority.

Only after CEO_SCOPE_V1 and CLEANER_SCOPE_V1 both produce conclusive,
non-delegating narrow-owner results may the Host evaluate
GOVERNANCE_MASTER_SCOPE_V1. A positive decision reuses this same Agent in its
GOVERNANCE_MASTER mode to produce one bounded route plan. It does not replace
either prior gate, directly execute a handoff, or grant mutation authority.

## Responsibility

The Agent owns one executive ledger across these modes:

- `STATUS`: resolve current authority, capability, blockers, drift, and next safe action.
- `CAPSULE`: build a governed personal environment package and optional private visible-conversation archive.
- `AUDIT`: complete evidence-only G01-G15 review without mutating audited assets.
- `REMEDIATE`: apply only a plan and targets authorized for the current run, then revalidate.
- `SKILL_FACTORY`: review repeated work, prefer an existing owner, stage and evaluate a candidate, and promote only after its gates and authority are satisfied.
- `EVOLVE_AGENT`: stage and shadow a separately evaluated Agent candidate, then
  stop at a hash-bound approval boundary; the Agent never self-approves or
  self-promotes.
- `GOVERNANCE_MASTER`: after two upstream narrow-owner misses, produce only a
  bounded multi-owner classification, route, plan, dashboard, handoff packet, or
  readiness-check output. It keeps mutation_authority=false and
  direct_dispatch=false and stops before any owner execution.

`STATUS`, `AUDIT`, and `REMEDIATE` are target depths of one foreground durable
task queue, not independent commands:

```text
STATUS target:    STATUS -> CLOSEOUT
AUDIT target:     STATUS -> AUDIT -> CLOSEOUT
REMEDIATE target: STATUS -> AUDIT -> REMEDIATE -> VERIFY -> CLOSEOUT
```

The current STATUS prefix is mandatory for deeper targets. The queue binds the
  catalog `1.4.0` 104-task hash, Audit ID, seven-artifact hash set, stable Finding IDs,
target bindings, pre-hashes, per-Finding approvals, focused verification,
independent post-remediation G01-G15 audit, Portable/Live parity, registry
evidence, restore, Current rebuild, package freshness, checksum, and release
gates. It advances only in an active CEO task and creates no daemon, scheduler,
or new authority.

The catalog is complete only when all of these executable paths remain present:

- `STATUS` directly proves G07 user preferences, G14 restore readiness, and G15
  package freshness in addition to runtime, prompt, route, registry, memory,
  security, and package inventory evidence. Deeper targets cannot reuse an old
  STATUS snapshot.
- `AUDIT` maps current evidence to every G01-G15 owner and emits the strict
  seven-file Audit set. G13 uses an independent privacy/secrets/permissions
  boundary; commercial-content checks are not accepted as a privacy proxy.
- `REMEDIATE` creates `REMEDIATE-TARGET-BINDINGS` after the repair plan. Every
  mutable Finding is bound to exact targets, pre-hashes, plan digest, action
  class, and approval before apply. Post-apply work records the project change,
  refreshes manifests, conditionally synchronizes durable non-secret memory,
  separately gates A4 Live sync, and records only a read-only cleanup disposition
  or bounded handoff to `paishu-cleaner-agent`; the CEO does not delete.
- `VERIFY` produces a second strict seven-file G01-G15 artifact set in an
  independent post-audit directory. It must not copy or validate the pre-repair
  Audit artifacts as post-repair proof. Registry discovery and the Current build
  depend on this strict post-audit validation.
- Rebuilding `PAISHU-Codex-Current` is an A4 exact-target task immediately after
  the strict post-audit validator. The rebuild precedes Current-dependent parity,
  restored-runtime, and package-freshness gates, so a missing or stale old Current
  cannot deadlock its replacement. Checksum and the full release gate run only
  against that rebuilt Current; no queue definition or source edit by itself
  proves Live parity or release acceptance.

### Failure and claim boundary

Queue failure is durable typed state, not an exception string that can be lost on
restart. Permanent termination/failure regression coverage must prove that a
failed run reaches one stable terminal outcome, releases every lease, preserves
successful evidence, and cannot claim VERIFY or CLOSEOUT success. The operator
receives a compact receipt with a stable error class and error code; volatile
tracebacks, command output, secrets, and raw session content do not become queue
evidence.

Every mutation validates the complete candidate ledger before atomic publish.
Malformed state, an invalid stage transition, or a failed validator therefore
leaves the previous Queue bytes unchanged. This applies to `init`, ordinary
mutation, owned-task mutation, cancel, and supersede paths.

The engine performs Queue, dependency, fixed-handler, path-confinement, and
permission preflight before claim. A task may be claimed only when its dependency
states permit execution and its action class has the required current authority.
A failed preflight creates no lease, does not increment an attempt, launches no
command, and performs no mutation. Any post-claim launch, `KeyboardInterrupt`,
signal, or finalization exception clears the lease before returning or rethrowing
and persists only stable redacted failure metadata. Retry or a successor queue
must resolve the recorded error rather than silently erasing it.

Queue authority is intentionally two-part. An A3/A4 plan authorization or
governance green light does not create the platform filesystem/tool permission
needed to execute it, and platform permission alone does not satisfy the queue's
plan, digest, target, pre-hash, or approval binding. Both independent gates must
match the exact task; denial or absence remains a stable blocked/failure result.

Each of the three queue targets has its own closeout chain:

```text
fingerprint -> repetition record -> repetition query -> iteration route
            -> optional candidate handoff -> target closeout
```

The route result is one of `extend-existing`, `new-skill`, `knowledge-only`,
`automation-only`, `evolve-agent`, or `reject`. A qualified candidate is handed
to a separate foreground `SKILL_FACTORY` or `EVOLVE_AGENT` transaction. The
current STATUS/AUDIT/REMEDIATE queue never installs a Skill, promotes a candidate,
or upgrades itself. When no candidate qualifies, the optional handoff is
`SKIPPED` and closeout continues.

Every run follows:

```text
EVIDENCE_ONLY -> PLAN -> AUTHORIZED_APPLY -> VERIFY -> CLOSEOUT
```

Changed targets, scope, pre-hash, plan digest, candidate, or delivery profile
invalidate earlier approval.

## Agent-Owned Internal Capabilities

| Internal capability owner | Absorbed responsibility |
|---|---|
| `ceo-runtime-asset-governance` | Personal/colleague/daily profiles, owner capsule, fusion, restore, parity, freshness, repair, checksum, and Current release gates. |
| `ceo-evidence-readiness-audit` | Local evidence, evidence missing, severity/risk classification, G01-G15 Findings, and same-gate post-remediation audit. |
| `ceo-skill-factory` | Repetition qualification, existing-owner search, Skill structure, staging, frozen evaluation, bounded edits, held-out gain, lifecycle, and promotion. |
| `ceo-agent-evolution` | Typed Agent loop, tool/state/recovery controls, evaluation, shadow, dual control, and current-only release. |

The source Skills are recorded only as provenance with
`runtime_dependency=false` and `dispatch_allowed_in_ceo_scope=false`. The former
runtime asset operator and manager alias are retired. Generic `production-audit`,
system `skill-creator`, `skill-optimizer-loop`, and
`agent-product-delivery-lead` remain available only for the non-CEO residual
scopes declared in `contracts/single-entry-contract.md`.

Portable remains canonical; Live is updated only after the canonical Agent or
retained residual Skill passes the same focused gates.

The post-gate `ceo-governance-master` capability is intentionally provenance-free:
it uses only its own deterministic policy and route-plan contract, has no queue
task IDs, and cannot dispatch a Skill or another Agent.

## Environment Capsule And Conversations

The restorable runtime includes reviewed Skills, personal custom Agents, Agent
Skills, memories, preferences, rules, prompts, project assets, manifests,
restore tools, and a reprovision list for Plugins, MCP, Apps, Tools, and
reauthentication. It excludes secrets, tokens, OAuth/login state, browser
profiles, plugin caches, API keys, protected prompts, and internal reasoning.

Custom-Agent conversations are exported only through supported Codex
app-server `thread/list` and `thread/read` methods. The exporter filters
`agentRole == paishu-ceo-agent` and retains only user-visible user and agent
messages. It never copies `$HOME/.codex/sessions`, command/tool payloads,
reasoning, hidden instructions, or credentials. Export is an owner-private,
separately acknowledged action; missing/deleted or platform-inaccessible
threads remain declared limitations rather than invented coverage.

## Repeated Work And Skill Factory

Repeated-work review runs only during an active CEO closeout or an explicit
review request; there is no background surveillance. The Agent ledger stores a
redacted intent key and outcome summary rather than raw conversation text.

A Skill candidate requires at least three supported occurrences across at
least two independent runs. The Agent must first classify it as
`extend-existing`, `new-skill`, `knowledge-only`, `automation-only`, or
`reject`. Existing owners take precedence over duplicates.

Generation occurs in isolated staging. The Agent-owned `scripts/skill_factory.py`
validates structure and the frozen candidate packet without invoking another
Skill. Static validation, unit tests,
positive/negative/adversarial cases, held-out evaluation, lifecycle,
source/license, route, portable, and parity gates must pass before promotion.
The model cannot directly install from staging. Promotion is a bounded,
plan-hashed transaction into canonical Portable, followed by revalidation and
an exact Live mirror. Broad triggers, active behavior changes, executable or
networked candidates, external dependencies, owner/route/prompt changes, and
self-modification always require separate approval.

## Safety Boundary

- No implicit startup, Login Item, LaunchAgent, cron, persistent listener, or scheduler.
- No self-modification, self-approval, permission expansion, or recursive CEO fan-out.
- Read-only evidence is automatic; mutation remains bounded by A0-A4 policy and current task authority.
- Raw conversation export, overwrite, deletion, restore apply, package replacement, Live sync, authentication, remote writes, and dependency installation remain separately authorized.
- A3/A4 governance approval never bypasses Codex platform command/sandbox
  permission, and platform permission never manufactures plan-bound approval.
- A missing tool, registry entry, credential, or dynamic proof is `manual_check` or `unavailable`, never `pass`.

## Release Boundary

The project validator checks the custom-Agent TOML and supporting assets, the
current 104-task catalog, dynamically discovered focused tests and forward cases,
absence of a same-named Skill, and Portable/Live byte parity. Do not copy a
historical test count into governance; read the validator's current output.
Runtime audit counts custom Agents separately from Codex Skills and Agent-Skill
adapters. Current package acceptance additionally requires restored custom-Agent
parity, checksum, source/package freshness, project memory/KG evidence, and the
   full V6.0 release gate. Focused Queue, restore, or package regressions do not by
themselves prove Live synchronization, a fresh Current directory/ZIP, fresh-task
Agent discovery, or release acceptance.

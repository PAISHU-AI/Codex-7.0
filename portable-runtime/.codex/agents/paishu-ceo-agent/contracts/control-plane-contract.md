# CEO Run Packet Contract

Read this contract for every mode. The validator is
`../scripts/validate_ceo_run.py`.

## Host Handoff Schema

For a delegated `CEO_SCOPE_V1` decision, `routing_policy.py` emits one
machine-readable `handoff` object with exactly these four fields:

```json
{
  "route_contract": "CEO_SCOPE_V1",
  "mode": "<selected mode>",
  "match_reason": "<policy reason>",
  "scope": "<bounded scope>"
}
```

The compatible top-level `reason` remains present and its value is copied
byte-for-byte into `handoff.match_reason`. The host copies the object directly;
it must not omit a field, hand-edit the value, or rename `match_reason` to
`reason`. A non-delegating decision emits `handoff=null` and cannot manufacture
an Agent invocation.

## State And Shape

Each packet has schema `paishu-ceo-agent/run-v2`, Agent name
`paishu-ceo-agent`, one mode, one phase, and one terminal status. The minimum
shape is:

This Agent-native schema supersedes the retired Skill-era identifier
`paishu-ceo/v1`; new packets must not emit the retired identifier.

```json
{
  "schema_version": "paishu-ceo-agent/run-v2",
  "agent_name": "paishu-ceo-agent",
  "run_id": "run-20260718-001",
  "mode": "AUDIT",
  "phase": "EVIDENCE_ONLY",
  "phase_history": ["EVIDENCE_ONLY"],
  "status": "partial",
  "active_route": "PAISHU Source Route",
  "read_only_default": true,
  "background_execution": false,
  "runtime_mutation_performed": false,
  "trigger": {
    "route_contract": "CEO_SCOPE_V1",
    "source": "host-semantic-gate",
    "match_reason": "complete G01-G15 control-plane request",
    "scope": "bounded current runtime",
    "auto_triggered": true
  },
  "authority_map": {},
  "authorization": {
    "action_class": "A1",
    "approved": true,
    "plan_digest": "",
    "pre_hash": "",
    "target_realpaths": [],
    "external_side_effect": false,
    "data_leaves_device": false
  },
  "task_queue": {
    "schema_version": "paishu-ceo-agent/control-plane-queue-summary-v1",
    "queue_id": "queue-20260718-001",
    "run_id": "run-20260718-001",
    "target_mode": "AUDIT",
    "stage_order": ["STATUS", "AUDIT", "REMEDIATE", "VERIFY", "CLOSEOUT"],
    "stage_history": ["STATUS", "AUDIT"],
    "current_stage": "AUDIT",
    "state": "RUNNING",
    "revision": 7,
    "catalog_path": "/absolute/path/executable-task-catalog.json",
    "catalog_hash": "sha256:<64 lowercase hex>",
    "queue_state_hash": "sha256:<64 lowercase hex>",
    "phase_slices_digest": null,
    "status_counts": {
      "PENDING": 1,
      "READY": 1,
      "RUNNING": 0,
      "WAITING_APPROVAL": 0,
      "SUCCEEDED": 10,
      "FAILED": 0,
      "MANUAL_CHECK": 0,
      "BLOCKED": 0,
      "CANCELLED": 0,
      "SKIPPED": 0
    },
    "next_tasks": ["AUDIT-PREFLIGHT"],
    "audit_lineage": null,
    "finding_authorizations": [],
    "post_remediation_gates": {}
  },
  "domain_matrix": {},
  "findings": [],
  "capsule": {},
  "skill_candidates": [],
  "evolution": {},
  "governance_master": {},
  "repetition": {
    "substantive_run": true,
    "fingerprint_redacted": true,
    "sensitive_data_included": false,
    "record_status": "recorded",
    "database": "$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3",
    "candidate_query_performed": true
  },
  "validation_results": [],
  "outputs": [],
  "residual_risks": []
}
```

`authority_map` distinguishes project, canonical Portable, Live, `.system`,
Plugin, overlay, package, registry, App, MCP, and tool surfaces when applicable.
Never put a secret value, raw prompt, or unredacted conversation in the packet.

## Unified Control-Plane Queue

`STATUS`, `AUDIT`, and `REMEDIATE` are target depths of one foreground queue,
not independent commands. Every packet in those modes requires `task_queue` with
schema `paishu-ceo-agent/control-plane-queue-summary-v1`. The summary binds the
run and queue IDs, exact target mode, canonical five-stage order, an ordered
target-specific stage history, catalog path/hash, current queue-state hash,
revision, complete task-state counts, and the exact next READY or
WAITING_APPROVAL task IDs. A complete queue has no next task.

Target histories are prefixes of:

- `STATUS`: `STATUS -> CLOSEOUT`;
- `AUDIT`: `STATUS -> AUDIT -> CLOSEOUT`;
- `REMEDIATE`: `STATUS -> AUDIT -> REMEDIATE -> VERIFY -> CLOSEOUT`.

A separately approved ledger-only continuation may promote one terminal AUDIT
ledger with strictly validated artifacts and a succeeded or manual-check audit
closeout, without changing its Queue ID or Run ID. A partial closeout retains
its manual findings and cannot conceal failed, blocked, or cancelled tasks. Its
only legal history is
a prefix of:

```text
STATUS -> AUDIT -> CLOSEOUT -> REMEDIATE -> VERIFY -> CLOSEOUT
```

This promoted history is valid only when the Queue summary carries an exact
`paishu-ceo-agent/queue-continuation-summary-v1` marker. The marker binds the
Queue ID, Run ID, canonical raw Queue path, source and continuation revisions,
the complete Queue/task/event/stage prefix hashes, catalog and
capability-registry hashes, Audit ID, seven-artifact set, Finding snapshot, new
absent post-audit path, engine hash, authorization hash, and one-time
idempotency key. It must state `remediation_authority: false`.

The run validator accepts that promoted history only after it opens the bound
mode-0600 raw Queue, runs the strict Queue validator, hashes its canonical JSON,
and proves exact equality for Queue/Run identity, mode, revision, stage, state,
counts, next tasks, full stage history, audit lineage, and every continuation
summary field. A self-asserted summary or hash-shaped placeholder is not
continuation evidence. Direct STATUS/AUDIT/REMEDIATE summaries retain their
existing compatibility path and do not acquire this raw-ledger requirement.
An unmarked, repeated, downgraded, or skip-level `CLOSEOUT -> REMEDIATE`
transition is invalid.

Continuation adds only the missing fixed REMEDIATE/VERIFY task definitions and
one ledger event. It leaves Finding ingestion, planning, target binding, every
A3/A4 approval, runtime mutation, Live synchronization, and Current rebuild
unapproved. Those later steps retain their ordinary current-plan gates.

### PARTIAL/CLOSEOUT remediation successor

`partial-closeout-remediation-successor-link-v1` is the only direct rev0
REMEDIATE entry from an immutable `PARTIAL/CLOSEOUT` predecessor. It preserves
the Queue ID but requires a unique Run ID, a previously absent canonical Queue
path, mode `0600`, and an exact predecessor link binding path, revision, raw
SHA-256, Queue/Run identity, state/stage, current Catalog/Registry/engine, Audit
artifact set, Finding snapshot, and the predecessor plan/target/phase digests.
It does not copy predecessor task records, approvals, results, attempts, leases,
stage history, or mutation claims.

The engine rebuilds all 104 fixed definitions from Catalog `1.4.0`. The active
fixed set is derived deterministically as the dependency descendants of
`REMEDIATE-PLAN`; every other fixed task is `SKIPPED` only with a typed
`required-task-not-applicable-receipt-v1` that binds task ID, reason,
dependency disposition, successor schema, `engine_generated=true`, and
`runtime_mutation=false`. Such a record is neither success evidence nor an
ordinary discretionary skip. The only dynamic records are G08
`report_only_unbound`, the G15 parent, and its one exact14 A3 child. G08 has no
targets or authority; the G15 parent is non-executable and the child remains
pending behind a fresh plan, target-binding, approval, and prehash chain.

The predecessor link is immutable lineage, not the successor's mutable working
state. Before fresh planning, Queue `plan_digest`, `target_bindings_digest`, and
`phase_slice_bindings_digest` retain the exact predecessor values solely as the
rev0 bootstrap proof. A successful `REMEDIATE-PLAN` must replace the mutable
Queue plan digest with the SHA-256 of that Queue-bound result. A successful
`REMEDIATE-TARGET-BINDINGS` must replace the mutable target digest with the
SHA-256 of its exact current Finding bindings, release the inherited bootstrap
slice, and leave the G15 parent pending behind the current prehash chain. The
fresh phase-slice request then rebuilds the append-only child from those current
targets and prehashes before approval. At every step the predecessor values in
`successor_link` remain byte-identical and cannot be rewritten as current
authority. A missing receipt, stale digest, attempt to retain the inherited
slice after fresh target binding, phase superset, extra Finding, or direct Queue
patch fails before publication. The successor stage path is limited to
`REMEDIATE -> VERIFY -> CLOSEOUT` and cannot re-enter STATUS/AUDIT or skip a
postgate.

An already-created rev0 successor remains valid across the independently
approved engine promotion that introduces this lineage separation. Its link
retains the exact engine hash that created it, and its prebinding scope digest
is replayed only against that same allowlisted historical engine identity.
Current claims, fresh approvals, and all new receipts still bind the current
engine. This compatibility is confined to the immutable
`partial-closeout-remediation-successor-link-v1` lineage; an arbitrary engine
hash, ordinary Queue, rebound scope, changed Finding set, or modified source
link remains invalid.

The run summary carries an exact `successor_link` view. The run validator opens
the bound raw Queue, invokes the strict Queue validator, recomputes the Queue
hash, and compares Queue/Run identity, rev0 REMEDIATE history, state, counts,
next task, Catalog, all predecessor digests, the 104 fixed-task count, the typed
not-applicable count, and the exact G08/G15 scope. Any predecessor drift,
additional Finding/dynamic target, dependency expansion, missing/forged receipt,
old approval/result/lease reuse, or mutation authority fails closed. G15 can
close only through the existing delegated exact14 prerequisite validator, which
requires the fixed `REMEDIATE-REFRESH-MANIFESTS` receipt, stdout hash, and all
fourteen poststates while keeping `runtime_mutation=false` and
`finding_closed=false` until that evidence is complete.

An `AUDIT` packet at CLOSEOUT and every `REMEDIATE` packet carry
`audit_lineage`. It contains an Audit ID, origin (`current` for AUDIT or
`validated-source` for REMEDIATE), the same catalog hash as the queue, the
seven-artifact set hash, exact SHA-256 hashes for all seven canonical audit
artifacts, a finding-snapshot hash, and the unique ordered Finding IDs.
REMEDIATE Finding IDs must exactly match the packet Finding ledger.

Every REMEDIATE Finding has one `finding_authorizations` row binding its stable
ID and action classification. Approval-required fixes require an approved A3
row; accepted risk requires an A3 risk-acceptance row; manual-only work remains
`manual_check`; safe automatic candidates retain an explicit A2 `not_required`
authorization record. Applied or accepted rows bind a plan digest, current
pre-hash, and exact target realpaths. This per-Finding record supplements rather
than weakens the packet-level authorization boundary.

When the raw Queue carries `phase_slices_digest`, each fixed
`approval_required` Finding additionally reports its immutable legacy A3/A4
child authorizations. The user-facing compatibility label is deterministically
`A1 -> A3` and `A2 -> A4`; it is recorded on new children and derived for
historical children that omit it. Each child binds its parent Finding ID, slice
ID, legacy phase, user-facing label when present, exact targets, plan digest,
pre-hash, and the same queue-level partition digest. A mixed Finding cannot be
summarized as one broad A3 approval: any A4 child keeps its own A4 evidence and
final packet-level authorization.

A complete REMEDIATE packet additionally proves these named gates in
`post_remediation_gates`: focused Finding verification, a complete post-audit of
G01-G15, fresh-session registry discovery, post-fresh durable-memory settlement,
affected Portable/Live parity, restore dry-run, package freshness, checksum, and
final release. Each gate carries current evidence and must pass. Registry
`manual_check`, memory drift, or incomplete settlement evidence is an honest
non-closure state: it blocks Current and requires a fresh successor. The A1
settlement may never apply or authorize a memory union.
The queue must be `COMPLETE`, be at `CLOSEOUT`, contain no unfinished or failed
required tasks, and have every Finding terminal as fixed, manual, or accepted
risk.

`trigger` proves whether the host semantic gate or a valid explicit invocation
created the run. Auto-routing uses `CEO_SCOPE_V1`; it grants no new permission.
`phase_history` starts at `EVIDENCE_ONLY`, contains only legal forward transitions,
and ends at the current phase. Mutation history must include `AUTHORIZED_APPLY`.

## Governance Master Route Plan

`GOVERNANCE_MASTER` is intentionally outside the unified control-plane queue. Its
trigger must use `GOVERNANCE_MASTER_SCOPE_V1`, source
`host-governance-master-gate`, and `auto_triggered=true`; it never accepts an
explicit invocation. The plan requires this exact object shape:

```json
{
  "schema_version": "governance-master/route-plan-v1",
  "operation": "PLAN",
  "domains": ["memory_governance", "prompts_rules"],
  "owner_boundaries": ["project-assistant", "rule-governor"],
  "primary_owner": "rule-governor",
  "handoff_owners": ["project-assistant", "rule-governor"],
  "next_task": "host presents the bounded route plan",
  "upstream_decisions": {
    "ceo": {
      "scope": "NARROW_OWNER",
      "delegate": false,
      "safety_disposition": "continue"
    },
    "cleaner": {
      "scope": "NARROW_OWNER",
      "delegate": false,
      "safety_disposition": "continue"
    }
  },
  "blocked_actions": [
    "delete",
    "move",
    "live_sync",
    "current_rebuild",
    "skill_install",
    "permission_change",
    "provider_action"
  ],
  "mutation_authority": false,
  "direct_dispatch": false
}
```

The schema admits six operations: `CLASSIFY`, `ROUTE`, `PLAN`,
`DASHBOARD`, `HANDOFF_PACKET`, and `READINESS_CHECK`. It requires at
least two unique domains and two unique owner boundaries. Packet authorization
must remain A1 with no targets, no external side effect, no data export, and
`runtime_mutation_performed=false`. The output may name a next task but may not
execute it or manufacture an approval.

## Approval Binding

`AUTHORIZED_APPLY`, all mutating legacy A3/A4 work, and any data export require
an approval bound to:

- mode and action class;
- normalized target realpaths;
- current pre-change SHA-256 or a justified `unavailable` marker;
- reviewed plan SHA-256;
- external-side-effect and data-leaves-device flags;
- the exact private thread IDs for conversation export.

Any change invalidates approval. A plan may be `waiting_approval`; it must not claim
approved or mutate.

For phase-sliced remediation, the parent binding is evidence only. The mutable
authority is the complete partition of independent child bindings, and the
queue-level `phase_slices_digest` must match both the approval gate and every
child authorization. A user-facing A1/A2 label is compatibility metadata only:
the binding and approval retain A3/A4, and a conflicting label is invalid. A3
targets remain limited to canonical project state; Live and Current delivery
targets require A4 child authority.

## Evidence And Completion

- `EVIDENCE_ONLY` requires `runtime_mutation_performed: false`.
- `AUDIT` and `REMEDIATE` require exactly G01-G15.
- `CAPSULE` requires all fifteen inventory categories, a manifest hash, verified
  hashes and freshness, and a passing restore dry-run before `complete`.
- `EVOLVE_AGENT` requires an independently evaluated candidate and prohibits
  self-promotion; `CURRENT` additionally requires fresh-session discovery,
  passing post-fresh memory settlement, Portable/Live parity, restore and release
  verification, and current-only cleanup.
- Non-pass/non-fail domain status requires a reason.
- Findings use stable IDs such as `G13-SECRET-BOUNDARY`.
- Missing evidence is `manual_check` or `unavailable`, never `pass`.
- `complete` requires non-empty current validation results, every required gate
  passing, output existence evidence, and no open blocker residual risk.
- A substantive `CLOSEOUT` records or explicitly reports the unavailable redacted
  fingerprint and, when recorded, queries the three-occurrence/two-run gate. It
  never scans in the background.

Allowed end states are `complete`, `partial`, `waiting_approval`, `manual_check`,
and `blocked`.

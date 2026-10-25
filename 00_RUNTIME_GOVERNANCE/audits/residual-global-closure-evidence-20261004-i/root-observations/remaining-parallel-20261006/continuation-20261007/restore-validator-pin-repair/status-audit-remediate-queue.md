# STATUS-AUDIT-REMEDIATE Control-Plane Queue Contract

Read for every `STATUS`, `AUDIT`, or `REMEDIATE` run.

## Outcome

`STATUS`, `AUDIT`, and `REMEDIATE` are three ordered views of one foreground,
durable task queue. They are not unrelated commands and they do not create three
independent ledgers:

```text
QUEUE_INIT
  -> STATUS
  -> AUDIT (when target is AUDIT or REMEDIATE)
  -> REMEDIATE (when findings exist and exact authority is present)
  -> VERIFY
  -> CLOSEOUT
```

The queue target controls the maximum stage:

- target `STATUS`: run the mandatory status prefix and close out;
- target `AUDIT`: run `STATUS -> AUDIT -> CLOSEOUT`;
- target `REMEDIATE`: run `STATUS -> AUDIT -> REMEDIATE -> VERIFY -> CLOSEOUT`.

Starting from `AUDIT` or `REMEDIATE` never skips the current STATUS snapshot. A
REMEDIATE target never accepts a historical report without validating its Audit
ID, catalog hash, seven-artifact hash set, finding snapshot, and current target
pre-hashes.

One terminal AUDIT ledger may continue through the separately approved
append-only path when strict artifact validation succeeded and AUDIT closeout
is either `SUCCEEDED` or `MANUAL_CHECK`. A partial closeout retains every
manual check and may contain no failed, blocked, or cancelled task. Continuation
does not certify the manual findings as passed:

```text
STATUS -> AUDIT -> CLOSEOUT -> REMEDIATE -> VERIFY -> CLOSEOUT
```

`continue-to-remediate` is a ledger operation, not remediation approval. It
preserves Queue ID, Run ID, catalog, audit lineage, all old task records, and the
entire event/stage prefix. It appends only the fixed task definitions missing
from the REMEDIATE target, one continuation event, and one REMEDIATE stage
entry. The current catalog therefore preserves the 52-task AUDIT prefix, adds
exactly 46 tasks, and yields a 98-task fixed union with only
`REMEDIATE-INGEST-FINDINGS` READY.

This is a foreground queue. It is advanced only by an active host-routed or
explicitly invoked CEO session. It creates no scheduler, daemon, login item,
background monitor, recursive Agent, or permission expansion.

## Canonical Assets

```text
contracts/executable-task-catalog.json
scripts/task_queue.py
tests/test_task_queue.py
tests/test_queue_e2e.py
```

The canonical catalog is version `1.4.0` with exactly 104 fixed tasks. Its schema
is `paishu-ceo-agent/control-plane-task-catalog-v1`. Queue
state uses `paishu-ceo-agent/control-plane-queue-v1`. Task result and approval
packets use their matching `task-result-v1` and `task-approval-v1` schemas.

New REMEDIATE ledgers use approval contract v3. Before any A3 approval can
mutate its Queue record, the approval packet must name a canonical mode-0600,
regular, non-symlink `paishu-ceo-agent/a3-plan-authorization-bundle-v1` and its
current file SHA-256. The engine consumes that bundle under the Queue lock and
rejects missing, malformed, non-private, hash-drifted, queue-binding-drifted, or
target pre-hash/mode-drifted evidence before the atomic Queue write. The stored
approval retains the exact bundle path and digest for later Queue validation.
Existing v1/v2 ledgers remain readable; they do not acquire a retroactive
approval requirement.

### User-facing A1/A2 compatibility boundary

The host presents only the current two-level interaction model: user-facing
`A1` represents former A1-A3 work and user-facing `A2` represents former A4
work.  The durable Queue schema remains unchanged: phase-sliced child records,
task definitions, plan bundles, and approval packets retain legacy `A3`/`A4`
phases.  The deterministic mapping is `A1 -> A3` and `A2 -> A4`.

`bind-phase-slices` accepts a legacy `phase`, a user-facing
`user_action_class`, or both only when they agree. New bindings record both
values; historical A3/A4 bindings without `user_action_class` are accepted by
deriving it. A disagreement, an unknown level, or an attempt to persist A1/A2
as a phase fails before Queue mutation. The compatibility label never relaxes
exact targets, pre-hashes, approval packets, plan binding, host/platform
permission, audit lineage, or the independent A4 boundary for Live and Current.

The catalog must contain:

- the queue bootstrap task;
- a complete STATUS authority, drift, freshness, capability, user-preference,
  restore-readiness, package-freshness, and next-task view;
- exactly one domain-owner task for each of `G01` through `G15`;
- audit synthesis, seven-artifact generation, and the canonical strict artifact
  validator;
- finding ingestion, remediation planning, exact target binding before plan
  approval, current pre-hash validation, one dynamic task per stable Finding ID,
  apply barrier, project record, conditional Runtime-memory decision, manifest
  regeneration, approved Live mirror, and safe cleanup;
- focused finding verification, a second distinct seven-artifact G01-G15 audit,
  fresh-session registry discovery, a fixed read-only post-fresh memory
  settlement, exact-target A4 Current rebuild, Portable/Live parity, restore
  verification, package freshness, checksum, release gate, and final status;
- for each target mode, an explicit fingerprint, repetition record, repetition
  query, iteration route, independent candidate handoff, and closeout chain.

Every catalog task declares stage, target modes, owner, kind, action class,
dependencies, timeout, retry bound, failure policy, evidence contract, and any
allowlisted handler. Catalog validation rejects missing domains, cycles, unknown
handlers, forward dependencies, unsafe automatic commands, and target-mode
dependency gaps. G13 privacy evidence is never supplied by the commercial-content
handler; commercial distribution content is a separate G15 collector.

## Queue And Task States

Queue stages are ordered:

```text
STATUS -> AUDIT -> REMEDIATE -> VERIFY -> CLOSEOUT
```

Task states are:

```text
PENDING
READY
RUNNING
WAITING_APPROVAL
SUCCEEDED
FAILED
MANUAL_CHECK
BLOCKED
CANCELLED
SKIPPED
```

Queue states are:

```text
RUNNING
WAITING_APPROVAL
PARTIAL
BLOCKED
COMPLETE
CANCELLED
```

Dependencies are normally satisfied only by `SUCCEEDED`, `MANUAL_CHECK`, or
`SKIPPED`. The safety edge from `VERIFY-POST-FRESH-MEMORY-SETTLEMENT` to
`VERIFY-BUILD-CURRENT-PACKAGE` is stricter: only `SUCCEEDED` unlocks Current.
`WAITING_APPROVAL` is not success. A failed, blocked, or cancelled dependency
blocks its descendants. A complete queue requires its target-specific CLOSEOUT
task to succeed and no required task to remain non-terminal.

## Durable State And Concurrency

The queue is a mode-0600 JSON file created at a new absolute path. It contains:

- Queue ID, Run ID, target mode, current stage, state, revision, and catalog
  path/hash;
- absolute project root, the first isolated audit directory, and for REMEDIATE a
  required distinct isolated post-remediation audit directory;
- every task's immutable definition plus current status, attempts, lease,
  approval, result, and evidence hashes;
- an append-only event sequence recording each state transition without raw logs,
  prompts, conversations, secrets, or tool payloads.

Every mutation requires `--expected-revision`. The engine performs an atomic
replace, increments the revision once, and rejects stale writers. A claimed task
has a bounded lease. `reconcile` converts an expired RUNNING task to READY only
when retry budget remains; otherwise it becomes BLOCKED. A3/A4 tasks are never
automatically retried and require a current approval after any pre-hash, plan,
target, catalog, or queue revision binding changes.

`VERIFY-RESTORE` is excluded from generic `retry`. Its dedicated
`retry-restore` entrypoint performs a zero-write preflight against the exact
Portable/Live Runtime snapshot and the canonical restore dry-run. Until the
dry-run emits `restore_dry_run_ready=1`, exits 0, and leaves all bound Runtime
hashes unchanged, it performs zero Queue write and does not consume or reset an
attempt. Drift requires a fresh audit or memory-settlement successor.

Audit-to-remediate continuation additionally requires a mode-0600 regular
non-symlink authorization packet at an absolute normalized path. While holding
the Queue lock, the engine revalidates the exact source revision, COMPLETE
AUDIT/CLOSEOUT state, no lease/nonterminal/dynamic task, fixed task set,
catalog/registry/engine identity, Audit ID, all seven artifact hashes, Finding
snapshot, and Queue/task/event/stage prefix hashes. The packet binds an absolute
normalized canonical Queue path and a currently absent canonical post-audit
directory, but the engine must not create the latter. Queue path participates in
the deterministic one-time idempotency key, so one authorization cannot be
replayed against a cloned ledger at another path. The marker preserves the same
Queue/Run/path binding. The authorization is opened with `O_NOFOLLOW`, checked
with `fstat`, read from that same descriptor, and rejected if inode, size,
timestamps, regular-file type, or mode changes during the read. It states
`remediation_authority=false`, carries no plan or target-binding digest, and
expires on any drift. The absent post-audit pre-hash is checked again immediately
before the atomic Queue write. Any mismatch causes zero Queue-ledger mutation.

### Queue termination and supersede

A queue-level cancellation, an approval-bound supersede, and the one bounded
legacy-cancel recovery all use `paishu-ceo-agent/queue-termination-v1`. Task-level
`cancel --task-id` remains a task transition and does not terminate the queue.
The termination marker binds Queue/Run/path identity, source revision and exact
Queue pre-hash, catalog/registry/engine identity, audit and plan lineage, source
task/event/stage prefixes, every status changed to `CANCELLED`, preserved
successful-result hashes, the authorization hash, and the approval-evidence
hash. It appends exactly one termination event and, only when necessary, one
`CLOSEOUT` stage entry for termination accounting. This `CLOSEOUT` is never
represented as successful closeout: `verification_completed=false`,
`closeout_completed=false`, and `successor_required=true` are invariant.

`supersede` accepts only a current mode-0600 non-symlink
`queue-supersede-authorization-v2` packet whose Queue pre-hash, revision,
catalog, registry, engine, audit/plan/slice digests, and successful result set
still match. It requires a lease-free valid Queue and fails with zero write on
drift or replay.

`double-expired-a3-terminal-supersede-v1` is a separate, terminal-only recovery
for exactly two expired `RUNNING` A3 phase-slice leases with complete
`a3-no-overwrite-lease-claim-v1` evidence. It does not broaden the existing
single-invalid-lease contract. Its mode-0600 authorization binds the canonical
Queue path, Queue/Run IDs, revision and exact pre-hash; catalog, capability
registry, source-approval engine and recovery engine; Audit, Finding, plan,
target-binding, phase-slice-binding and phase-slices digests; both claims and
their full current post-state groups; the one approved `READY` A3 whose parent
preflight is stale; the one unapproved `WAITING_APPROVAL` A4 boundary; and the
complete successful-result count and set digest. The engine must prove there are
no other leases and resample the post-state and stale-parent evidence under the
Queue lock immediately before publication.

On success this path may only clear leases, change every nonterminal task to
`CANCELLED`, append one `QUEUE_SUPERSEDED` event, add one CLOSEOUT accounting
stage when required, and set a `queue-termination-v1` marker with
`verification_completed=false`, `closeout_completed=false`, and
`successor_required=true`. It preserves definitions, attempts, approvals,
results, command evidence, event/stage prefixes, and successful-result hashes.
It may not resume execution, invent success, run VERIFY/CLOSEOUT, continue,
rollback, publish, or delete a content target, synchronize Live, rebuild Current,
write memory, call a provider, install, change permissions, or start background
work. One/three/unexpired/non-A3/extra leases, any Queue/catalog/plan/target/slice/
result/post-state/stale-parent drift, authorization replay, or a non-private or
symlinked authorization fails with the original Queue bytes unchanged.

`successor-from-terminated` creates the only fresh continuation from a strictly
validated `superseded` terminal Queue with `successor_required=true`. It reuses
the Queue ID, requires a new Run ID plus absent canonical Queue and audit paths,
starts a new `AUDIT` target at revision zero and STATUS, and inherits no plan,
target binding, phase slice, approval, result, lease, or attempt.

### Fresh successor from a completed audit

`successor-from-complete-audit` is separate from termination, cancellation, and
`supersede`. It creates a fresh `STATUS -> AUDIT` Queue only from an unchanged,
valid `AUDIT` Queue whose state is `COMPLETE`, current stage is `CLOSEOUT`,
canonical audit validation and audit closeout both succeeded, every task is
terminal and lease-free, and no remediation continuation, plan, target binding,
or phase-slice binding is present. It never writes, cancels, or marks the
completed predecessor.

The successor link binds the predecessor Queue path/SHA-256/revision/Queue ID/
Run ID, catalog and capability-registry hashes, current engine hash, complete
audit lineage (including every strict artifact hash and artifact-set digest),
and the canonical finding-snapshot hash. The new Queue must use a new Run ID and
absent, canonical Queue and audit-directory paths. Every later load rechecks the
source Queue and those immutable bindings; source drift, a missing artifact,
catalog/registry mismatch, reused run ID, symlink, or non-AUDIT source fails
closed. This preserves a completed audit as evidence while allowing a genuinely
new G01 audit lineage; it is not a remediation or Runtime-write authorization.

`recover-superseded-cancel` is narrower. It is the only loader allowed to read
an otherwise invalid ledger produced by the former mid-stage global-cancel
transition. The engine opens both Queue and legacy authorization through the
checked mode-0600 descriptor, requires the caller's exact current Queue SHA-256,
and validates the canonical final `QUEUE_CANCELLED` event, revision increment,
all-terminal/no-lease state, direct pre-cancel stage prefix, catalog and complete
audit/plan/phase-slice bindings, old engine identity, and every bound successful
slice. Each legacy `completed_slice_evidence.result_sha256` must equal the
canonical SHA-256 of the currently stored `SUCCEEDED` result; legacy
compatibility relaxes only full-set coverage, never per-row hash truth.

The authorized pre-cancel Queue is reconstructed deterministically in memory:
remove exactly the final canonical `QUEUE_CANCELLED` event and its one automatic
final `CLOSEOUT` stage, decrement the revision once, restore `updated_at` from
the preceding event timestamp, clear `cancel_requested`, return only the tasks
changed by the global cancel from `CANCELLED` to `PENDING` without changing
their definitions, attempts, approvals, results, or dynamic dependencies, and
require every lease to remain absent. The canonical `refresh` function must then
derive the state, counts, readiness, approvals, and current stage. Recovery is
allowed only when that source state equals the authorization's `expected_state`
and its canonical JSON SHA-256 equals `old_queue_pre_sha256`; Queue/Run,
catalog, Audit, plan, target, phase-slice, event-count, and old-engine bindings
must still match. Any ambiguous or non-unique reconstruction fails closed.

Recovery preserves all existing rev113 tasks, approvals, results, events, and
stage entries; it adds only the top-level marker and one `QUEUE_SUPERSEDED`
event. Every later reload repeats the same deterministic rev112 reconstruction
from the saved rev113 source and revalidates
`legacy_authorized_source_revision` plus
`legacy_authorized_source_queue_sha256`; the execution-time check is not treated
as durable proof. Wrong revision/hash/state/identity, forged result hashes,
authorization mode or symlink, FD swap, non-exact legacy shape, fake
VERIFY/CLOSEOUT, replay, and `CANCELLED -> COMPLETE` forgeries are rejected
before atomic write.

## Execution Boundary

### Pre-binding selected-Finding scope

The default remains unchanged: without an explicit scope packet,
`REMEDIATE-TARGET-BINDINGS` must cover every actionable Finding exactly.

A current approval-contract-v3 REMEDIATE Queue may use
`bind-prebinding-scope` exactly once after canonical Finding ingestion and
before `REMEDIATE-PLAN` or any target binding. The mode-0600 packet binds the
Queue/Run/path/revision/pre-hash, catalog and engine hashes, Audit ID,
artifact-set and Finding-snapshot hashes, and a complete partition of actionable
Finding IDs into `selected_finding_ids` and `omitted_finding_ids`. Its decision
is `scope_selected`, never ordinary `approved`; `owner_role` is exactly
`rule-governor` or `host`, and both `approval_authority` and
`mutation_authority` are false. It selects scope but never manufactures user
approval.

Selected Findings remain actionable and must be bound normally. Omitted
Findings remain present as `report_only_unbound`; they receive no targets,
pre-hashes, approval, claim, execution, accepted-risk state, or removal, and are
removed only from the current apply barrier. A later scope expansion requires a
new Queue/Audit/plan/approval; the bound scope is immutable and replay expires
on any Queue, catalog, engine, audit, Finding, target, or pre-hash drift.

The validated selected-Finding set is also the only actionable set used by
target binding, phase-slice binding, the remediation approval gate, partial
approval scope, claim, execution, and the apply barrier. Omitted Findings need
no phase slices and cannot block approval of a fully bound selected set. Without
a prebinding packet, all actionable Findings remain required exactly as before.

Unknown or duplicate Finding IDs, incomplete partitions, target binding before
scope, legacy queues, scope replay, omitted Finding approval/claim, and empty
selected sets fail closed. Partial remediation approval remains downstream and
cannot retroactively manufacture a pre-binding scope.

`adopt-external-receipt` is a separate, one-time recovery for an exact selected
approved READY A4 phase slice when an independently authorized and
platform-permitted external executor already changed every bound target from its
frozen pre-hash to the exact approved post-hash before claim. A mode-0600 packet
must bind the Queue revision/hash, complete lineage and plan/scope/slice digests,
original pre-hashes, current post hashes/modes/sizes, exact Portable sources,
user approval, executor, authorization and receipt hashes, platform-permission
evidence and a one-time replay key. It grants no approval or mutation authority.

Adoption performs no target write and executes no argv. It may atomically mark
only that selected slice `SUCCEEDED` with redacted receipt evidence, then refresh
the normal barrier/stage. Pre-state, mixed-state, third-party drift, omitted
Finding, lease/result, replay, scope expansion or any evidence drift leaves the
Queue bytes and revision unchanged. It is unavailable to ordinary internal
handlers and never authorizes action before platform permission.

`scripts/task_queue.py execute` runs only exact standard-library allowlisted
handlers declared by the canonical engine. It never executes a command string
from JSON, never invokes a shell, never substitutes arbitrary arguments, and
never executes an A3/A4 task. STATUS and AUDIT evidence collectors explicitly
accept Exit Codes `[0, 1]`, where `1` means observed drift/finding rather than
executor failure. Strict artifact validators and later release gates accept only
Exit Code `0`.

Successful command evidence stores the handler, exact argv, Exit Code, byte
counts, SHA-256 hashes of stdout and stderr, and the derived boolean
`finding_signal`; an accepted collector Exit Code `1` remains successful and
sets that signal true. Historical valid evidence without the derived field is
accepted by recomputing it from immutable catalog semantics and Exit Code, but
an explicitly stored field must match. Failed command evidence omits
argv and persists only the fixed handler, Exit Code, output sizes/hashes, stable
`error_class`, and stable `error_code`; raw stdout, stderr, exception text, and
private paths never enter the Queue. The top-level failure summary contains only
`error_class`, `error_code`, `last_failed_task`, and a detail-free event window
of at most five entries. Agent inspections and aggregate judgments are claimed
and completed with a strict result packet containing a redacted summary and
current evidence references.

Before a command task is claimed, the engine verifies the project root,
allowlisted executable, fixed script inputs, and the narrow A2 write requirement.
`HANDLER_PREFLIGHTS` has exactly the same key set as `HANDLER_BUILDERS`; each
handler is explicitly project read-only, Agent-internal read-only, or the single
project manifest-writer profile. Fixed project scripts must be readable regular
non-symlink files whose realpaths remain inside the project. The manifest writer
preflights exactly `00_RUNTIME_GOVERNANCE/manifests` and its parent directories,
rejecting symlinks, non-directories, and missing write/execute permission without
creating anything. Missing dependencies and denied permissions fail with
different stable codes and zero Queue write. `TimeoutExpired`, `FileNotFoundError`,
`PermissionError`, generic `OSError`, and subprocess/finalization failures receive
separate stable class/code pairs. Every exception after claim is converted to a
redacted FAILED terminal result and clears the lease.

The default CLI output for every Queue-returning command is
`paishu-ceo-agent/queue-command-receipt-v1`. It contains Queue identity, canonical
path, current Queue SHA-256, revision/state/counts, bounded next tasks, the
redacted failure summary, and at most five detail-free events. `--summary`,
`--task`, and repeatable `--event` provide bounded filters; `--full` restores the
legacy full Queue. `validate-catalog`, `validate-queue`, and `next` retain their
existing small shapes. `validate-queue` failures map known ledger defects such as
catalog hash drift, schema mismatch, invalid JSON, path/type failures, fixed-task
definition drift, stage-history defects, post-audit drift, and failure-summary
defects to stable `QUEUE_*` error codes without echoing raw exception text or
paths. `bind-phase-slices --full` retains the legacy wrapper
`{"queue": <full>, "phase_slice_bindings": [...]}`. Every compact A3/A4 next or
selected task sets `platform_permission_required=true`.

A3/A4 mutation always follows `approve -> host/platform permission -> claim ->
exact action -> complete`. Approval never substitutes for platform permission;
failure to obtain that permission leaves the action unapplied and requires a new
binding if Queue revision, plan, target, pre-hash, or catalog identity changes.

For a v3 A3 REMEDIATE approval, `approve` additionally means the approved
packet references a persisted plan bundle whose Queue ID, canonical Queue path,
revision, Queue SHA-256, catalog hash, plan/target/slice bindings, Portable-only
scope, and every exact target pre-hash and mode still match. A reported digest
without that durable bundle is not approval evidence.

## Finding Lifecycle And Remediation

`enqueue-findings` accepts only the canonical strict `FINDINGS.jsonl` inside the
bound audit directory after `AUDIT-VALIDATE-ARTIFACTS` succeeds. It creates one
deduplicated task for every active stable Finding ID and binds:

- Audit ID and audit artifact set hash;
- Finding ID, domain, root cause, severity, owner, and action classification;
- plan digest, target realpaths, current pre-hashes, verification, and
  compensation scope when applicable;
- a deterministic idempotency key derived from Queue ID, Finding ID, catalog
  hash, and finding snapshot hash.

Action mapping is fail-closed:

| Finding action | Queue behavior |
|---|---|
| `auto_fix_safe` | A2 candidate; still waits for the queue plan gate before active Runtime mutation. |
| `approval_required` | Per-Finding A3 approval is mandatory. |
| `manual_only` | Terminal `MANUAL_CHECK`; never executed by the engine. |
| `accepted_risk` | A3 owner acceptance is required before `SKIPPED`. |

`REMEDIATE-TARGET-BINDINGS` first freezes each actionable parent target and
pre-hash. Each mutable `approval_required` Finding is then partitioned by a
separate mode-0600 `phase-slice-binding-v1` request before the remediation gate
is approved. The request may contain only non-overlapping immutable child
targets with a legacy `A3` or `A4` phase, or its agreeing user-facing `A1` or
`A2` label. Each child has its own deterministic task ID, plan digest, pre-hash
digest, idempotency key, exact target list, and approval. The parent Finding
remains in the ledger but becomes a non-executable `SKIPPED` record; only its
child tasks reach the apply barrier.

- an A3 child may target only canonical project state below `project_root`; it
  cannot include a Live path or `PAISHU-Codex-Current` delivery target;
- an A4 child keeps its independent A4 approval boundary for Live, Current, or
  other external-state targets;
- the queue records one `phase_slices_digest` over every parent-to-child
  partition. `REMEDIATE-APPROVAL-GATE` binds that digest before any child can
  proceed, and each child approval binds it again with its exact target hashes;
- a Finding target set cannot be partially applied by reusing a parent approval.
  Any target, phase, pre-hash, plan, queue revision, catalog, or slice-partition
  change requires a new approval packet.

The fixed apply barrier dynamically depends on every generated Finding task. A
Finding cannot close as fixed without its declared verification evidence. The
post-audit task family must re-observe every G domain and carry forward still-open,
manual, unavailable, or accepted-risk findings rather than silently deleting
them.

After the apply barrier, the queue records governed project evidence, accounts
for any separately approved durable memory sync, runs the fixed manifest
generator, accounts for the exact approved Live mirror, and records only a
read-only cleanup disposition or bounded handoff to `paishu-cleaner-agent`.
The CEO and queue never perform deletion. `REMEDIATE-APPROVAL-GATE` cannot become ready
until `REMEDIATE-TARGET-BINDINGS` freezes every actionable Finding target and
pre-hash.

### Typed non-filesystem resources

`REMEDIATE-TARGET-BINDINGS` may additionally bind two fixed typed resources:
`postgresql_schema` and `launchd_service`. PostgreSQL identity contains only the
loopback database/schema, exact migration-source realpath and SHA-256,
allowlisted tables/indexes, and frozen document, enabled-document, and active-
chunk counts. Launchd identity contains only the current-user domain, fixed label
`com.paishu.vector-knowledge-service`, and exact plist realpath. SQL, plist text,
shell, arbitrary commands, credentials, and provider output are forbidden as
resource identities.

The probe persists canonical allowlisted metadata and its SHA-256 only: never a
connection string, password, token, SQL row content, or raw `launchctl` output.
Bind, approve, prehash, and claim must reproduce the frozen pre-state hash.
Completion uses a distinct current postcondition receipt: PostgreSQL must contain
`003_knowledge_os_2.sql`, both bound indexes, and exactly the frozen corpus counts;
launchd must retain label/plist/program identity and be runnable. A restart may
change PID and migration changes the state hash, so completion never compares a
post-state hash to its pre-hash. Filesystem-only bindings remain compatible.

An active, unleased, unapproved REMEDIATE Queue may record one exact
`queue-engine-resume-authorization-v1` after independent evaluation. It preserves
Queue ID, catalog, Audit, Finding snapshot, and original plan digest byte-for-byte;
records old/new engine hashes; and binds current Queue prehash plus owner approval
evidence. It does not create a successor or parallel Queue, recalculate the plan,
or inherit an old approval. Current, provider reindex, external embedding,
automatic legacy reclassification, and cleanup are fixed exclusions.

### PID-prehash engine recovery

`pid-prehash-engine-recovery-authorization-v1` is a second, distinct and
single-use engine transition. It is not `compatible-resume` and cannot create a
successor. It accepts only Queue `queue-d443fa523502d1c2a5f6142e` at frozen
revision 101 when `REMEDIATE-PREHASH-CHECK` is the unique failed task, its
redacted result proves no runtime mutation, no task has a lease, the stored gate
approval carries the immediately preceding engine identity, PostgreSQL remains
an exact pre-hash match, and bounded hash reconstruction proves that only the
launchd PID changed. Label, domain, runnable state, plist hash,
ProgramArguments hash, launchctl executable-path hash, and launchctl program
hash remain exact.

The operation validates the source ledger with the stored historical approval
engine, then appends a chain-linked transition to the current engine. It clears
only the now-invalid `REMEDIATE-APPROVAL-GATE` approval/result, returns that gate
to `WAITING_APPROVAL`, resets only `REMEDIATE-PREHASH-CHECK` to `PENDING`, and
unblocks only its dependency descendants. Queue ID, catalog, Audit lineage,
Finding snapshot, original plan digest, target-binding digest, phase-slice
digest, immutable task definitions, and every other successful task record must
remain byte-equivalent. The operation preserves the REMEDIATE stage prefix and
removes only the failure-derived VERIFY/CLOSEOUT stage suffix.

The authorization binds Queue path/revision/pre-hash, old/new engine hashes,
the prior transition hash, a preserved-prefix hash, exact PostgreSQL and
launchd state hashes, and the fixed exclusions. A second recovery, changed
resource identity, extra failed task, lease, runtime mutation, rebound target,
scope expansion, raw output, secret, Current, provider reindex, external
embedding, automatic reclassification, or cleanup fails closed before the
atomic Queue write.

## STATUS Contract

STATUS is a structured current snapshot, not prose. It must cover:

- authority roots and current hashes;
- Portable/Live/package/registry/App visibility and drift;
- prompt, role, routing, Skill, memory, evidence, knowledge, Plugin/MCP/App/tool,
  restore, and release readiness;
- freshness timestamp and catalog hash;
- blockers, manual checks, unavailable capabilities, current queue counts, and
  the exact next READY or WAITING_APPROVAL tasks.

An empty authority map, unverified `healthy` claim, or missing next task is invalid.

## Audit And Post-Remediation Gates

AUDIT remains evidence-only and writes only to the new isolated audit directory.
The canonical audit validator is the Agent-local strict implementation; the
project-root script is a thin entrypoint to the same code. Parallel validators
with different acceptance semantics are forbidden. REMEDIATE binds a second,
different `post_audit_directory`; fifteen post-audit domain tasks generate a
second seven-artifact set and the same strict validator records its independent
hash lineage.

REMEDIATE can finish only after:

1. every active Finding is `SUCCEEDED`, `MANUAL_CHECK`, or explicitly `SKIPPED`;
2. focused verification passes for every fixed Finding;
3. a complete post-remediation G01-G15 audit validates;
4. fresh-session registry discovery passes, followed by
   `VERIFY-POST-FRESH-MEMORY-SETTLEMENT`; this A1 task re-audits canonical
   Portable/Live durable memory and may not write or authorize a union; drift or
   incomplete evidence requires a fresh successor plus a separately audited,
   memory-specific A3/A4 union plan. New settlements use v2 direct-root inventory
   evidence: redacted path/content fingerprints derive both root digests and the
   current difference count. A plan entry count is never settlement evidence.
   Completion rescans twice before any Queue write, and Current claim rescans
   again; unstable, unavailable, or mismatched inventory fails closed. The v1
   packet remains historical stored-record load/validation compatibility only:
   `complete` rejects every new v1 settlement before Queue publication, and
   `VERIFY-BUILD-CURRENT-PACKAGE` claim explicitly requires the latest stored
   settlement result to be successful v2 before any attempt or lease is created;
5. after an exact-target A4 approval binds current pre-hashes for the six files
   under the permanent delivery surface `输出/资产包工作区/Current/`, the Current
   build is completed; the retired compatibility path `Asset package ZIP/Current/`
   is not an approval or delivery target;
6. affected Portable/Live parity against the rebuilt Current passes;
7. `VERIFY-RESTORE` runs against the rebuilt Current through the canonical
   union-first restore gate, which proves
   both dry-run and apply conflicts fail closed before mutation; package
   freshness, checksum, and release gates then pass when applicable;
8. current-only cleanup and durable evidence closeout are explicitly accounted.

The queue engine does not run the Current builder: `VERIFY-BUILD-CURRENT-PACKAGE`
is an A4 queue operation, not a command handler. It may be claimed only after a
fresh exact-target approval and successful post-fresh memory settlement. Runtime
parity, restore verification, and package freshness depend on its completion;
they never run before either the settlement or the build.

## Closeout Iteration

Every target executes:

```text
FINGERPRINT -> REPETITION_RECORD -> REPETITION_QUERY
            -> ITERATION_ROUTE -> CANDIDATE_HANDOFF -> CLOSEOUT
```

The record task is an honest Agent/queue operation; the queue engine does not
claim that it invoked `repetition_store.py`. `ITERATION_ROUTE` must emit exactly
one of `extend-existing`, `new-skill`, `knowledge-only`, `automation-only`,
`evolve-agent`, or `reject`. With no qualified candidate the optional handoff is
`SKIPPED`. A successful handoff may name only `SKILL_FACTORY` or `EVOLVE_AGENT`
and creates an independent foreground transaction; it never installs, promotes,
recursively spawns, or self-approves inside this control-plane queue.

No ZIP, checksum, installation, or command Exit Code alone proves deliverability.

## CLI Surface

```text
task_queue.py validate-catalog --catalog <absolute-catalog>
task_queue.py init --catalog <absolute-catalog> --project-root <absolute-root> \
  --output <absolute-new-queue.json> --run-id <id> --target-mode STATUS|AUDIT|REMEDIATE \
  [--audit-directory <absolute-new-audit-directory>] \
  [--post-audit-directory <absolute-distinct-new-audit-directory>]
task_queue.py inspect --queue <absolute-queue.json>
task_queue.py next --queue <absolute-queue.json>
task_queue.py claim --queue <absolute-queue.json> --task-id <id> \
  --worker <slug> --lease-seconds <n> --expected-revision <n>
task_queue.py complete --queue <absolute-queue.json> --task-id <id> \
  --result <absolute-result.json> --expected-revision <n>
task_queue.py approve --queue <absolute-queue.json> --task-id <id> \
  --approval <absolute-approval.json> --expected-revision <n>
task_queue.py execute --queue <absolute-queue.json> --task-id <id> \
  --expected-revision <n>
task_queue.py retry|cancel|reconcile ...
task_queue.py retry-restore --queue <absolute-queue.json> \
  --expected-revision <n>
task_queue.py supersede --queue <absolute-queue.json> \
  --authorization <absolute-mode-0600-authorization.json> \
  --expected-revision <n> --expected-queue-sha256 <sha256>
task_queue.py recover-superseded-cancel --queue <absolute-legacy-cancelled-queue.json> \
  --authorization <absolute-mode-0600-legacy-authorization.json> \
  --expected-revision <n> --expected-queue-sha256 <sha256>
task_queue.py double-expired-a3-terminal-supersede-v1 \
  --queue <absolute-invalid-queue.json> \
  --authorization <absolute-mode-0600-authorization.json> \
  --expected-revision <n> --expected-queue-sha256 <sha256>
task_queue.py successor-from-terminated --predecessor <absolute-terminal-queue.json> \
  --catalog <absolute-catalog> --project-root <absolute-project-root> \
  --output <absolute-new-queue.json> --run-id <new-run-id> \
  --audit-directory <absolute-new-audit-directory>
task_queue.py successor-from-complete-audit --predecessor <absolute-complete-audit-queue.json> \
  --catalog <absolute-catalog> --project-root <absolute-project-root> \
  --output <absolute-new-queue.json> --run-id <new-run-id> \
  --audit-directory <absolute-new-audit-directory>
task_queue.py enqueue-findings --queue <absolute-queue.json> \
  --findings <absolute-FINDINGS.jsonl> --expected-revision <n>
task_queue.py continue-to-remediate --queue <absolute-terminal-audit-queue.json> \
  --post-audit-directory <absolute-new-canonical-directory> \
  --authorization <absolute-mode-0600-authorization.json> \
  --expected-revision <n>
task_queue.py validate-queue --queue <absolute-queue.json>
task_queue.py recover-pid-prehash-engine --queue <absolute-rev101-queue.json> \
  --authorization <absolute-mode-0600-recovery-authorization.json> \
  --expected-revision 101 --expected-queue-sha256 <sha256>
```

Queue-returning commands emit `paishu-ceo-agent/queue-command-receipt-v1` by
default. `--full` is the explicit opt-in for the complete Queue. `--summary`
removes task/event detail, `--task <id>` selects one compact task view,
`--event <event-name>` filters the event kind, and `--event-limit 0..20` bounds
the detail-free event window. CLI failures emit only a stable error receipt with
operation, `error_class`, `error_code`, and `last_failed_task`; raw exception text
and paths are excluded.

## Catalog-Drift Settled Mutation Recovery

A nonterminal successor whose catalog or engine drifted may enter the existing
catalog-drift termination path with `runtime_mutation=true` receipts only for:

- the fixed `REMEDIATE-REFRESH-MANIFESTS` handler after `SUCCEEDED`, a cleared
  lease, and a structurally valid redacted receipt; or
- a `SUCCEEDED`, lease-free A4 phase slice whose parent is exactly
  `G15-CURRENT-PACKAGE-FRESHNESS`, whose target set exactly equals the six
  resolved `CURRENT_PACKAGE_TARGETS`, and whose six typed SHA-256 verification
  entries are complete.

Wrong, extra, duplicate, or drifted targets; another Finding or phase; failed,
manual-check, running, leased, missing-verification, malformed-verification,
wrong-handler, and unknown mutation records remain forbidden. The historical
engine digest is derived from one consistent persisted A3/A4 approval identity
and is accepted only by the private read-only catalog-drift source validator.
It is never exposed to ordinary validation, CLI mutation, claim, retry,
continuation, authorization creation, or execution.

A terminal predecessor remains governed by its existing terminal marker and
preserved successful-result hashes. The successor policy does not reinterpret
or authorize predecessor mutations. Recovery only preserves receipt hashes for
terminal replacement; it does not rerun work, restore freshness, grant approval,
write a Queue, or mutate Portable, Live, Current, memory, cleanup, or provider
state.

Every EVOLVE_AGENT waiting bundle for this recovery must also pass the project-level
`scripts/apply_agent_evolution_promotion.py prepare` and subsequent read-only
`inspect` commands as held-out interface gates. Agent-local evolution validation
is necessary but not sufficient. Any source/waiting ledger history row must use
the complete structured `{from,to,actor,at,evidence_hash}` contract and preserve
the canonical transition lineage through `WAITING_APPROVAL`.

## Acceptance

- catalog, unit, recovery, authorization, and end-to-end queue tests pass;
- `STATUS -> AUDIT -> REMEDIATE -> VERIFY -> CLOSEOUT` lineage is machine-enforced;
- exactly 104 fixed catalog tasks, all G01-G15 tasks, the post-fresh memory
  settlement, and post-remediation gates
  are present;
- duplicate execution, stale revisions, expired leases, cancellation, retries,
  per-Finding approvals, and no-finding closure are covered;
- the 22-case cancel/supersede frozen regression is promoted into a permanent
  Rule-Governor-owned test surface without making tests or evaluators candidate
  proposal targets;
- global cancel, exact supersede, and legacy-cancel recovery emit a uniquely
  marked terminal ledger; successful task evidence remains immutable and no
  termination path can claim VERIFY or CLOSEOUT success;
- direct and uniquely marked promoted histories are distinguished; replay,
  prefix drift, task collision, unsafe paths, carried authority, and arbitrary
  reopen are rejected before atomic write;
- both distinct seven-artifact sets use the one canonical strict validator;
- all three closeouts enforce the typed iteration route and bounded foreground
  handoff contract;
- Portable/Live resources are byte-identical and the full Current release gate
  requires the queue assets and tests.


## Explicit Current memory settlement v3

V1/V2 retain strict raw Portable/Live parity and historical evidence semantics. V3 is an explicitly selected Current delivery scope. It never sets raw memory parity to true when drift exists; it carries full canonical diff lines, count and hash plus complete named before/after inventories. Only the three root aggregate files MEMORY.md, memory_summary.md, raw_memories.md, rollout_summaries/** and memory skills/** are protected read-only history. Every other path, including governed notes, must match across both roots and before/after. Unknown sources remain unknown; observed_changes is not Host attribution. Symlinks and special files fail closed.

The v3 pre-build gate binds reviewed Current profile code and its source/runtime manifests and proves the rendered single CURRENT_PACKAGE_RUNTIME.md input; it does not require an old Current ZIP to be fresh or even present. Build completion revalidates current inventories and every actual rebuilt ZIP member, rejecting additional memory members, protected names/paths and exact protected-content copies under relocated names. Freshness/checksum and other release gates remain separate requirements.

Only the active post-build VERIFY-RUNTIME-PARITY task with a successful v3 settlement may use --current-memory-profile-queue. Default audit_portable_runtime output/ok/exit retain raw diagnostics. The explicit mode reports raw_audit_ok and raw_memory_parity unchanged, and an explicitly named current_profile_ok/exit_contract; every non-memory audit gate remains mandatory. It confers no union, Live, Current build, memory or cleanup mutation authority.

Compatible-engine admission adds only the separately verified 5ecb37364e71c9a550032ca2d8aa070d60642c3f2f842801c3873eba373e3798 predecessor. Existing exact authorization, revision, queue SHA, pre-binding, no-approval/no-lease and single-use guards remain unchanged; no historical approval is rewritten.

The read-only `current_build_invocation` helper accepts only an already RUNNING approved A4 build task, extracts its exact six `current_pre_hashes` unchanged, and returns external-owner argv with `--expected-prestate`. It never recaptures authorization hashes, writes the map, claims a task or launches the builder. Existing successful v2 and explicit v3 settlements are supported; missing maps reject.

<!-- PAISHU_META updated_at=2026-09-05T11:46:27+08:00 last_verified_at=2026-09-05T11:46:27+08:00 authority_scope=portable source_hash=sha256:2d8e4ce3ec771facddb9369b0d71a78f0ed5f35814f726640af4f3b0e1382383 freshness_status=current supersedes=none -->


## Additive rights-selected v4

The v3 memory profile retains its original fixed Current contract SHA and exact cross-root equality semantics. A new fresh-memory-settlement-v4 adds source_selection={path,sha256,code_sha256,selected_inventory_sha256} and preserves the full raw Portable/Live diff and truthful raw_memory_parity. V4 may carry an already-existing governed cross-root divergence only when the complete Portable inventory is byte-for-byte stable before/after and the complete Live inventory is independently byte-for-byte stable before/after. It uses no content or path allowlist, grants no memory mutation, and rejects any add, delete, content change, mode change, hidden diff, or rewritten raw evidence during the settlement window. This is a new Queue lineage only; old q178 and earlier acceptance evidence remain unchanged.

v4 pins its own Current contract and rights selection implementation hashes. The active immutable dynamic Root decision supersedes the historical b2f3 decision without rewriting it. The Root-bound policy excludes exactly three fixed pending-rights Skill roots, verifies complete file inventories and rejects all other selected source/Live differences after each full raw inventory is computed. Raw and selected counts are policy-bound values derived from those inventories; currently raw345 and selected342. The selected index removes only the exact three rows and their exact2.33 changelog entry while preserving the current2.34 version/date/tail and all later licensed entries. A future source addition requires a new complete policy inventory, not a count-specific code change. Canonical and Live remain unchanged by projection.

The Current build invocation still requires an approved exact-six current_pre_hashes map and actual platform permission. v4 adds only the policy path and SHA arguments derived from its bound settlement. Full ZIP comparison uses the same selected inventory, validates excluded content fingerprints, projected count/index/note and the exact rebuilt ZIP. Fresh execution evidence is required; no old ZIP/release receipt is reused.

## Healthy Current acceptance v1

When a fresh audit has no G15 Finding and its only remaining actionable rows are
the report-only G01/G08 observations, `bind-prebinding-scope` may select no
mutation and omit those rows. The plan and target binding must then contain no
targets or phase slices. This is the only empty prebinding shape.

After the distinct post-audit, fresh Registry discovery, and stable v4 memory
settlement succeed, `accept-healthy-current` may settle
`VERIFY-BUILD-CURRENT-PACKAGE` without running the builder. Its private typed
packet binds the exact Queue revision and SHA, both audit lineages, plan and
target digests, exact-six Current paths and hashes, selected rights inventory,
v4 profile binding, projected ZIP validation, three checksum sidecars, and the
fresh status/restore evidence. The engine samples all six files again before its
atomic Queue write. The result records `build_performed=false`,
`runtime_mutation=false`, and `mutation_authority=false`.

This acceptance is unavailable when a G15 Finding or delegated G15 slice
exists, when any required evidence is unfinished, when the rights policy or
package drifts, or when the build task has an approval, lease, prior attempt, or
result. It never supplies A2 authority and never changes the existing delegated
rebuild path. Runtime parity, restored-runtime verification, freshness,
checksum, Current-profile release, final status, and closeout still run in their
catalog order after acceptance.

The release and freshness processes receive the same paired PAISHU_RIGHTS_SELECTION and PAISHU_RIGHTS_SELECTION_SHA256 values through the controlled caller environment; release checks that their digest equals the active v4 Queue binding. Policy data is not permission to change files, synchronize Live, delete pending-rights roots or grant redistribution rights.


Raw and selected content parity use a separate path/type/size/content view equivalent to the existing diff-r contract. File and directory permission modes are not parity metrics. The full policy source inventory still includes mode and validates it independently; this distinction never authorizes chmod. Existing empty-directory structure remains part of the comparison. Root’s prior directory-mode holdout failure is retained as historical failure evidence, followed by the corrected frozen plan.

### Additive v6 internal Current selection

The v6 fresh-session memory settlement is limited to the personal, internal-use
Current package. It binds the exact `current-internal-only` v3 policy and its
selected 354-Skill inventory, the v3/v2/base selector hashes, the Current
contract hash, and the six Current pre-change hashes. Public and colleague
selectors retain their existing scopes and are not eligible for this profile.
The v6 builder invocation passes only `--source-selection-v3` with its exact
policy path and SHA-256. Before that invocation, the approved A4 exact-six
pre-hashes must equal the settlement's pre-hashes and the six actual target
bytes. After the build, ZIP inventory, protected-memory exclusion, restore,
checksum, freshness, and release remain separate gates.

The named Portable and Live memory inventories are recorded before and after
settlement, with every raw difference reported. Stable divergence may be
reported without claiming parity, memory mutation, or a durable-memory union;
any new, removed, modified, or mode-changed memory path fails. V4 and V5
settlements and their historical source pins keep their prior semantics. This
section grants no Portable, Live, Current, memory, or publication authority.


## Exact completed epoch and native PARTIAL lifecycle

The registered `postbuild_terminal_partial.py` module supplies exactly three
Root-authorized operations through `postbuild_resume_cli.py`:
`completed-epoch-replace`, `terminal-partial`, and `continue-partial`.
Operation-specific current Root authority binds the private context digest,
Queue ID/path/revision/raw SHA, predecessor archive, actual readonly receipt,
independent history acceptance, Source/Live/engine pins, real new Current
acceptance, fresh stable metadata pair, complete delta and original Findings.
Historical contexts are readonly/archive evidence and never execution authority.

A replacement retains the full private predecessor bytes and context. It clears
only the new dedicated six verification attempts and local retry history; old
native tasks, counts, failures, results, snapshots, Source/idle parents and event
prefix remain immutable in the predecessor. Changed Source requires an actual
new independently accepted Current build and six real new fixed gates. A fresh
baseline approval does not settle Host Memory or relax append-only protection.

Terminal transition consumes six actual command receipts and the actual build
receipt, independently accepted current Source/Current bindings and same-run
fingerprint/record/query/route/handoff/project closeout evidence. It changes only
the lifecycle header to PARTIAL/CLOSEOUT, revision/time, one terminal event and
typed marker. It preserves the exact original residual Finding IDs, evidence
and acceptance clauses. It never declares COMPLETE, raw memory parity, global
acceptance or memory settlement. Ordinary SDK persistence is blocked while a
terminal marker exists; only the typed Root continuation transaction can reopen.

Continuation archives the full closed predecessor and retains an explicit
terminal-marker relationship, starts new dedicated results empty and requires
current exact authority, Source/Live/Current and complete metadata evidence.
Archive chains are limited to eight and reject cycles. Private evidence archives
are governance records, not rollback packages or alternate source authority.
The draft helper emits only unsigned metadata; Root finalizes each exact approval.

## Expired postbuild failed-attempt recovery

`recover-expired-attempt` is a narrow failed-command settlement. A fresh,
private, independently hash-bound Root recovery packet binds exact Queue CAS,
active token/checkpoint, the original private Queue bytes and verification
context, current Source/Live pins, unchanged old Current six bytes, and the
persisted COMMAND/stdout/stderr. The old context is historical evidence only.
Only an actual nonzero exit may settle FAILED; this operation never extends
lease times, manufactures a success, retries, or grants Host memory authority.
The installed Source delta is restricted to the exact six recovery targets.
Until the new Source has an independently built and accepted Current, the old
Current is explicitly stale and receives no package acceptance.

Normal in-process `_finish` can settle an expired nonzero command only after
its already persisted private COMMAND and exact stdio/token/CAS validate under
current execution authority. Expired successful settlement remains refused.
Readonly inspect may describe an expired active lease. `--historical-archive`
is permitted only with inspect and never installs an old Root context or
validates historical Source/Live/Current as present execution authority.

The existing `completed-epoch-replace` also supports a strictly
`settled_failed` predecessor: fixed-order preceding attempts all SUCCEEDED,
exactly its final settled attempt FAILED, no lease, immutable original history,
and independently verified actual failed-attempt CLI or recovery receipt plus
original nonzero COMMAND and stdio. Normal failed-attempt evidence binds its
fixed argv, previous context, pre/post Queue revision and hashes, and exact
stdio. Metadata-only failures continue to use the existing renewal contract.
This is not a completed/successful-six predecessor. It is
sealed in full; a new actual Current and fresh Root pair are required, and new
fixed attempts start empty. Terminal PARTIAL still requires all six successful
new attempts and the actual new build. Every original G08 requirement remains.

Synthetic lifecycle tests use a small representative metadata inventory to
exercise complete history, CLI and CAS behavior. A separate full 233/234
snapshot/raw-delta test preserves cardinality semantics. All test methods remain
executed; neither production raw difference counts nor timeout budgets change.

<!-- PAISHU_META updated_at=2026-10-07T14:43:19.358151+00:00 last_verified_at=2026-10-07T14:43:19.358151+00:00 authority_scope=portable source_hash=sha256:3cfd626a969c9699e01b3969447525a02e07c60d1d4a10e06810b04e98b80fa5 freshness_status=current supersedes=sha256:3cfd626a969c9699e01b3969447525a02e07c60d1d4a10e06810b04e98b80fa5 superseded_by=none -->

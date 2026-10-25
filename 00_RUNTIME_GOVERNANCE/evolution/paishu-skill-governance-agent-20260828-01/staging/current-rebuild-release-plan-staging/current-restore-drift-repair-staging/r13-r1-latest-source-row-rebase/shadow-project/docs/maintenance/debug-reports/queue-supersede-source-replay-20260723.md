# Queue Supersede Source Replay Repair - 2026-07-23

## Read When

When a PAISHU CEO durable Queue must be cancelled or superseded after its stored
REMEDIATE approvals were created by an older Queue engine, or after approved
remediation targets have already drifted and the Queue must not continue.

## Owner

Debugger + Rule Governor + Runtime Agent Expert.

## Update Trigger

`portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py`,
Queue termination marker validation, supersede authorization binding, persisted
plan-bundle validation, or terminal Queue replay semantics change.

## Validation

Run the focused supersede replay regression, the failure-governance suite, the
Queue E2E suite, `scripts/validate_paishu_ceo_agent.py`, Current package
freshness, checksum validation, and residue reporting. Full release acceptance
still requires real-HOME restore readiness and zero Portable/Live memory drift.

## Symptom

Queue `queue-a2a57966f3cba05ff17464aa`
(`00_RUNTIME_GOVERNANCE/queues/queue-20260723-023233-a2-live-agent-parity-prep.json`)
was a stale `revision=192` `PARTIAL/CLOSEOUT` ledger with no READY, RUNNING, or
WAITING_APPROVAL tasks. The user's requested disposition was to process it as an
old ledger, not to continue its failed remediation.

The first exact `supersede` attempt correctly used a mode-0600
`queue-supersede-authorization-v2` packet bound to revision 192 and Queue
prehash `275ccf18e636e6e71a5ce128fac6dea0ff35320dfb73e8482b4679f07e2afbb5`,
but the official entrypoint failed with `QUEUE_INVALID`. Direct replay showed
the message `stored approval bundle requires a bound Queue path`.

## Root Cause

Termination marker validation reconstructs the pre-termination source Queue and
revalidates it. That source replay was missing the already-validated Queue path
when checking persisted approval bundles, so valid stored approvals with
`plan_authorization_bundle_path` could be rejected during supersede.

After the source replay path was fixed, two additional historical-ledger
conditions became visible:

- stored REMEDIATE approvals can legitimately carry the old engine hash because
  they were approved before the Queue engine repair;
- approved remediation target files can drift after a Queue becomes stale, and
  that drift must block continuation, but it must not block a terminal
  supersede that performs no remediation write.

## Fix

`task_queue.py` now separates live Queue validation from terminal source replay:

- `validate_queue_termination_source()` validates a source Queue only for
  terminal cancel/supersede replay;
- terminal source replay uses the single stored REMEDIATE approval engine
  identity, while the termination marker itself remains bound to the current
  engine;
- persisted plan bundles still validate their own mode-0600 file hash,
  structure, scope, queue metadata, and canonical target path fields;
- current target hash/mode is required for normal approvals and active Queues,
  but disabled for terminal source replay and already terminated ledgers.

This does not authorize continuing a stale Queue. It only allows an exact,
hash-bound terminal disposition.

## Evidence

- Focused regression:
  `test_queue_e2e.py UnifiedQueueE2E.test_supersede_replays_source_with_persisted_approval_bundle`
  passed after simulating both an engine change and a target prehash drift.
- Failure-governance suite passed: 7 tests.
- Queue E2E suite passed: 9 tests.
- `scripts/validate_paishu_ceo_agent.py` passed after Portable-to-Live Agent
  resource synchronization.
- The stale Queue was superseded through the official entrypoint:
  `state=CANCELLED`, `revision=193`, last event `QUEUE_SUPERSEDED`,
  `termination.disposition=superseded`, and Queue SHA-256
  `83c3c53e3e66d74de4a3ce7c63a2e5b693d79febe598e7282127c5ac0dd42e97`.
- The supersede authorization hash was
  `6ca16fa8a04bf5132b341d22e9901bf1db7faf70b860dc743e12a7b0c39a46f6`.
- `scripts/build_current_package.py` rebuilt `PAISHU-Codex-Current`.
- Package freshness passed and `shasum -a 256 -c PAISHU-Codex-Current.SHA256.txt`
  reported `PAISHU-Codex-Current.zip: OK`.
- `scripts/clean_after_delivery.py --include-output-junk --include-runtime-junk`
  reported `cleanup_targets=0`.

## Residual Risk

Full restored-runtime and final release gates remained blocked by an unrelated
Live memory drift: real-HOME restore dry-run reported
`target_only=2 conflicting=3` for `portable-runtime/.codex/memories` and
`restore_dry_run_ready=0`. That memory drift is a separate high-risk governed
memory review task; it was not created by the Queue supersede repair and was not
silently reconciled here.

# Runtime Failure Governance Debug Report — 2026-07-20

## Read When

When restore readiness, restored-runtime verification, Current freshness, or the
PAISHU CEO foreground Queue appears successful after a conflict, malformed
package, failed command, missing dependency, or missing permission.

## Owner

Debugger + Rule Governor + Project assistant.

## Update Trigger

`restore_on_new_mac.sh`, `verify_restored_runtime.sh`, the Current package
contract/builder/freshness auditor, CEO `task_queue.py` failure and claim
semantics, or the project-evidence source policy changes.

## Validation

Run the focused restore, Current-contract, Current-freshness, and CEO Queue
regressions first. Then complete authorized Live parity, fresh-task Agent
discovery, post-fresh memory settlement, rebuilt Current directory/ZIP,
real-HOME restored-runtime verification, package freshness, checksum,
project-memory evidence audit, and the full V6.0 release gate in that order
before release acceptance.

## Symptoms and Reproduction

- A union conflict could be described as a safe blocked dry-run while automation
  still treated the command as successful. The correct observable pair is a
  nonzero exit plus `restore_dry_run_ready=0`; a conflict must not emit
  `restore_dry_run_complete=1`.
- An isolated target-only-memory guard proves zero-write conflict handling in a
  temporary HOME, but it does not prove that the actual current HOME is ready for
  restore. Treating `--union-first-guard-only` as full verification leaves real
  target drift unchecked.
- Portable history is intentionally condensed in Current. If builder and auditor
  independently construct or exclude that note, forged, missing, or additional
  package memory can escape the full source comparison.
- File-only inventories cannot see an unknown empty directory and can omit unsafe
  ZIP structure. A second ZIP root, path traversal, duplicate member, symlink, or
  unknown top-level entry can coexist with a newly refreshed checksum.
- A Queue command can fail after claim or be blocked by an unmet dependency or
  permission. Without permanent terminal regression, a compact typed receipt,
  and pre-claim checks, restart/retry can leave ambiguous authority or unstable
  error text.
- An append-only evidence row can be structurally valid yet bind a generated
  projection whose wall-clock `generated_at` changes at every refresh. Capturing
  that file before the fixed refresh guarantees a new stale hash even when the
  semantic runtime state is unchanged.
- A fresh-session probe can be zero-mutation from the Agent executor while the
  host refreshes Live platform memory. Treating only Agent mutation as the
  observable state hides a real Portable/Live drift before Current build.
- A generic retry of `VERIFY-RESTORE` can erase the distinction between a stale
  failed result and newly proved restore readiness unless it re-runs the
  canonical dry-run and proves governed runtime hashes are unchanged.

## Root Cause

Success and failure were represented at different layers by unrelated signals:
shell exit status, human-readable readiness text, checksum equality, file-only
hash inventories, queue task state, and platform permission. None of those alone
is sufficient. The gaps came from treating expected fail-closed behavior as
success, excluding all package memories instead of replacing only source
history, validating ZIP bytes without validating archive structure, and allowing
claim state to precede dependency/permission readiness.

The evidence recurrence was not a filesystem permission failure. It came from
using a volatile projection as durable source authority and from treating a
pre-refresh capture as if it were a content-addressed fact.

The fresh-session recurrence was also not an Agent permission or mutation
failure. The missing boundary was an explicit post-probe settlement that records
host-observed side effects independently from executor behavior, before any
Current build consumes the state.

## Fix

- Restore conflict handling now exits nonzero and emits
  `restore_dry_run_ready=0`; apply also proves abort-before-mutation.
- Full `verify_restored_runtime.sh` always runs the isolated union-first guard and
  durable-memory executor regressions, then a real HOME dry-run. Guard-only mode
  remains a focused test surface, not release evidence.
- `scripts/current_package_contract.py` owns one deterministic condensed-memory
  renderer consumed by both build and audit. The full directory and ZIP
  comparisons include the generated note and every package memory file.
- Current directory and ZIP layout checks fail closed on unknown top levels,
  symlinks, excluded/non-regular entries, a second ZIP root, absolute or
  backslash paths, traversal components, and duplicate members.
- The CEO Queue adds permanent termination/failure regression, a compact receipt
  with stable error class/code, and dependency/permission preflight before claim.
  Failed preflight creates no lease, attempt, subprocess, or mutation.
- User-facing automation levels are collapsed to A1/A2: former A1-A3 work is A1
  and auto-executes; former A4 work is A2 and requires explicit authorization.
  A2 plan approval and Codex platform command/sandbox permission remain two
  independent gates. A green light at either layer never bypasses the other, but
  once both match the same frozen plan and platform envelope, planned repair
  substeps should continue without repeated approval prompts until a binding,
  scope, target, hash, authority, or side-effect boundary drifts.
- Catalog `1.4.0` adds fixed task
  `VERIFY-POST-FRESH-MEMORY-SETTLEMENT`. It captures before/after Portable/Live
  state, derives host-side-effect evidence from digests and diff count, requires
  `agent_runtime_mutation=false`, and never writes memory or authorizes union.
- `VERIFY-RESTORE` is excluded from generic retry. Dedicated `retry-restore`
  resets only after canonical dry-run exit zero, ready marker present, not-ready
  marker absent, and no governed-runtime hash change; failure preserves the
  Queue revision, attempt, task state, and prior result.
- Active project evidence now rejects absolute paths, malformed source hashes,
  missing sources, and direct bindings to
  `00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json`. Historical
  rows remain append-only after a validated invalidation; replacements must bind
  a content-addressed contract or frozen audit artifact.

## Focused Regression Evidence

The permanent focused suite must cover at least:

- clean-HOME dry-run returns zero with `restore_dry_run_ready=1` and writes
  nothing;
- target-only, same-path, and active-prompt conflicts return nonzero with
  `restore_dry_run_ready=0` and preserve the target;
- the full restored-runtime verifier invokes both the isolated guard and real
  current-HOME dry-run;
- deterministic condensed-memory rendering and rejection of forged, missing,
  and extra package memories in both directory and ZIP comparisons;
- rejection of unknown directory top levels, package symlinks, second ZIP roots,
  unsafe/traversal names, duplicate ZIP members, corrupted ZIPs, and non-UTF-8
  checksum files as structured release failures;
- permanent Queue failure/termination across restart, compact receipt schema and
  stable error class/code, and zero-claim dependency/permission preflight.
- fresh-session settlement classification for no side effect, host-observed
  drift, and incomplete evidence, with zero Agent mutation and zero memory write;
- generic restore-retry rejection plus dedicated restore retry success,
  not-ready, timeout/launch, stale-binding, and mutation/no-reset cases;
- rejection of an active volatile runtime-manifest source, acceptance of the
  same row only after canonical invalidation, and rejection of a non-SHA-256
  active source hash.

Current focused evidence on 2026-07-20: the restore-readiness,
Current-package-contract, and Current-freshness suites completed 26/26 tests
successfully. Queue-focused results are recorded only after the permanent
failure/preflight regression lands and runs.

Focused passes are evidence for these bounded failure contracts only. They do not
mean that Live synchronization, Current rebuild/freshness, fresh-session Agent
discovery, or the full release gate has passed for the active Queue lineage.

## Regression Risk and Prevention

- Do not normalize an expected safety conflict to exit code zero; automation must
  check both process status and the ready marker.
- Keep condensed-memory rendering in the shared contract and include package
  memory in full comparisons even though personal source history is excluded.
- Keep structural directory/ZIP validation separate from checksum validation.
- Do not move dependency or permission checks after claim, and do not replace
  stable error class/code with raw exception text.
- Do not infer platform permission from A2 approval, queue state, or a human
  green light. Conversely, do not require a new human approval for each planned
  substep after the same frozen plan has both governance approval and platform
  permission; stop only on drift, expansion, or failed validation.
- Do not infer host immutability from an Agent's zero-mutation result. Settle the
  post-fresh Portable/Live state before Current build and keep durable-memory
  authority false unless separately granted.
- Do not generically retry restore verification; use only the dedicated
  hash-preserving readiness preflight.
- Do not bind append-only active evidence to wall-clock generated projections;
  use the runtime version contract, a frozen audit artifact, or another
  content-addressed source and keep release-time manifest freshness in VERIFY.
- Never promote focused regression evidence into Live, Current, discovery, or
  release acceptance without running each named final gate on the active state.

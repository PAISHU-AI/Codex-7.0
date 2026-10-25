# Cleanup Safety Contract

Read When: before routing, scanning, previewing, or applying any cleanup action.
Owner: `paishu-cleaner-agent` plus the independent host/Rule Governor.
Update Trigger: `CLEANER_SCOPE_V1`, priority semantics, protected targets,
confirmation syntax, quarantine policy, or cleanup report schema changes.
Validation: run routing evals and all package tests; destructive tests may touch
only their own temporary fixture root.

## CLEANER_SCOPE_V1

The host supplies structured semantic signals only. A passive route requires:

- an intent in cleanup, cleanup scan, storage reclamation, stale-residue review,
  or deduplication; and
- one or more explicit bounded directory targets.

A valid explicit request naming `paishu-cleaner-agent` may also route, but must
still obtain a bounded target before scanning. `CEO_SCOPE_V1` always runs first
and wins. Do not route single-file deletion, source-code clean/refactor, records
lifecycle, ordinary project maintenance, background/periodic scanning,
unbounded system/home scanning, or raw-prompt policy input.

The Agent runs only in the foreground and never becomes a daemon or scheduler.
It does not reuse old task state without a current scan.

## Two ordinary scan tiers

The scan-cost tier and P0-P4 cleanup priority are independent axes:

- `S1_FAST` is the passive default. Its default stop condition is 60 seconds or
  50,000 visited entries. It inventories names, metadata, age, Git/ignore clues,
  and cheap file-level evidence. It does not hash the ordinary file population,
  fingerprint whole candidate directories, or claim a complete reference audit.
  Deferred items are emitted through `deep_scan_queue`; S1 may recommend S2 but
  never starts it automatically.
- `S2_DEEP` requires explicit deep/dedup intent or a confirmed S1 escalation.
  Each engine batch has exactly one bounded root, a default 300-second/250,000-
  entry budget, and plan-bound Session ID, Batch ID, Zone ID, and Run ID. It
  performs bounded single-pass reference indexing (at most 64 MiB of eligible
  source text and 2,048 candidate items per batch), complete candidate-directory
  fingerprints, size/edge duplicate filtering, and exact SHA-256 only for
  surviving groups. Candidate overflow remains `unknown`, enters the deep queue,
  and requires a smaller independently bound zone/batch.

An S2 session may continue across separately validated zone batches. A partial
or expired batch cannot be resumed as if it were approval-ready: it must recheck
the root and run a new exact batch or use a smaller zone. No approval, candidate,
or plan digest crosses batch boundaries. Budget exhaustion empties P0 for that
batch. “Global” means explicit bounded zones and never `/` or undivided HOME.

`AUDIT_HIGH_RISK` is a separate governed-asset channel, not a third ordinary
scan tier and not an extension of S2.

High-risk memories, evidence/KG, preferences/user-skills, Live runtime, Current
packages, and governance mechanisms use the separate `AUDIT_HIGH_RISK` /
`REVIEW_HIGH_RISK_SELECTION` contract in `high-risk-audit-contract.md`. They do
remain outside ordinary P0-P4. Their copyback creates a review intake only:
no delete, no move, and `mutation_authority=false`.

## Frozen priority and approval matrix

| Priority | Meaning | Approval | Shipped action |
|---|---|---|---|
| P0 | Fixed OS junk with every predicate affirmative; shipped engine has no build/cache P0 | One approval after the complete list; binds Run ID + plan SHA-256 + exact targets; mutation authority and platform permission remain separate | Single-link regular files only: same-directory recovery rename, moved inode/fingerprint verification, then unlink; mismatch restores or preserves the isolated inode and blocks |
| P1 | Duplicate-content group or evidence-complete reproducible directory | None; approval cannot activate mutation | Grouped consolidation or move preview only; no apply/move implementation |
| P2 | Long-lived log, over-age backup, or ambiguous residue | One decision per item; no batch authority | Review only |
| P3 | Deferred, unknown, incomplete-evidence, or lower-confidence candidate | Never | Report only; requires a fresh bounded audit |
| P4 | Protected, prohibited, unique, unsafe, open, secret-adjacent, governance-critical, or explicitly retained asset | Never | Preserve; never actionable by Cleaner |

P0-P4 are cleanup priority classes only. None is an A0-A4 action class,
approval, platform permission, or mutation authority.

P0 is not a confidence score. Every mandatory predicate must be affirmative.
Unknown reference state, open state, realpath/device state, or regenerability is
not enough. The scanner first shows the complete exact P0 list and the estimated
space; only one subsequent whole-batch approval is needed. That approval cannot
be reused for another run, digest, path, or replacement candidate.

## Mandatory exclusions

Never follow or delete:

- `.git` trees;
- `.env`, real `.env.*`/`*.env` variants, `.envrc`, and environment secrets;
- `.env.example` (may appear only as a protected P4 recognition);
- keys, certificates, keystores, credentials, secret/token/vault files;
- `.netrc`, package-registry credentials, auth/login/browser state, cookies,
  sessions, keychains, and their backup-name variants;
- configuration and manifests;
- source assets, public/static/media/image/audio/video/document assets;
- fonts and model/checkpoint/weight files;
- a CLI-declared keep root or a directory carrying `.paishu-keep`,
  `.cleaner-keep`, or `.keep`;
- `.paishu-cleaner-txn-*` and `.paishu-cleaner-output-txn-*` recovery holds;
- symlinks, junction-like links, mount crossings, devices, sockets, and FIFOs.

Protected or secret content is never opened for duplicate hashing or semantic
reference checks. A protected directory or any descendant is also forbidden as
a scan root. Directory names and metadata may be used only to exclude them.

## Classification rules

- Backups, `.backup` trees, long-lived logs, old sequences, and staging residues
  are P2 even if an older workflow called them safe cleanup.
- P1 is a non-executable grouped consolidation/move preview. Exact duplicate
  content groups may enter P1 without selecting an original. A build/cache
  directory may enter P1 only after complete fingerprint, ignore,
  reproducibility, closed-state, Git, size, and bounded non-reference evidence.
  v1/v2, 旧版, deprecated, 废弃, copy, 副本, or `(1)` names alone are not proof;
  version candidates remain P3 until replacement evidence is verified.
- Ordinary temporary and editor residues without a fixed-safe rule are P4.
- Fixed OS metadata junk can be P0 only when untracked/not-applicable,
  unreferenced by rule, closed, single-link, bounded, and unchanged.
- Cache/build directories require current ignore evidence, a project-specific
  reproducibility proof, and an affirmative bounded reference audit. The shipped
  engine implements the first two as clues but not the third, so `node_modules`,
  `dist`, `build`, `.cache`, and similar paths remain P3.
- Logs must exceed the configured age threshold; default N is 30 days. They are
  P2, not P0/P1.
- Office lock files are P4 preserves because editor/open-state material is not a
  Cleaner action class.
- Duplicate files are content-hash groups in P1; hardlink-only groups are P4
  preserve groups with zero reclaimable space. The scanner never chooses
  which duplicate is original.

## P0 authorization and fail-closed verification

The report schema remains additively compatible as
`paishu-cleaner/scan-report-v2`. Its P0 plan is
`paishu-cleaner/p0-plan-v2` and contains Scan Tier, Session ID, Batch ID, Zone
IDs, Run ID, canonical SHA-256 digest, fixed target IDs/paths/fingerprints, and
the token format:

```text
DELETE-P0:<run_id>:<plan_sha256>
```

V2 uses priority-independent `paishu-cleaner/item-id-v2` IDs and a bound legacy
ID migration map. Legacy `paishu-cleaner/scan-report-v1` is accepted only for
read-only rendering and P1 preview; it can never authorize `apply-p0`.

`apply-p0` requires `--apply`, the exact token, and an independently supplied
`mutation_authority=true` gate. A CLI flag or P0 priority cannot manufacture
that authority. It recalculates the plan digest, checks that the fixed-target
list equals every and only P0 report item, and preflights all targets. A target is skipped if it is
missing, open/unknown, changed, protected/held, a link/mount/device, outside its
root/realpath/device boundary, or no longer matches the frozen fingerprint.
Skips are explicit in the receipt and never cause plan expansion. Missing is an
idempotent no-op. Directories remain blocked: this mutation surface accepts only
one-entry manifests for single-link regular files.

For each valid file, the engine retains a descriptor for its parent directory,
renames the exact basename to an unpredictable `.paishu-cleaner-txn-*` name in
that same directory, and verifies that the moved name still binds the frozen
device/inode, mode, size, mtime, single-link count, and content SHA-256. It then
rechecks the moved name-to-inode binding immediately before `unlink`. A moved
fingerprint mismatch restores the same inode when the original name is free.
If the original name has been recreated, restore fails, or the isolated name no
longer binds the frozen inode, the engine keeps the isolated object and returns
`blocked`; it never unlinks the conflicting object or expands to a replacement.
Receipts report exact deleted inode identities, partial outcomes, recovery state,
and the sum of frozen allocated bytes for committed unlinks.
Any traversal, permission, fingerprint, or hashing error makes the scan
incomplete and globally blocks all P0 authorization. Directory abnormal-size
checks use complete-tree logical and allocated totals. JSON, Markdown, and
receipt output paths must be new, existing-parent paths; the engine never
overwrites an existing file or symlink. Output reservations retain the complete
parent ancestor descriptor chain and verify each name-to-inode binding before
and after writing. Output failures close every retained descriptor and leave
every pathname untouched. If an ancestor was rebound, structured recovery sets
`recovery_path=null` and marks the requested path unreliable. CLI scan output
separates `cleanup_writes_performed=false` from the explicit
`report_files_created` list; `writes_performed=false` remains compatibility
metadata only. Final regular-file opens use `O_NONBLOCK`, then immediately
`fstat` and reject every non-regular type, so a FIFO swap cannot block the
reader before type validation.

Every mutation outcome records exact deleted inode identities or an explicit
blocked/missing/recovery state. Partial child deletion is always empty because
directories are not supported. The receipt never claims filesystem-wide
free-space deltas.

## P1 grouped preview boundary

The shipped engine implements only a shell-quoted, non-executable P1 preview.
There is no shipped P1 apply, move, quarantine, or permission-escalation path.
No task approval, handoff, token, target choice, or request for expanded
permission can activate one. Emit `CLEANUP_PENDING`; do not create `archive`,
`trash`, `quarantine`, or a hidden equivalent in the repository.

## Frozen candidate: approved Python bytecode cache apply

`apply-approved-pycache-v1` is an explicit narrow capability and is not a new
P0/P1/P2/P3/P4 rule. It accepts only a current, complete
`paishu-cleaner/scan-report-v2`, the same Run ID and Batch ID, its source plan
SHA-256, one separately frozen `paishu-cleaner/approved-pycache-plan-v1`, an
exact plan-bound user-approval document, and an independently supplied exact
platform-permission document. The frozen plan itself always remains
`approved=false`, `mutation_authority=false`, and `platform_permission=false`.

Every approved root must be one unchanged root from the current scan report.
Every file target must be an absolute normalized literal path, a non-symlink
single-link regular `.pyc` file directly below an explicitly listed directory
whose basename is exactly `__pycache__`. Every file binds device, inode, mode,
size, link count, and complete content SHA-256. Every directory binds device,
inode, and mode; its size may change as approved directory entries are removed.
The exact canonical order is all sorted files followed by all sorted
directories. Duplicate, overlapping, shell-expansion, glob, relative, wrong
extension, wrong directory-name, outside-root, unapproved-root, protected,
secret-adjacent, symlinked, hardlinked, cross-mount, open/unknown, changed, or
extra-entry targets block the entire preflight before its first deletion.

The whole-plan preflight has two ordered phases. Phase A runs the real open
checker for every remaining file and directory while the apply call retains no
target or ancestor file descriptor. Any externally open target, unavailable or
timed-out `lsof`, checker error, or indeterminate result blocks the complete
batch with zero deletion. The engine does not solve self-open false positives by
ignoring its current PID: a handle opened independently by the current process
still blocks Phase A. Phase B begins only after every Phase A result is
conclusively closed; it then obtains no-follow target and ancestor descriptors,
revalidates realpath containment, device, inode, mode, size, link count, complete
content SHA-256, ancestor bindings, and exact directory membership for the whole
plan. Phase B does not rerun the open checker against descriptors held by the
same apply call.

After both whole-plan phases pass, each file is re-read and rehashed through retained
dirfd and `O_NOFOLLOW` descriptors, then removed only by exact-basename
`unlink(..., dir_fd=...)`. No rename, recovery name, quarantine, glob, rmtree,
recursive delete, environment expansion, arbitrary subprocess, or general P1/P3
apply path is involved. Only after every approved file succeeds does the engine
revalidate an approved `__pycache__` inode, prove it empty, and call exact-name
`rmdir(..., dir_fd=...)`. A partial failure stops immediately and records the
irreversible exact completed prefix plus remaining suffix. Resume and
idempotence require that same plan plus its exact prior receipt; a missing target
without a receipt is drift, never inferred success. This candidate does not
authorize or perform cleanup until separately reviewed and promoted.

## Forbidden execution paths

Do not call or adapt `clean_after_delivery.py --apply`, a build/restore delete
path, `rm -rf`, `rsync --delete`, or an unreviewed recursive delete helper.
Destructive regression tests may mutate only their own freshly created temporary
fixture root. They must never import a real scan report into `apply_p0`; real P0
targets are read-only bound evidence. P2 is never a batch action; P3 is
report-only; P4 is never actionable.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.

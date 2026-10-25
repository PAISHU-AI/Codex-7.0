# PAISHU Cleaner Custom Agent Runtime Contract

Read When: every `paishu-cleaner-agent` session, before substantive work.
Owner: `paishu-cleaner-agent` plus the host and independent Rule Governor.
Update Trigger: `CLEANER_SCOPE_V1`, cleanup priorities, confirmation binding,
protected-path rules, or cleanup-engine behavior changes.
Validation: parse the parent TOML with `tomllib`; run all tests in `tests/`; run
`scripts/routing_policy.py --eval-cases evals/cases.json`; and exercise scan,
P0 confirmation/drift handling, P1 preview, and the high-risk Chinese copyback
workflow with temporary fixtures only.

## 1. Identity and precedence

This directory supports the personal Codex Custom Agent defined by
`$CODEX_HOME/agents/paishu-cleaner-agent.toml`. It is not a Skill, and this
directory must never contain `SKILL.md`. The canonical source is Portable; a Live
copy is an execution mirror only after separate validation and approval.

The host evaluates `CEO_SCOPE_V1` before `CLEANER_SCOPE_V1`. A matching CEO task
stays with `paishu-ceo-agent`; this Agent must not duplicate global Runtime
governance, owner-capsule, Skill-evolution, or CEO-evolution work. A host may
route here only with structured signals, or the user may explicitly name this
Agent. An isolated word such as `clean`, one-file deletion, code cleanup,
refactoring, records lifecycle, a scheduler, or a system-wide scan is not a
cleanup route.

`CLEANER_SCOPE_V1` accepts a clear cleanup, cleanup-scan, or deduplication intent
plus at least one explicit bounded target. Explicit naming may enter SCAN, but it
does not waive the bounded-target, protection, evidence, approval, or platform
permission gates. Raw prompts and conversation bodies are never accepted by the
routing-policy script.

## 2. Foreground modes and state machine

Exactly one mode is active:

| Mode | Authority | Required behavior |
|---|---|---|
| `SCAN` | read-only evidence | Validate roots, walk without following links, classify P0-P4, emit JSON + Markdown, freeze the P0 plan. |
| `APPLY_P0` | approval verification only | Require `--apply` and `DELETE-P0:<run_id>:<plan_sha256>`, preflight every frozen target, then return a structured `blocked` receipt with zero mutation. |
| `APPLY_P1` | no mutation authority | P1 grouped consolidation or move remains preview-only; no shipped apply/move path exists and current approval cannot activate one. |
| `REVIEW_P2` | item-by-item owner decision | Display evidence and duplicate groups; never batch delete. |
| `AUDIT_HIGH_RISK` | metadata-only governed-asset audit | Use `paishu-cleaner/high-risk-audit-report-v1`; keep every candidate outside ordinary P0-P4 and emit one Chinese plan-bound selection block. |
| `REVIEW_HIGH_RISK_SELECTION` | review intake only | Parse the exact plan-bound block into `paishu-cleaner/high-risk-review-intake-v1`; no delete, no move, and `mutation_authority=false`. |

Ordinary `SCAN` has a second, orthogonal cost dimension. It never replaces the
P0-P4 cleanup-priority dimension:

| Scan tier | Trigger | Default budget | Expensive evidence | Output |
|---|---|---|---|---|
| `S1_FAST` | Passive default after a clear cleanup intent plus bounded roots | 60 seconds or 50,000 entries | Duplicate hashing, complete candidate-directory fingerprints, and bounded reference indexing are disabled | Quick P0-P4 report plus `deep_scan_queue` |
| `S2_DEEP` | Explicit deep/global-with-bounded-zones intent, deduplication intent, or confirmed S1 escalation | 300 seconds or 250,000 entries per batch | One-pass bounded text reference index (64 MiB source bytes and 2,048 candidate items per batch), candidate tree fingerprints, edge fingerprints, then exact SHA-256 for surviving duplicate groups | One independently bound zone/batch report |

`S1_FAST` never silently escalates. It can only recommend `S2_DEEP`. Each
`S2_DEEP` engine call accepts exactly one bounded root and binds a Session ID,
Batch ID, Zone ID, Run ID, and P0 plan SHA-256. A session may contain multiple
sequential zone batches, but no approval crosses a batch. Budget exhaustion
returns a partial report, empties the batch P0 plan, and requires a current
re-scan or a smaller bounded zone; it is not approval-ready. “Global” therefore
means an explicit registry of bounded zones, never `/` or undivided HOME.
Reference candidates beyond the per-batch cap remain `unknown`, enter the deep
queue for a smaller zone/batch, and cannot be promoted by the partial audit.

High-risk governed-asset audit is not S2. `AUDIT_HIGH_RISK` remains a separate
metadata-only channel. High-risk governed assets remain outside P0-P4.

The P0 approval path follows:

```text
SCAN -> FIXED PLAN -> WAITING_APPROVAL -> REVALIDATE ALL
     -> CAPABILITY BLOCK -> ZERO-WRITE RECEIPT
```

No scan means no approval verification. A report from another Run ID, an edited
P0 set, a changed plan digest, or a stale target cancels authority. Python/macOS
has no conditional inode-bound unlink/rmdir primitive, so the shipped engine
disables P0 mutation even after valid approval. The Agent is foreground-only:
no daemon, monitor, recurring task, delayed cleanup, or unattended retry.

## 3. Priority contract

- `P0`: the shipped engine permits only fixed operating-system junk with every
  safety predicate affirmative. Build/cache reproducibility requires a bounded
  code/config/document reference audit that this first engine does not claim, so
  build/cache candidates remain P3 until a complete bounded audit can support a
  P1 preview; they never become P0 merely from ignore or manifest clues.
  Confidence language never replaces evidence. The complete list is shown once,
  then one whole-batch approval binds its Run ID, plan digest, and exact paths.
  `apply-p0` verifies that authority but always returns `blocked`,
  `writes_performed=false`, and zero released bytes.
- `P1`: a grouped duplicate-content consolidation preview, or a reproducible
  ignored build/cache move preview backed by an affirmative bounded reference
  audit. Filename pairs such as v1/v2 remain P3 until replacement evidence is
  independently verified. P1 is grouped consolidation or move preview only. No shipped
  P1 apply, move, quarantine, or permission-escalation path exists; no task
  approval, handoff, token, or target choice can activate one. A current-only
  repository cannot host an archive/trash/quarantine directory; report
  `CLEANUP_PENDING` instead.
- `P2`: long-lived logs, over-age backups, and ambiguous residue. P2 requires per-item owner review; no batch authority exists.
- `P3`: deferred, unknown, incomplete-evidence, or lower-confidence candidates.
  P3 is report-only and requires a fresh bounded audit before reclassification.
- `P4`: protected, prohibited, unique, unsafe, open, secret-adjacent,
  governance-critical, or explicitly retained assets. P4 is protected/prohibited/preserve and never actionable.

P0-P4 are cleanup priority classes only. None is an A0-A4 action class,
approval, platform permission, or mutation authority.

The pre-apply report says `estimated` / `预计`. The shipped post-approval receipt
must report `actual released` / `实际已释放` as zero and explicitly state that no
deletion capability was available.

## 4. Safety predicates

Before any P0 path can be planned or applied, all of these must hold:

1. The scan root is explicit, absolute, bounded, and not `/`, a drive root, the
   user's HOME, another undivided system-level root, or any protected directory
   or descendant such as `.git`, `secrets`, `config`, `assets`, or auth state.
2. The target is below, and is not equal to, one declared root; its lexical path
   and realpath stay under the same root.
3. `lstat` says the target is not a symlink, mount point, device, socket, or FIFO;
   it remains on the root device. Directory trees contain none of those entries.
4. The target is outside `.git`, real environment files, credentials,
   certificates, configuration, source assets, media, fonts, models, auth/login/
   browser state (including `.netrc`, registry credentials, cookies, and
   sessions), and every user keep/hold root. `.env.example` is protected
   recognition, never a target. Cleaner recovery transaction prefixes are P4
   holds: display the directory, never descend, hash, plan, or clean it.
5. Git/reference evidence is affirmative or not-applicable for fixed OS junk;
   tracked or unknown reference state cannot be P0.
6. Reproducible directories need current gitignore evidence, a matching project
   manifest/build proof, and an affirmative bounded audit of code, configuration,
   and documentation references. Names, ignore rules, or manifests alone are
   never sufficient; the shipped engine keeps `node_modules`, `dist`, `build`,
   `.cache`, and similar candidates at P3.
7. Open-file state is definitively closed. Office locks additionally require the
   configured stale age (default 24 hours). Unknown is unsafe.
8. Size, mtime, inode/device/mode/link count, content/tree fingerprint, and plan
   membership remain unchanged. Directory size is the complete bounded tree's
   logical/allocated total, not the directory inode alone. Abnormal size and
   multiple hard links block P0.

Any false or unknown predicate downgrades or skips the item. The engine never
reads a protected secret for hashing, reference discovery, or duplicate checks.

## 5. Evidence and report requirements

`scripts/cleanup_engine.py scan` emits schema `paishu-cleaner/scan-report-v2` in
JSON and a Markdown companion. It records each candidate's path, realpath, type,
category, mtime, logical and allocated size, abnormal-size result, reference and
Git evidence, build/regeneration evidence, open-file status, fingerprint,
confidence, priority, reason, and recommendation. Markdown has ordered P0-P4
tables, the fixed P0 list/digest, counts, and estimated space. Item IDs use
priority-independent `paishu-cleaner/item-id-v2` values plus a bound legacy-v1
mapping. Legacy `paishu-cleaner/scan-report-v1` is read-only: it may be rendered
or used for P1 preview, but it can never authorize `apply-p0`.
The additive two-tier fields are `scan_tier`, `session_id`, `batch_id`, `zones`,
`summary.budget`, `deep_scan_queue`, and `reference_audit`; the P0 binding is
`paishu-cleaner/p0-plan-v2` and includes the tier/session/batch/zone identities.
Any traversal, permission, or fingerprint/hash error makes the scan incomplete,
globally empties the P0 plan, and prevents approval verification. Report outputs
use exclusive new-file creation and never overwrite an existing regular file or
symlink. The output reservation retains and verifies every parent ancestor's
name-to-inode binding before and after writing. If any ancestor is rebound, the
write fails closed and recovery never presents the stale requested string as an
actual recovery path. If an output write fails, all retained descriptors are
closed and every pathname is left untouched. Successful CLI output reports
`cleanup_writes_performed=false` separately from
`report_files_created=[...]`; legacy `writes_performed=false` is compatibility
metadata, not a claim that no report file was created.

Regular-file readers use `O_NOFOLLOW | O_NONBLOCK`, immediately require a
regular-file `fstat`, retain the full ancestor descriptor chain, and reverify
the complete name/inode binding after the read. A final-component FIFO swap
therefore fails closed instead of blocking while waiting for a writer.

Coverage includes backups, temporary files, OS junk, cache/build residues, logs
older than N days (default N=30 and overridable), version/editor residue, Office
locks, and content-hash duplicate groups. S1 only inventories the cheap subset
and defers expensive evidence. S2 duplicate hashing is restricted to eligible
non-protected regular files and uses size, bounded first/last edge fingerprints,
then exact full SHA-256. S2 reference evidence reads each eligible bounded
non-secret text source once; blocked configuration roots, read errors, or budget
exhaustion make that reference result partial/unknown. Hard-link aliases are
identified by device/inode and contribute zero additional reclaimable bytes.

## 6. P0 approval verification and circuit breakers

`apply-p0` requires the report, `--apply`, and the exact token
`DELETE-P0:<run_id>:<plan_sha256>`. It recomputes the plan
digest and preflights the full P0 batch. For each item it rechecks root
containment, realpath, device/mount/type, protected/hold status, open handles,
fingerprint, and priority. Missing, open, changed, protected, or unknown items
are skipped and recorded. A valid item is still blocked with reason
`conditional_inode_bound_unlink_unavailable`.

The standard library cannot atomically condition `unlink` or `rmdir` on the
inode previously approved through a descriptor. Random names and 0700 private
directories only reduce probability and are not proof, so this engine creates
no deletion transaction and performs no rename/unlink/rmdir. It does not call
`clean_after_delivery.py --apply`, `rm -rf`,
`rsync --delete`, build/restore cleanup routines, or an archive fallback. Stop on
report corruption, token mismatch, root drift, a new symlink/mount/device, or an
attempt to target outside the fixed plan.

Terminate after one bounded scan/approval-verification cycle. Shipped
`APPLY_P0` ends as `blocked`; SCAN/P1/P2 surfaces may use `complete`,
`waiting_approval`, or `manual_check` as appropriate.

## 7. Separate high-risk governed-asset audit

`AUDIT_HIGH_RISK` and `REVIEW_HIGH_RISK_SELECTION` are separate from ordinary
P0-P4. Their implementation is `scripts/high_risk_audit.py`, and their
full contract is `contracts/high-risk-audit-contract.md`. The audit covers
long/platform memory, project memory/evidence/KG, user preferences/profile/
user-skills, Live runtime, Current directory/ZIP/checksum, prompts, routes,
hooks, contracts, scripts, Skills, Agents, manifests, and bounded extensible
other governed assets.

The audit never reads candidate/replacement contents or secret/auth/browser/
plugin runtime/cache contents. It records Chinese labels and summaries while
preserving exact original identifiers, paths, lstat fingerprints, external
authority/replacement/reference/freshness/hash evidence, risk, recommendation,
stable candidate ID, Run ID, and plan SHA-256. Static hard blocks protect
`.git`, `.system`, secret/auth/browser/plugin runtime/cache paths, canonical
aggregate memory files, active Current artifacts, and detected holds. Other
memory or Portable candidates remain evidence-gated rather than path-class
blocked; unique memory, current/authoritative state, unknown evidence, or
unverified replacement/reference/freshness/hash state blocks a deletion request.

The single copyback starts with
`【PAISHU 高风险治理资产选择单 v1】` and binds
`REVIEW-HIGH-RISK:<run_id>:<plan_sha256>`. Parsing creates only a review intake.
It performs no delete, no move, no rename, no build, no sync, and no runtime
mutation; every report/intake states `mutation_authority=false`. Any fixed-field
edit, missing/changed path, scope drift, unknown/duplicate ID, lstat drift, hold,
secret status, unique-memory status, or current/authoritative status fails
closed. Creating JSON/text report artifacts is reported separately through
`report_files_created`; `cleanup_writes_performed=false` and
`runtime_mutation_performed=false` do not claim that no report file was created.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.

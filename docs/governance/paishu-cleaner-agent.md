# PAISHU Cleaner Custom Agent Governance

## Read When

Before routing to, changing, validating, installing, packaging, or using
`paishu-cleaner-agent`, especially before any ordinary P0-P4 classification or
continuation.

## Owner

Rule Governor + Runtime Agent Expert + Project assistant.

## Update Trigger

The Cleaner TOML, `CLEANER_SCOPE_V1`, S1/S2 cost tiers or budgets, P0-P4
classification, high-risk governed asset audit/review schemas, protected-path
rules, scan report schema, plan binding, approval contract, or the
Portable-source/Live-mirror/Current-derivative boundary changes.

## Validation

While staged, run `python3 -B scripts/validate_paishu_cleaner_agent.py
--portable-only` and `python3 -B scripts/audit_runtime_version_contract.py`.
High-risk unit coverage is discovered by the Portable validator and must prove
Chinese selection parsing, plan/fingerprint drift rejection, secret/hold
protection, and zero mutation. After separately approved Live synchronization,
run the strict validator, runtime audit, restore verification, package freshness, and
`bash scripts/final_release_check.sh --package PAISHU-Codex-Current`. A separate
fresh Codex task must verify anonymous and explicit Agent discovery; disk parity
alone is insufficient.

## Identity And Route Order

`paishu-cleaner-agent` is a personal Codex Custom Agent. Its canonical identity is
`portable-runtime/.codex/agents/paishu-cleaner-agent.toml`; its same-named resource
directory contains contracts, deterministic scripts, tests, and routing evals.
It must never contain `SKILL.md`, enter a compatibility group, or acquire an
active Skill route.

Canonical Portable is the sole source authority for the runtime. Live is an authorized
execution mirror and Current is a rebuilt delivery derivative; neither becomes a
second authority, and staging presence proves neither synchronization nor release.

The Host order is fixed:

```text
safety and authority
-> CEO_SCOPE_V1
   -> delegate/refuse: stop
   -> narrow-owner miss: continue
-> CLEANER_SCOPE_V1
   -> delegate: paishu-cleaner-agent only
   -> miss: professional Skill or narrow owner
```

Passive automatic routing requires a clear foreground request to scan an exact
project/directory target, produce the P0-P4 cleanup report, or continue a current
report. It does not match an isolated cleanup word, code refactoring, one exact
file action, records lifecycle, Git cleanup, an internal post-delivery hook,
background monitoring, a scheduler, or an unbounded root/Home scan.

Ordinary cleanup has two cost tiers, independent of P0-P4 priority. `S1_FAST` is the
passive default, stops at 60 seconds or 50,000 entries, and emits a
`deep_scan_queue` instead of performing whole-population duplicate hashing,
complete candidate-directory fingerprints, or bounded reference indexing.
`S2_DEEP` requires explicit deep/deduplication intent or a confirmed S1
escalation. It runs exactly one bounded root/zone per batch, defaults to 300
seconds or 250,000 entries, and binds Session ID, Batch ID, Zone ID, Run ID, and
one batch-specific plan digest. Its reference pass is additionally capped at 64
MiB of eligible source text and 2,048 candidate items; overflow remains unknown
and must be retried as a smaller independently bound zone. S1 never starts S2
silently, and no plan or approval crosses a batch boundary.

A bounded request to surface possibly stale governed assets routes only after a
conclusive CEO miss and uses `AUDIT_HIGH_RISK`. Complete cross-layer Runtime
governance still routes to `CEO_SCOPE_V1`; the Cleaner cannot become a parallel
owner. `AUDIT_HIGH_RISK` is outside ordinary P0-P4 and covers:

- long/platform memory;
- project memory, evidence, and knowledge-graph assets;
- user preferences, profile, and user-skills;
- Live runtime mirrors;
- Current directory, ZIP, checksum, and package artifacts;
- prompts, routers, hooks, contracts, scripts, Skills, Agents, and manifests;
- other bounded governed assets that may be stale.

## State And Authority

The Cleaner is read-only by default and uses this bounded lifecycle:

```text
SCAN -> REPORT -> WAITING_APPROVAL -> APPROVAL_VERIFY -> BLOCKED_ZERO_MUTATION -> CLOSEOUT
```

Every current scan emits `paishu-cleaner/scan-report-v2` with a stable Run ID, plan hash,
exact scope root, thresholds, protected paths, candidate metadata, reference and
regeneration evidence, action class, and pre-state fingerprints. Mutation cannot
add a target that was absent from the approved report. Any legacy report is
read-only and cannot authorize `apply-p0`.

| Level | Evidence threshold | Priority-only handling |
|---|---|---|
| P0 | Every fixed-safe system-junk predicate is affirmative. | Show the complete batch and verify independent plan-bound approval and platform capability. The registered CLI calls `apply_p0` with its default `mutation_authority=false` and returns `blocked` with zero cleanup mutation. Python API mutation branches and narrow pycache candidate functions physically exist, but their presence grants no execution authority; the current Agent boundary remains zero P0 writes and no conditional inode deletion capability is asserted. |
| P1 | Exact duplicate evidence, or reproducible ignored build/cache evidence plus a complete bounded non-reference audit, is affirmative. | Grouped consolidation or move preview only; there is no shipped move/apply path and no mutation authority. |
| P2 | Long-lived logs, over-age backups, or other item-specific judgment needs owner context. | Per-item owner review only; no batch authority exists. |
| P3 | Evidence is deferred, unknown, incomplete, or lower-confidence. | Report-only; a fresh bounded audit is required before reclassification. |
| P4 | The asset is protected, prohibited, unique, unsafe, open, secret-adjacent, governance-critical, or explicitly retained. | Protected/prohibited/preserve and never actionable by Cleaner. |

P0-P4 are cleanup priority classes only. They are not A0-A4 action classes,
approval, platform permission, or mutation authority.

The P0 approval-verification phase re-runs `lstat`, realpath containment,
open-handle, protected-path, and fingerprint checks. Changed, missing, opened,
protected, or out-of-scope items are skipped and recorded. In the registered CLI and current Agent execution scope, even a fully valid
batch returns `blocked`, `writes_performed=false`, and zero actual released bytes.
No target deletion or rename is performed in that scope. This statement does not
claim that the imported Python API contains no mutation implementation; an
unapproved candidate branch is not a promoted or authorized execution path.

## High-Risk Chinese Review Channel

The high-risk channel uses four versioned schemas:

```text
paishu-cleaner/high-risk-audit-request-v1
paishu-cleaner/high-risk-audit-report-v1
paishu-cleaner/high-risk-selection-plan-v1
paishu-cleaner/high-risk-review-intake-v1
```

The audit presents category, summary, risk, reasons, and recommendation in Chinese
while preserving the original identifier and exact normalized path unchanged. It
does not read or reproduce raw memory/preference/secret contents. Every candidate
has `ordinary_cleanup_priority=null` and `mutation_authority=false`; high-risk
candidates remain outside P0-P4.

Filename or modification time never proves staleness. A deletion request is
eligible only when authority is explicitly superseded, a verified unchanged
replacement exists, bounded references are absent, freshness is stale, external
hash evidence is verified, unique-memory status is cleared, no hold/secret state
exists, risk is bounded, and the recommendation is deletion-review. Canonical
aggregate memories (`MEMORY.md`, `memory_summary.md`, `.ai_project.md`), `.git`,
`.system`, secrets/auth/browser/plugin state, detected keep/hold roots, and the
active Current directory/ZIP/checksum remain static hard blocks even if caller
metadata claims they are obsolete.

The copyback block is delimited by
`【PAISHU 高风险治理资产选择单 v1】` and `【选择单结束】`.
The user may copy it back after changing only `选择：` to `保留`, `申请删除`, or
`进一步复核`. `REVIEW_HIGH_RISK_SELECTION` verifies its Run ID, plan SHA-256,
review binding, candidate ID, original identifier, exact path, and current
fingerprint, then emits review intake only. `申请删除` is not deletion approval:
the intake remains `mutation_authority=false`, exposes no delete/move command, and
does not trigger Live synchronization or Current rebuild. Changed or missing
paths, fingerprints, authority/replacement/reference/freshness evidence,
unique-memory state, holds, or secret boundaries require a fresh audit.

## Protected And Conservative Boundaries

- Never traverse symlinks, cross the resolved scope root or mount boundary, or
  operate on sockets, devices, FIFOs, `/`, or an unbounded Home target.
- Never open or hash `.git`, `.env*`, secrets, keys, certificates, credentials,
  auth state, protected configuration, fonts, models, or user-retained material.
- `.gitignore`, mtime, filename patterns, zero length, or a duplicate hash are
  supporting evidence only; none independently authorizes deletion.
- `node_modules`, `.cache`, `dist`, and `build` require positive, current
  regeneration and complete bounded reference proof. Their names alone never
  produce P0; incomplete evidence remains P3, while complete affirmative proof
  may support only a P1 grouped preview.
- Office lock and editor residue require a stale-age and open-handle check;
  protected/open evidence is P4 and incomplete evidence remains P3.
- Hard links do not count as independently reclaimable duplicate space.
- Existing project scripts that call `rm -rf`, `rsync --delete`, replacement
  `shutil.rmtree`, or `clean_after_delivery.py --apply` are not Cleaner apply
  surfaces.

## Current-Only Workspace Rule

Inside this PAISHU runtime workspace, P1 must not create repository-local
`archive/`, trash, backup, or staging roots. Choosing an observation period keeps
the delivery in `CLEANUP_PENDING` until a separately approved external destination
or final disposition is resolved. The Cleaner cannot claim Current package or
release closeout while that state remains.

## Delivery And Discovery

Current candidate status: this A2 isolated staging tree contains the strict
two-tier, scan-first Cleaner P0-P4 candidate. Canonical Portable remains the sole
source authority; this staging tree does not prove authorized Portable promotion,
Live execution-mirror synchronization, Current derivative rebuild, or fresh-task
discovery.

Promote Portable first, run the Portable-only validator, then synchronize only
the exact Cleaner TOML/resource tree and changed routing files to Live. Do not use
whole-tree `rsync --delete` when unrelated drift exists. Rebuild manifests and
Current only after both Custom-Agent validators and affected parity checks pass.

The current task cannot prove a newly installed Agent was registered if the host
tool list was created before installation. After synchronization, use a fresh task
for an unnamed semantic positive, explicit positive, isolated-word negative, and
CEO-conflict negative. Until then, discovery status is `manual_check`.

<!-- PAISHU_META updated_at=2026-10-01T05:58:20+00:00 last_verified_at=2026-10-01T05:58:20+00:00 authority_scope=project source_hash=sha256:c77fcb5b2e1244beeade1cfe84664abae640307b968a45b1c07430428a30ea66 freshness_status=current supersedes=none superseded_by=none -->

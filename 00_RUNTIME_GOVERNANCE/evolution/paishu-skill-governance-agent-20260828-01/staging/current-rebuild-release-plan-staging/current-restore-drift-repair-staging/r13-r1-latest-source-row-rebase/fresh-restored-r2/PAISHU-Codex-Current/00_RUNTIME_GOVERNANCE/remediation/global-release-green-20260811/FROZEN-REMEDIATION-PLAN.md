# Global Release-Green Remediation — Frozen Plan

## Read When

Continuing the 2026-08-11 `CEO_SCOPE_V1 / REMEDIATE / GLOBAL_CONTROL_PLANE`
work after the fresh STATUS → AUDIT evidence recorded below.

## Owner

`paishu-ceo-agent` prepares the bounded plan. Host, A1/A2 approval, platform
permission, the Queue engine, and an independent reviewer retain their own
decisions.

## Update Trigger

Any pre-hash, audit finding, approved target, or platform permission changes.
Do not edit this frozen plan: create a successor plan and retain this one.

## Validation

Recalculate every hash in the companion
`STATUS-AUDIT-HASH-REPORT.md`; rerun the source/audit sequence in §10 before
any apply. A pre-hash mismatch is a failure-stop.

## Plan State And Authority

- Plan created: `2026-08-11T23:59:00+08:00`.
- Current task authority: **A1 only**, limited to creating this plan and its
  read-only status/hash report in this new remediation directory.
- This document creates no Queue, approval, platform permission, A2 authority,
  Live mirror, Current build, deletion, Cleaner task, provider call, or remote
  action.
- Canonical authority remains `portable-runtime/`; no source content is
  changed by this plan.

## Fresh STATUS → AUDIT Snapshot

Fresh evidence was rerun in this foreground task beginning
`2026-08-11T23:58:17+08:00` and re-hashed through
`2026-08-11T23:59:00+08:00`.

| Command | Observed result |
|---|---|
| `python3 -B scripts/audit_runtime_version_contract.py` | PASS: runtime `6.0.3`, no errors. |
| `python3 -B scripts/audit_skill_execution_tiers.py` | PASS: 332 active skills, no errors. |
| `python3 -B scripts/validate_runtime_routing_controls.py` | PASS: Host Project Control static controls 3 positive / 2 negative; no route or dispatch authority created. |
| `python3 -B scripts/audit_portable_runtime.py` | FAIL: eight Portable→Live content conflicts, 7 skill paths and 1 CEO runtime path; memory drift also remains. |
| `python3 -B scripts/audit_project_memory_evidence.py` | FAIL: 21 `source hash mismatch` findings; 1,431 evidence and 1,121 invalidation records were read. |
| `python3 -B scripts/audit_asset_pack_freshness.py --package '输出/资产包工作区/Current'` | FAIL: Current ZIP is stale against Portable and the full source contract; layout and checksum still pass. |
| `bash scripts/restore_on_new_mac.sh --dry-run` | FAIL: skills `target_only=0/conflicting=7`; memories `7/6`; agents `0/1`; `restore_dry_run_ready=0`. |
| `bash scripts/final_release_check.sh --source-only` | Exit 1 after its 65 + 14 + 14 boundary tests passed. It is fail-fast; downstream release checks are not claimed as run. |

The full evidence and all current SHA-256 values are frozen in the companion
report. Earlier green receipts are historical only.

## Queue And Approval Reuse Decision

No active compatible Queue exists and none is created by this plan.

| Candidate | Current read-only status | Exact non-reuse reason |
|---|---|---|
| `queue-20260810-041640-fresh-discovery-knowledge-audit-successor.json` (`6ec049cf…99abc`) | `validate-queue` accepts it as historical `COMPLETE`, revision 102. | Its audit lineage is `audit-20260810-041640`; `FINDINGS.jsonl` hash is the empty SHA-256, it is terminal, and `plan_digest`/`target_bindings_digest` are null. It cannot bind the current 21 evidence, parity, restore, or Current findings. |
| `queue-20260809-081500-memory-union-audit-successor.json` (`db2a72e5…d5fa`) | Historical `COMPLETE`, revision 104. | Older terminal lineage; no current pre-hash or target binding. |
| `queue-20260810-191500-g01-agent-parity-audit-successor.json` (`b08564f1…0f0d`), `queue-20260810-010500-g01-memory-union-fresh-audit.json` (`1a87eeb2…6400`), `queue-20260809-052700-audit-verdict-successor.json` (`70aa2adf…d37`) | `QUEUE_LEDGER_INVALID`. | Not eligible as an active source. |

The catalog hash is current at `8fe9a402be56eb229143df789612a794b925d797217092971f1c4b661ea232fe`, but that alone does not refresh historical audit/findings/approval bindings. Any future Queue candidate must be initialized only after this plan's source/audit gates are current and must receive new lineage, finding IDs, plan digest, target pre-hashes, and approval binding.

## Ordered Repair Domains

### 1. Evidence Integrity — 21 Findings

**Current A1 status:** classification and current hashes are frozen in the
companion report; no evidence or invalidation record is modified now.

**Future A1 target set:**

- `docs/memory/evidence/index.jsonl` pre-hash
  `4652319a77ad50c6b4c7f3aa528f9ed369909ad57a7e0e5023c86ebd07954783`.
- `docs/memory/invalidations.jsonl` pre-hash
  `d91fb8bdb59f5346b122cacd45e5457e7aaf688727db22a173695622ad00a716`.
- 9 current-linked records and 12 independent historical records, each with
  its source pre-hash in the report.

**Method and failure-stop:** read and classify each source separately; append a
new current evidence record or explicit supersession/invalidation only for that
one record. Do not rewrite historical rows, fabricate an old hash, or bulk
refresh 21 entries. The two `.ai_project.md` entries are target-linked but their
byte-level provenance is not attributed; if attribution changes scope, stop for
owner review. Any index pre-hash or source hash drift requires a successor plan.

### 2. Portable → Live Runtime Parity — Eight Exact File Pairs

**Authority:** the listed Portable files are the sole source. The Live side is
an A2 execution mirror, never a source to copy back.

**Future A2 target set:** the eight exact pair hashes in the report: five
`paishu-content-file-design` files, `role-host-style.md`, `routing-core.md`,
and `paishu-ceo-agent/AGENT_RUNTIME.md`.

**Method and failure-stop:** before a mirror, re-check both source and Live
pre-hashes. Copy only the listed Portable bytes to the matched Live target; no
directory-level blanket sync, deletion, or reverse copy. Any changed source or
Live target stops before apply and requires a successor plan.

**Protected exception:** preserve, do not touch,
`$HOME/.codex/agents/paishu-ceo-agent/task_queue.py` and
`test_queue_e2e.py`. They are the two accepted Live-only compatibility shims
under `00_RUNTIME_GOVERNANCE/state/runtime-preservation-contract.json`.

### 3. Restore Union — Skills, Memories, Agents

**Authority:** Portable is canonical, but memory reconciliation is union-first.

**Current blockers:** skills `0 target-only / 7 conflicts`; memories `7
target-only / 6 same-path conflicts`; agents `0 target-only / 1 conflict`.
Exact paths and side hashes are in the report.

**Method and failure-stop:**

- The seven skill and one Agent conflict may be considered only through the
  exact A2 mirror in Domain 2.
- The seven Live-only memory files are untrusted intake candidates, not
  Portable additions. Each requires privacy-safe classification and an exact
  reviewed decision.
- The six same-path memory conflicts require a reviewed Portable candidate and
  an exact, hash-bound union plan. No blind mirror, overwrite, deletion, or
  Live-to-Portable copy is allowed.
- Re-run `bash scripts/restore_on_new_mac.sh --dry-run`; any target-only or
  conflict result is a hard stop. There is no rollback action because no
  automatic memory overwrite is authorized.

### 4. Current Delivery Freshness

**Authority and order:** Current derives from frozen full source only after the
evidence A1 step, Portable→Live A2 parity, and memory union are complete and
their current hashes are re-frozen. The present six Current delivery artifacts
are pre-hashed in the report; `.DS_Store` is ignored and is not a target.

**Future A2 action:** run the catalog-approved `python3 -B
scripts/build_current_package.py` only after exact binding and platform
permission. Its known bounded effect is replacement of the six expected Current
delivery files; it is not a Cleaner authorization. If source/freshness
preflight fails, retain the existing Current package and stop before
replacement.

The pre-existing Current ZIP is stale in four Portable payload paths and nine
full-source paths, and lacks five prior Project Control records. This plan and
its companion report also become source-contract inputs; their post-write hashes
must be included in the later Current source freeze.

### 5. Release Residue Boundary

No residue target is authorized or inferred here. If a later release check
reports a candidate, CEO may hand off evidence only to a fresh bounded
`paishu-cleaner-agent` SCAN. Cleaner must create its own exact plan, A2
authorization, and platform permission. Neither this plan nor the release
script grants deletion, move, quarantine, or cleanup authority.

## A1 / A2 Separation

| Class | Future action | Scope boundary |
|---|---|---|
| A1 | Per-record evidence append/supersession, after fresh source and index pre-hashes. | The two evidence JSONL files and exactly classified record IDs only. |
| A1 | New Queue candidate/plan metadata, if required by the Queue contract. | No claim, task progress, or runtime apply. |
| A2 | Eight exact Portable→Live file mirrors. | Only the listed eight Live targets; protected shims excluded. |
| A2 | Reviewed exact memory-union operations. | Only a later allowlist of the 7/6 candidates; no blanket memory tree sync. |
| A2 | Current package rebuild/replacement. | The six named delivery artifacts after a fresh full-source hash freeze. |
| Separate A2 | Any Cleaner action. | Outside this plan and never bundled with runtime release work. |

The user's goal to continue toward release green is not an A2 approval. A
single later plan-bound A2 approval may cover the three enumerated runtime
scopes only if the 7/6 memory candidates have become an exact allowlist and all
pre-hashes still match. It cannot cover Cleaner work, unknown files, source
changes, provider actions, or permission changes.

## Recommended Future A2 Approval Card — Not Issued

```text
Title: Global release-green A2 apply after fresh binding
Authority: not granted by this document
Required preconditions:
  - successor Queue/plan is valid, current, and hash-bound;
  - evidence A1 records are individually superseded/appended and pass audit;
  - eight Portable and Live pair pre-hashes match;
  - each 7/6 memory candidate has a reviewed exact allowlist decision;
  - all source inputs, including this plan/report, are re-frozen;
  - platform filesystem permission is separately granted.
Exact A2 actions:
  1. Copy the eight Portable runtime files to their paired Live targets only.
  2. Execute only reviewed, listed memory-union operations.
  3. Build/replace only the six Current delivery artifacts using the approved
     package builder.
Known effects: local Live and Current filesystem changes only; no provider,
remote, account, permission, or Cleaner/deletion authority.
Stop conditions: any pre-hash, validation, freshness, restore, or approval
binding mismatch; do not partially broaden or retry by replacing sources.
```

## Required Validation Order

The following order is frozen; entries marked *planned* have not been rerun as
part of this plan.

1. **Source/AUDIT (actual above; rerun planned before apply):** runtime-version,
   skill-tier, routing-controls, Portable audit, project-memory evidence,
   asset freshness, restore dry-run, then source-only release gate.
2. **A1 evidence only (planned):** exact record classification, append/supersede
   operations, and `audit_project_memory_evidence.py`; stop if any unrelated
   historical entry is swept into scope.
3. **Approved A2 runtime apply (planned):** exact eight-file parity, then
   `audit_portable_runtime.py` and relevant custom-Agent/skill validators.
4. **Fresh discovery and settlement (planned):** valid Queue tasks
   `VERIFY-REGISTRY-DISCOVERY` and
   `VERIFY-POST-FRESH-MEMORY-SETTLEMENT`; do not substitute a stale session or
   claim them before the Queue is valid.
5. **Current (planned):** current-source pre-hash recheck → approved builder →
   Current parity → restore dry-run/full restore validation →
   `audit_asset_pack_freshness.py` → checksum →
   `bash scripts/final_release_check.sh --package PAISHU-Codex-Current`.
6. **Closeout (planned):** independent review and final acceptance only after
   all required checks are current and pass.

## No-Action Confirmation

This plan does not apply any remediation. It records A1 planning only; no
Portable/Live/Current/evidence-index/Queue/provider/permission/Cleaner mutation
occurred during its preparation.

<!-- PAISHU_META updated_at=2026-08-11T23:59:00+08:00 last_verified_at=2026-08-11T23:59:00+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

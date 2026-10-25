# Global Release Green Successor Remediation Frozen Plan - 2026-08-13

Read When: Before executing any remaining global-release-green remediation after the 2026-08-13 STATUS/AUDIT receipt.
Owner: PAISHU CEO control plane + Host fallback orchestration.
Update Trigger: Any blocker set, exact target, pre-hash, plan digest, platform permission, or validation command changes.
Validation: The paired current hash report must bind this file hash; independent plan review must pass before any A2 action.

## Plan status

This is an A1 frozen remediation plan. It is not release execution.

- Source STATUS/AUDIT receipt: `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/STATUS-AUDIT-RECEIPT.md`
- Bound receipt SHA-256: `5ef5e971cf8bd7290fcd3dd2fe6fcafd060b98c9d78c83aaf0905d5a3b3de7b6`
- User goal authorization: the user authorized continuing to final closure.
- Interpretation: the authorization sets the closure goal, but it does not bypass exact target binding, pre-hash checks, independent review, A2 boundaries, platform approval, or fail-closed gates.
- Current mutation authority in this step: false except creation of this A1 remediation plan and its paired hash report.
- Direct dispatch authority: false.
- Release status after this file: not green.

## Control-plane note

`CEO_SCOPE_V1` matched `GLOBAL_CONTROL_PLANE` / `REMEDIATE`. The existing CEO task was reused, but its planning turns produced no successor plan artifact after repeated waits and were interrupted by Host. This plan is therefore a Host fallback A1 artifact, not a CEO-authored implementation result and not an independent review.

Future execution should return to the CEO control-plane path when the plan is reviewed and executable. If the CEO task remains unavailable, the Host must report `manual_check` and continue only with the narrowest safe local step.

## Continuous-execution boundary

After independent review passes, planned substeps may continue under the user's current authorization only while all of the following remain true:

1. This plan digest and the paired hash report remain current.
2. Exact targets and pre-hashes match.
3. The action class for a lane does not expand.
4. Required platform permission succeeds.
5. No provider/network/account action is newly required.
6. No unplanned deletion, overwrite, data movement, Live sync, Current rebuild, or Queue mutation is introduced.

Any drift, missing precondition, new target, changed permission boundary, failed validation, or ambiguous owner decision fails closed and requires a successor plan or renewed explicit authorization.

## Lane 0 - preflight and review gate

- Class: A1.
- Purpose: verify this plan and paired report before execution.
- Exact targets:
  - `SUCCESSOR-REMEDIATION-FROZEN-PLAN.md`
  - `SUCCESSOR-REMEDIATION-CURRENT-HASH-REPORT.md`
  - bound STATUS/AUDIT receipt.
- Required checks:
  - SHA-256 of plan, report, and receipt.
  - independent read-only plan review.
  - no unplanned files in `00_RUNTIME_GOVERNANCE/remediation/global-release-green-20260813/` except the receipt, plan, report, later lane receipts, and closeout proposals.
- Fail-closed rule: no remediation action starts if independent review is missing or fails.

## Lane 1 - Portable/Live user-skill drift

- Class: A2 because it writes the Live runtime mirror under `$HOME/.codex`.
- Exact targets:
  - Portable authority:
    - `portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-host-style.md`
    - `portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md`
  - Live mirror:
    - `$HOME/.codex/skills/yonghu-preferences/user-skills/role-host-style.md`
    - `$HOME/.codex/skills/yonghu-preferences/user-skills/routing-core.md`
- Direction: Portable to Live only. Live must not overwrite Portable.
- Pre-hash strategy: bind Portable and Live SHA-256 for both files immediately before apply.
- Platform permission: required for writing `$HOME/.codex`.
- Apply strategy: exact two-file mirror only after pre-hashes match the paired report or a refreshed lane report.
- Validation:
  - direct `shasum -a 256` parity for the two target pairs.
  - `python3 -B scripts/audit_portable_runtime.py` after downstream memory lanes are also settled.
- Fail-closed rule: if either Live file changed since the bound pre-hash, stop and produce a successor lane report.

## Lane 2 - durable memory drift

- Class: mixed A1/A2.
  - A1 for metadata-only inventory, successor planning, owner decision records, and review.
  - A2 for any Live mirror, Portable promotion, overwrite, or memory-settlement apply.
- Current blocker set: 49 memory differences from the STATUS/AUDIT receipt.
  - Same-path differences: 8.
  - Live-only files: 14.
  - Portable-only files: 27.
- Exact target discovery method:
  - `python3 -B scripts/audit_portable_runtime.py` for current diff inventory.
  - `python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_successor_plan.py scan ...` for metadata-only hashes when used.
- Required policy:
  - union-first reconciliation.
  - Live-only bytes are intake candidates until reviewed and promoted through Portable.
  - Portable-only files may mirror to Live only after exact target binding.
  - same-path conflicts require reviewed successor candidates; no blind overwrite.
  - aggregate memory files such as `MEMORY.md`, `memory_summary.md`, and `raw_memories.md` require special review and must not be copied wholesale without an accepted merge plan.
- Platform permission: required for writes outside the workspace and for Live memory mirror.
- Validation:
  - memory successor plan validation.
  - `python3 -B scripts/audit_portable_runtime.py` must report memory diff closure before release.
- Fail-closed rule: any protected, sensitive, conflicting, unreadable, or unclassified memory remains `needs_owner_review` and blocks release rather than being overwritten.

## Lane 3 - project evidence source-hash mismatches

- Class: A1 for project-local evidence refresh/invalidation records; A2 only if it attempts deletion, external write, or non-project mutation.
- Current blocker set: 25 source-hash mismatch errors from `scripts/audit_project_memory_evidence.py`.
- Exact target discovery method:
  - rerun `python3 -B scripts/audit_project_memory_evidence.py`.
  - bind each failing evidence ID, source path, current source hash, and intended disposition.
- Required policy:
  - do not rewrite history silently.
  - use supersession or invalidation records when old evidence no longer matches current source.
  - preserve evidence that is still historically useful but no longer current.
- Validation:
  - `python3 -B scripts/audit_project_memory_evidence.py` must pass before release.
- Fail-closed rule: any evidence record without a current source, replacement, or invalidation remains a blocker.

## Lane 4 - knowledge governance vector evidence

- Class: A1 for local read-only diagnosis and project evidence repair; A2 for provider calls, external embedding, service state mutation, database migration, or reindex.
- Current blocker:
  - `scripts/audit_knowledge_governance.py`: FAIL.
  - Finding: `KG-VECTOR-EVIDENCE-UNAVAILABLE`.
  - Root: `paishu-project-knowledge`.
  - Projection: `paishu-global-v4-siliconflow-qwen3-text06b`.
- Exact target discovery method:
  - rerun `python3 -B scripts/audit_knowledge_governance.py`.
  - inspect only metadata/evidence locations required to explain the unavailable vector evidence.
- Required policy:
  - do not call SiliconFlow or any provider without an explicit provider lane.
  - do not rebuild vectors unless provider/data-transfer requirements are separately satisfied.
  - if local evidence is stale but service data is already present, repair only the evidence record under a reviewed local plan.
- Validation:
  - `python3 -B scripts/audit_knowledge_governance.py` must pass.
  - Knowledge OS validators must remain green.
- Fail-closed rule: if provider action or external data transfer is needed, stop and request a provider-specific A2 lane with exact payload boundary.

## Lane 5 - residue/cache cleanup

- Class: A2 because it deletes files.
- Exact target discovery method:
  - use Cleaner `SCAN` or `python3 -B portable-runtime/.codex/agents/paishu-ceo-agent/scripts/exact_residue_delete.py plan ...` only with exact target roots and fingerprints.
  - closeout residue reports are advisory evidence only and do not authorize deletion.
- Candidate classes:
  - `.pyc`
  - `.pyo`
  - `__pycache__/`
  - `.pytest_cache/`
  - `.DS_Store`
- Required policy:
  - exact path and fingerprint per target.
  - protected runtime and governance directories require explicit inclusion.
  - no broad `rm -rf`, glob-driven deletion, quarantine, backup, or archive fallback.
- Platform permission: required for deletion.
- Validation:
  - exact delete preview before apply.
  - post-delete exact absence check.
  - `python3 -B scripts/audit_portable_runtime.py` sensitive/cache scan must clear or reduce to a documented non-blocking exception.
- Fail-closed rule: any missing, changed, symlinked, broad, or unowned path is excluded and blocks automatic cleanup.

## Lane 6 - Current/package rebuild

- Class: A2 because it replaces delivery derivative packages and may remove old package surface files under the current-only lifecycle rule.
- Precondition:
  - lanes 1 through 5 must either pass or have documented non-blocking exceptions accepted by review.
- Exact targets:
  - `输出/资产包工作区/Current/PAISHU-Codex-Current.zip`
  - matching Current sidecars in `输出/资产包工作区/Current/`
  - Mac/Win surfaces only if the selected builder profile includes them in the exact plan.
- Required policy:
  - Current is a derivative, not source authority.
  - do not preserve old Current packages as archives.
  - white-label token and delivery-surface retention rules remain active.
- Platform permission: required if build replaces package files or deletes old surface files.
- Validation:
  - `python3 -B scripts/audit_asset_pack_freshness.py --package '输出/资产包工作区/Current'`
  - `python3 -B scripts/validate_asset_package_delivery_surfaces.py`
  - checksum sidecar verification.
- Fail-closed rule: if source authority is not green, do not publish a rebuilt Current as release-ready.

## Lane 7 - restore readiness

- Class: A1 for dry-run verification; A2 for any apply/restore to a real runtime.
- Precondition:
  - Live mirror and Current/package state are current.
- Required policy:
  - dry-run does not prove apply permission.
  - `restore_dry_run_ready=1` must be present and `restore_dry_run_ready=0` absent.
  - governed runtime hashes must remain stable during dry-run.
- Validation:
  - `PYTHONDONTWRITEBYTECODE=1 bash scripts/verify_restored_runtime.sh`
  - targeted restore guard if needed as a precheck only.
- Fail-closed rule: any target-only, conflicting, stale-binding, timeout, or mutation evidence blocks release.

## Lane 8 - final release gate

- Class: A1 validation.
- Precondition:
  - all previous lanes pass.
- Required commands:
  - `python3 -B scripts/audit_portable_runtime.py`
  - `python3 -B scripts/audit_knowledge_governance.py`
  - `python3 -B scripts/audit_project_memory_evidence.py`
  - `python3 -B scripts/audit_asset_pack_freshness.py --package '输出/资产包工作区/Current'`
  - `PYTHONDONTWRITEBYTECODE=1 bash scripts/verify_restored_runtime.sh`
  - `PYTHONDONTWRITEBYTECODE=1 bash scripts/final_release_check.sh --package PAISHU-Codex-Current`
- Acceptance:
  - all commands pass.
  - independent final review confirms no release blockers remain.
  - final response may then state release green and closed.
- Fail-closed rule: any nonzero command, stale package, drift, unresolved high finding, or review failure keeps the release open.

## Explicit exclusions

This plan does not authorize:

- provider/network calls;
- external embedding or vector rebuild;
- production deployment or upload;
- account login or permission changes;
- unbounded home-directory scan;
- destructive commands outside exact planned targets;
- Queue resurrection or mutation outside a separate exact Queue plan;
- declaring release green before Lane 8 passes.

<!-- PAISHU_META updated_at=2026-08-13T03:59+08:00 last_verified_at=2026-08-13T03:59+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

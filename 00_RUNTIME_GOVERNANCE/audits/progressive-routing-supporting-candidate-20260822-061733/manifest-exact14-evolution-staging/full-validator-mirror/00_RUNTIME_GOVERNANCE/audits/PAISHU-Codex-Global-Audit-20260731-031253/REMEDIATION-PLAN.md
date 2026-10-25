# Remediation Plan
phase: EVIDENCE_ONLY
execution_status: not_executed_read_only_audit
audited_assets_modified: false

All actions below require separate exact-target planning and authorization.

## G08-DURABLE-MEMORY-DRIFT-20260731
- Domain: G08
- Action: approval_required
- Recommended fix: Prepare a freshness/supersession reviewed memory union plan with exact targets and pre-hashes.
- Verification: A fresh runtime parity audit reports codex_memories drift count zero.

## G15-CURRENT-PACKAGE-STALE-20260731
- Domain: G15
- Action: approval_required
- Recommended fix: After upstream memory and evidence decisions, run an exact-target Current rebuild under separate A2 authorization.
- Verification: Package freshness, checksum, restore, and final release gates pass.

## G14-RESTORE-NOT-READY-20260731
- Domain: G14
- Action: approval_required
- Recommended fix: Resolve memory/package blockers first, then rerun restore readiness in the same governed flow.
- Verification: Canonical restore dry-run reports ready without governed-runtime hash mutation.

## G09-PROJECT-MEMORY-EVIDENCE-20260731
- Domain: G09
- Action: approval_required
- Recommended fix: Produce an exact evidence-refresh plan for affected project memory records only.
- Verification: Project memory audit reports no integrity or freshness findings.

## G10-KNOWLEDGE-EVIDENCE-FRESHNESS-20260731
- Domain: G10
- Action: approval_required
- Recommended fix: Review affected knowledge evidence and vector-publish records before any Current rebuild.
- Verification: Knowledge governance audit and source freshness checks pass.

## G11-PROVIDER-SMOKE-MANUAL-20260731
- Domain: G11
- Action: manual_only
- Recommended fix: Run a separate redacted smoke test only if a provider action is needed.
- Verification: A redacted provider result or unavailable reason is recorded.

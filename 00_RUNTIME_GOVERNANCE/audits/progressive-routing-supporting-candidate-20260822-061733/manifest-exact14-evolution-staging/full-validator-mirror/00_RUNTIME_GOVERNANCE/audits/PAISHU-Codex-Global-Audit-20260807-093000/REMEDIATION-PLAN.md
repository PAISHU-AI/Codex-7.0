# Remediation Plan
phase: EVIDENCE_ONLY
execution_status: not_executed_read_only_audit
audited_assets_modified: false

All actions below require exact current bindings. Only G06 is a mutable candidate in this FDE-only transaction.

## G06-FDE-LIVE-MIRROR-MISSING-20260807
- Domain: G06
- Action: approval_required
- Recommended fix: Mirror only the 12 exact FDE files from Canonical Portable to the matching Live Custom-Agent paths after pre-hash validation, A2 binding, and host permission.
- Verification: Strict FDE validator passes Portable and Live parity, then fresh-session discovery confirms paishu-fde-agent.

## G08-DURABLE-MEMORY-LIVE-ONLY-20260807
- Domain: G08
- Action: manual_only
- Recommended fix: Keep memory unchanged here; open a separate freshness-reviewed transaction if union or disposition is desired.
- Verification: A future direct-root v2 settlement proves zero differences.

## G14-RESTORE-NOT-READY-20260807
- Domain: G14
- Action: manual_only
- Recommended fix: Resolve memory disposition separately, then rerun the canonical restore preflight.
- Verification: restore_dry_run_ready=1 with governed-runtime hashes unchanged.

## G15-CURRENT-PACKAGE-AND-TARGET-CONTRACT-STALE-20260807
- Domain: G15
- Action: manual_only
- Recommended fix: Correct and independently validate the Current exact-target contract before any Current claim.
- Verification: The Queue target set equals the builder write set, followed by parity, restore, freshness, checksum, and full release success.

## G03-PROJECT-EVIDENCE-FRESHNESS-20260807
- Domain: G03
- Action: manual_only
- Recommended fix: Handle only the identified project evidence records in a separate project-maintenance transaction.
- Verification: Project memory audit is clean.

## G07-PREFERENCE-LIFECYCLE-DRIFT-20260807
- Domain: G07
- Action: manual_only
- Recommended fix: Review lifecycle findings separately without changing FDE or memory in this transaction.
- Verification: Preference lifecycle audit passes.

## G11-PROVIDER-AND-FRESH-DISCOVERY-MANUAL-20260807
- Domain: G11
- Action: manual_only
- Recommended fix: After exact Live parity, run only a fresh-session FDE discovery check; providers remain excluded unless separately requested.
- Verification: Fresh-session discovery records FDE availability without provider mutation.

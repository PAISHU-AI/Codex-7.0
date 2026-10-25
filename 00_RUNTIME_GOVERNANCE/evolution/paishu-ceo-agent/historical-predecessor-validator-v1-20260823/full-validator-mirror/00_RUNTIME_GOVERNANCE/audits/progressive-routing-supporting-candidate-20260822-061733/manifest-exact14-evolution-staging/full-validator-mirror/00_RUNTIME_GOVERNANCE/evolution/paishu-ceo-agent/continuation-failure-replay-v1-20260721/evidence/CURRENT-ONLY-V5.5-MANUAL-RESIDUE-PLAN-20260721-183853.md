# Current-Only V5.5 Manual Residue Plan — 2026-07-21

Scope: one obsolete active manual and its two active source indexes only.

Authorization basis: the user explicitly authorized complete repair without
per-step authorization in the active foreground remediation conversation.

## Frozen Target

- Target: `docs/V5.5_BILINGUAL_USER_MANUAL.md`
- Pre-delete SHA-256: `c4ae0d32b38768c26d69a2e32e609e93005087fe4f736968972cba726ab355cd`
- Reason: runtime version is V6.0; `tests/test_current_only_asset_policy.py`
  requires V6.0 to be the sole retained bilingual manual.

## Reference Check

No active entrypoint references the target. `START_HERE.md`, `README.md`, and
both docs indexes reference `docs/V6.0_BILINGUAL_USER_MANUAL.md`. The two live
stale source-index entries to remove are:

1. `docs/memory/retrieval-index.json` active V5.5 record.
2. `00_RUNTIME_GOVERNANCE/state/daily-asset-pack-state.json` V5.5 asset state.

Historical audits, prior output packages, and immutable remediation evidence may
retain historical strings but are not live source consumers and are not mutated.

## Exact Mutation And Verification

1. Delete only the frozen Markdown target.
2. Remove only its two active index entries.
3. Run the Current-only lifecycle regression and project-memory evidence audit.
4. Rebuild the final Current package only later through the ordered
   `VERIFY-BUILD-CURRENT-PACKAGE` queue gate.

No Portable, Live, Agent configuration, memory, queue binding, package target,
or external service is modified by this cleanup.

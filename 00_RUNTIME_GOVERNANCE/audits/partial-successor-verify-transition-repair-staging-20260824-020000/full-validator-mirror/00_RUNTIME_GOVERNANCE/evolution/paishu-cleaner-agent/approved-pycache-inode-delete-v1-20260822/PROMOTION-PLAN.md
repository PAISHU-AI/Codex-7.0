# Frozen promotion plan

This is a plan only. It grants no mutation authority or platform permission.

1. Independently review exactly the three staged candidate files and bind their candidate SHA-256 values from `WAITING-APPROVAL.json`.
2. Recheck the three Canonical Portable prehashes. Any drift cancels the plan.
3. Obtain a separate exact user-facing A1 Portable-first promotion approval plus host/platform permission for those three Portable paths only.
4. Apply only the three reviewed candidate bytes to Canonical Portable with same-directory atomic file replacement and exact pre/post hashes. Do not touch Live, Current, Queue, Memory, the eight old cleanup targets, or the excluded candidate residue.
5. Run the Portable Cleaner full suite, focused held-out suite, routing regressions, `scripts/validate_paishu_cleaner_agent.py --portable-only`, runtime-version audit, and independent static shadow. Any failure stops before Live.
6. Stop at `PORTABLE_VERIFIED_AWAITING_A2`. Live mirror, fresh-session discovery, Current rebuild, release, and cleanup execution each remain separate later gates.
7. Before any real cleanup, run a fresh bounded Cleaner `scan-report-v2`. Re-sample all intended targets and separately surface the candidate-created `.pyc` residue if it still exists. The prior eight-target authorization is non-transitive and cannot cover that new residue.

Rollback before apply is candidate discard only. If a three-file Portable apply partially fails, restore only from exact pre-apply bytes captured inside that separately authorized transaction, verify all three prehashes, and stop. No rollback or compensation action is authorized by this plan itself.

<!-- PAISHU_META updated_at=2026-08-22T00:00+08:00 last_verified_at=2026-08-22T00:00+08:00 authority_scope=project source_hash=unknown freshness_status=intake-candidate supersedes=none -->

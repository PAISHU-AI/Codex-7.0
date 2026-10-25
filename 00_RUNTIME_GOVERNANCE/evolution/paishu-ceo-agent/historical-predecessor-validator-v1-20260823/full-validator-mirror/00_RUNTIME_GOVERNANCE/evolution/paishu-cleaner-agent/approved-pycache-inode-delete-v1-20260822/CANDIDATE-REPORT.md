# Approved pycache inode delete v1 candidate

Status: `WAITING_APPROVAL`.

The frozen candidate adds one narrow `apply-approved-pycache-v1` path to the Cleaner integration staging tree. It requires a current complete `scan-report-v2`, exact Run/Batch/source-plan binding, a frozen false-authority plan, exact user approval, and separate exact platform permission. It supports only single-link regular `.pyc` files directly inside exact approved `__pycache__` directories; files are verified by device/inode/mode/size/content SHA and removed first, then only revalidated empty directories are removed.

No general P1/P3 apply path was added. The new public path contains no rename, quarantine, recursive delete, glob, environment expansion, arbitrary subprocess, or arbitrary argv surface. Partial failure stops at the exact completed prefix and can resume only with the same prior receipt.

Validation: 109/109 Cleaner tests passed with 2 existing skips; focused pycache cases 11/11, routing 11/11, Agent definition/static boundary 6/6. Static shadow passed. All mutation tests used temporary fixture roots. Portable prehashes remain unchanged and all eight real cleanup targets remain present.

This candidate is not promoted, installed, mirrored, packaged, or authorized for cleanup. Next action is independent review of the three candidate files and the frozen waiting-approval packet.

Excluded candidate residue: one test-created `integration-staging/paishu-cleaner-agent/scripts/__pycache__/cleanup_engine.cpython-314.pyc` remains present because the active authorization does not permit deleting it. It is excluded from normalized candidate tree hashes and is not one of the eight old cleanup targets. If promotion is later approved, a fresh Cleaner SCAN must resample and separately present this exact residue; no old authorization may be reused for it.

<!-- PAISHU_META updated_at=2026-08-22T00:00+08:00 last_verified_at=2026-08-22T00:00+08:00 authority_scope=project source_hash=unknown freshness_status=intake-candidate supersedes=none -->

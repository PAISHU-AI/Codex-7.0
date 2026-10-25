# Rollback and compensation boundary

- Candidate rollback before promotion: discard only this candidate root. Canonical Portable, Live, Current, Queue, Memory, and the eight approved cleanup targets are unchanged.
- Apply-time rollback: direct deletion of an exact inode is intentionally irreversible; the engine never claims byte rollback, never creates a backup, rename, quarantine, or repository-local recovery copy.
- Apply-time compensation: on the first failure, stop immediately and emit an exact receipt containing the completed target prefix, deleted device/inode identities, remaining suffix, and `compensation_state=irreversible_exact_deletions_recorded_resume_requires_this_receipt`.
- Recovery: only the same unchanged report, plan SHA, approval, platform permission, exact target order, and prior receipt may resume. A missing path without that receipt is drift, not inferred success. A recreated prior target, extra directory entry, new protection marker, open handle, or fingerprint change blocks.
- Directory rule: no approved directory is removed until every approved `.pyc` in the whole plan has succeeded. Each directory is revalidated by dirfd, device/inode/mode, and empty-state immediately before exact-name `rmdir`.
- This document is candidate evidence only. It grants no approval, mutation authority, platform permission, promotion, synchronization, package rebuild, or cleanup execution.

<!-- PAISHU_META updated_at=2026-08-22T00:00+08:00 last_verified_at=2026-08-22T00:00+08:00 authority_scope=project source_hash=unknown freshness_status=intake-candidate supersedes=none -->

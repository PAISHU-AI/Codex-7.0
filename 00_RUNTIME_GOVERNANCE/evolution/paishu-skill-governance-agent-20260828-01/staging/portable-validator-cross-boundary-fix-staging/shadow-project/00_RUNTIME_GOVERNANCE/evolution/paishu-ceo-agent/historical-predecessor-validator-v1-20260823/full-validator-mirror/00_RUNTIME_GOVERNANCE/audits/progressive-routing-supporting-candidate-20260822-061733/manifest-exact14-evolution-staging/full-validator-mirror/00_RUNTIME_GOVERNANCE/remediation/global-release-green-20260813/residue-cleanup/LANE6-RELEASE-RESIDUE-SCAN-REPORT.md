# LANE6 Release Residue Cleaner Scan

- schema: `paishu-cleaner/scan-report-v2`
- run_id: `release-residue-scan-20260813`
- scan_tier: `S1_FAST`
- mutation_authority: `False`
- scan_ok: `True`
- delete_plan_ready: `True` (upper-owner exact-delete A2, not Cleaner P0 mutation)
- target_count: `194`
- highest_risk: `P3`
- P0 Cleaner count: `21`
- all_cleaner_p0: `False`
- release_exact_delete_plan_sha256: `b585d9dda60b7194d119aabd48a13afded7268b7fc98d1eeb491d47ed6199bfc`

P0-P4 are cleanup priorities only, never approval, platform permission, or mutation authority.

## Category Counts

- `fixed_os_metadata`: 21
- `pytest_cache_directory`: 1
- `python_bytecode_cache_directory`: 18
- `python_bytecode_cache_file`: 154

## Priority Counts

- `P0`: 21
- `P1`: 0
- `P2`: 0
- `P3`: 173
- `P4`: 0

## Findings

- `P0_P4_NOT_AUTHORITY`: P0-P4 are cleanup priorities only and do not grant approval or platform permission.
- `CACHE_RESIDUE_NOT_CLEANER_P0`: Python/test cache residue is low-risk release residue but remains outside Cleaner P0 under the current contract.
- `EXACT_DELETE_A2_READY`: The current release-script target set is metadata-bound and can be sent to independent review for exact-delete A2.

## Recommended Next Action

Send this scan report to independent review, then let the host/CEO execute a plan-bound exact-delete A2 for the 194 release candidates; do not use Cleaner APPLY_P0 for cache residue.

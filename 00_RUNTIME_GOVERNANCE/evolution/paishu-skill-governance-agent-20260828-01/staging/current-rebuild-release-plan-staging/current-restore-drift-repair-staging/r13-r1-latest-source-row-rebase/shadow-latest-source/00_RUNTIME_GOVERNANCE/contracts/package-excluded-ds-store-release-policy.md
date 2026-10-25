# Package-excluded `.DS_Store` release policy

Read When: Evaluating release residue on a Finder-active macOS workspace.
Owner: Project release governance; Cleaner retains cleanup ownership.
Update Trigger: Current package exclusions, ZIP hygiene, or residue classification changes.
Validation: Run `tests/test_package_excluded_ds_store_gate.py`, the release-boundary regressions, and a bound read-only actual evaluation.

## Narrow allowance

The release gate may emit `PACKAGE_EXCLUDED_DS_STORE_TOLERATED` only when every
remaining residue path is an existing regular, non-symlink file named exactly
`.DS_Store`; the bound `current_package_contract.py` hash still matches; both
`EXCLUDED_NAMES` and `IGNORED_DELIVERY_SURFACE_FILES` explicitly include
`.DS_Store`; and the exact Current ZIP contains no member whose path has a
`.DS_Store` component.

Zero residue remains a normal pass. Any `.pyc`, `.pyo`, `__pycache__`, unknown
file, directory, symlink, missing path, contract drift, missing exclusion,
invalid ZIP, or `.DS_Store` ZIP member fails closed.

## Authority boundary

This policy changes release classification only. It adds no cleanup command,
unlink, rename, quarantine, recursive deletion, Cleaner mutation authority,
Portable/Live synchronization, or Current build authority. Existing signed
Cleaner report and P0 receipt validation remains unchanged and authoritative.
When a Cleaner report is supplied, the release gate validates that evidence
first and then independently classifies the current residue snapshot.

<!-- PAISHU_META updated_at=2026-08-21T00:00+08:00 last_verified_at=2026-08-21T00:00+08:00 authority_scope=project source_hash=sha256:5201cb656fa04afe9d8689101fe096f92d004d70c7eb26e766310d0316347bf6 freshness_status=current supersedes=none -->

# Package-excluded `.DS_Store` release policy candidate

Read When: Evaluating release residue on a Finder-active macOS workspace.
Owner: Project release governance; Cleaner retains cleanup ownership.
Update Trigger: Current package exclusions, ZIP hygiene, or residue classification changes.
Validation: Run the candidate fixture suite and the bound read-only actual evaluation.

## Narrow allowance

The release gate may emit `PACKAGE_EXCLUDED_DS_STORE_TOLERATED` only when every
remaining residue path is an existing regular, non-symlink file named exactly
`.DS_Store`; the frozen `current_package_contract.py` hash still matches; both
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

## Proposed integration

The future reviewed promotion may expose the pure evaluator through
`clean_after_delivery.py` and let `final_release_check.sh` accept only its
structured `tolerated-warning` result. `current_package_contract.py` remains
the package-exclusion authority. Promotion must bind fresh pre-hashes and run
the actual release regressions; this staging candidate is not executable
promotion authority.


# Current Package Freshness Contract Repair — 2026-07-21

## Read When

A `PAISHU-Codex-Current` rebuild becomes stale while a governed queue is still progressing, or when changing its source profile.

## Owner

PAISHU runtime governance.

## Update Trigger

The Current package source list, audit/transaction evidence layout, or release verification order changes.

## Validation

Run `python3 -B tests/test_current_package_contract.py`, `python3 -B tests/test_audit_asset_pack_freshness.py`, then rebuild only through `VERIFY-BUILD-CURRENT-PACKAGE` and run the release gates.

## Symptom

The package freshness audit reported a newly rebuilt Current package as stale immediately after normal queue progress. Portable and Live inventories remained identical, so this was not a runtime mirror or platform-permission failure.

## Root Cause

The shared Current profile excluded only `00_RUNTIME_GOVERNANCE/queues`. Its source inventory still included the mutable `00_RUNTIME_GOVERNANCE/audits` and `00_RUNTIME_GOVERNANCE/evolution` trees. Every new audit artifact, transaction receipt, or helper update then changed the package source after construction.

## Repair

`scripts/current_package_contract.py` now excludes these exact mutable execution-record roots:

- `00_RUNTIME_GOVERNANCE/queues`
- `00_RUNTIME_GOVERNANCE/audits`
- `00_RUNTIME_GOVERNANCE/evolution`

Durable governance inputs remain included and freshness-controlled, specifically `00_RUNTIME_GOVERNANCE/state`, `00_RUNTIME_GOVERNANCE/manifests`, Portable Runtime, project documentation, and package scripts. Regression tests prove both the exclusions and the retained boundary.

## Release Boundary

An earlier Current reconstruction is intermediate evidence only. The release candidate must still be constructed through the ordered `VERIFY-BUILD-CURRENT-PACKAGE` gate after fresh-session discovery and the v2 post-fresh memory settlement. No queue progress after that gate should itself invalidate the package source profile.

## Prevention

Treat queue ledgers, audits, and evolution receipts as execution evidence rather than distributable Current source. If another mutable governance subtree is introduced, add an exact rooted exclusion with a regression test; do not broaden exclusions to durable state or manifests.

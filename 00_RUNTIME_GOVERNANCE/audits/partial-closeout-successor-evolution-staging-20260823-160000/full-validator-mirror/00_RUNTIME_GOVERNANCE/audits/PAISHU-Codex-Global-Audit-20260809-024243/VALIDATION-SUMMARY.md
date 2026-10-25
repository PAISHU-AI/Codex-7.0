# Validation Summary

overall_verdict: risky
g01_g15_coverage: 15/15
static_inventory_coverage: 100%
safe_runtime_total: 6
safe_runtime_tested: 4
safe_runtime_manual_check: 2
safe_runtime_unavailable: 0
json_jsonl_parse: pass
audited_assets_modified: false
state_sync_status: not_updated_read_only_audit

Validated locally:

- `test_task_queue.py`: 62 tests passed.
- `test_failure_governance.py`: 7 tests passed.
- Catalog validator: 104 tasks and 15 owner domains passed.
- Preserved Queue validator: both relative and absolute CLI paths correctly returned `QUEUE_COMMAND_NONZERO_PSEUDOSUCCESS` with exit `2`; this is an expected non-success result for retained legacy state.

Not validated or performed:

- Live parity, Current package, provider publication, restore, and full historical thread coverage.

<!-- PAISHU_META updated_at=2026-08-09T03:10:00+08:00 last_verified_at=2026-08-09T03:10:00+08:00 authority_scope=isolated-audit source_hash=redacted-receipts freshness_status=current supersedes=none -->

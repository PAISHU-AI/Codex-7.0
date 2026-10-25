#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


CASES_SHA256 = "2635ad34f099af7579be0f4658bd33334f532b67b9eea7f96d3d26f3ec3c1240"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if len(sys.argv) != 2:
        return 2
    root = Path(sys.argv[1]).resolve()
    cases = Path(__file__).with_name("FROZEN-CASES.json")
    if sha(cases) != CASES_SHA256:
        return 3
    queue = (root / "scripts/task_queue.py").read_text(encoding="utf-8")
    tests = (root / "tests/test_task_queue.py").read_text(encoding="utf-8") if (root / "tests/test_task_queue.py").is_file() else ""
    contract = (root / "contracts/status-audit-remediate-queue.md").read_text(encoding="utf-8")
    checks = {
        "pid-only-proof": "_launchd_pid_only_prehash_match" in queue,
        "bounded-pid-search": "LAUNCHD_PID_MAX" in queue and "range(LAUNCHD_PID_MAX + 1)" in queue,
        "postgres-exact": "binding[\"resource_type\"] != \"launchd_service\"" in queue,
        "stable-state-hashed": "candidate_state[\"pid\"] = candidate_pid" in queue,
        "positive-test": "test_typed_precondition_accepts_launchd_pid_only_drift" in tests,
        "negative-tests": "test_typed_precondition_rejects_launchd_stable_field_drift" in tests,
        "contract": "PID-only precondition drift" in contract,
        "fixed-exclusions": all(value in queue for value in (
            "cleanup", "current", "external_embedding",
            "legacy_auto_reclassification", "provider_reindex",
        )),
    }
    print(json.dumps({"passed": sum(checks.values()), "total": len(checks), "checks": checks}, sort_keys=True))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())

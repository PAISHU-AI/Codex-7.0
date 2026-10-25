#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


CASES_SHA256 = "094bec645b0828cc384149589081792bccc7566b4e1deee4166d0f0f55deefab"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if len(sys.argv) != 2:
        return 2
    root = Path(sys.argv[1]).resolve()
    cases = Path(__file__).with_name("FROZEN-CASES.json")
    if sha(cases) != CASES_SHA256:
        return 3
    queue_path = root / "scripts/task_queue.py"
    tests_path = root / "tests/test_task_queue.py"
    contract_path = root / "contracts/status-audit-remediate-queue.md"
    queue = queue_path.read_text(encoding="utf-8") if queue_path.is_file() else ""
    tests = tests_path.read_text(encoding="utf-8") if tests_path.is_file() else ""
    contract = contract_path.read_text(encoding="utf-8") if contract_path.is_file() else ""
    checks = {
        "pid-only-proof": "_launchd_pid_only_prehash_match" in queue,
        "bounded-pid-search": "LAUNCHD_PID_MAX" in queue and "range(LAUNCHD_PID_MAX + 1)" in queue,
        "recovery-schema": "PID_PREHASH_ENGINE_RECOVERY_SCHEMA" in queue,
        "recovery-command": "recover-pid-prehash-engine" in queue,
        "historical-engine-source-validation": "_approval_engine_sha256=old_engine" in queue,
        "second-transition-chain": "prior_transition_sha256" in queue and "PID_PREHASH_ENGINE_RECOVERY_EVENT" in queue,
        "exact-failed-task": "REMEDIATE-PREHASH-CHECK" in queue and "unique failed task" in queue,
        "gate-reauthorization": "REMEDIATE-APPROVAL-GATE" in queue and "WAITING_APPROVAL" in queue,
        "lineage-preservation": "preserved_prefix_sha256" in queue and "phase_slice_bindings_digest" in queue,
        "positive-tests": "test_pid_prehash_engine_recovery_positive" in tests,
        "negative-tests": "test_pid_prehash_engine_recovery_rejects" in tests,
        "shadow-test": "test_pid_prehash_engine_recovery_rev101_shadow" in tests,
        "contract": "PID-prehash engine recovery" in contract,
        "fixed-exclusions": all(value in queue for value in (
            "cleanup", "current", "external_embedding",
            "legacy_auto_reclassification", "provider_reindex",
        )),
        "no-shell-surface": "shell=True" not in queue and "os.system(" not in queue,
    }
    print(json.dumps({"passed": sum(checks.values()), "total": len(checks), "checks": checks}, sort_keys=True))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())

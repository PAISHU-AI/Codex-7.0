#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


CASES_SHA256 = "9659e926eb6caf7a79d49705ce5bd616488dff8cebb0c233bf22e9d201b855a1"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    if len(sys.argv) != 2:
        return 2
    root = Path(sys.argv[1]).resolve()
    cases = Path(__file__).resolve().with_name("FROZEN-CASES.json")
    if sha(cases) != CASES_SHA256:
        return 3
    queue = (root / "scripts/task_queue.py").read_text(encoding="utf-8")
    checks = {
        "typed-schema": "postgresql_schema" in queue and "launchd_service" in queue,
        "no-shell": "shell=True" not in queue,
        "redacted-receipt": "raw_output_included" in queue and "sensitive_data_included" in queue,
        "precondition": "sample_current=True" in queue,
        "postcondition": "003_knowledge_os_2.sql" in queue and "validate_resource_postconditions" in queue,
        "filesystem-compatible": "target_realpaths" in queue and "current_pre_hashes" in queue,
        "engine-lineage": "compatible_resume_engine" in queue and "plan_unchanged=true" in queue,
        "fixed-exclusions": all(x in queue for x in ["cleanup", "current", "external_embedding", "legacy_auto_reclassification", "provider_reindex"]),
    }
    print(json.dumps({"passed": sum(checks.values()), "total": len(checks), "checks": checks}, sort_keys=True))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())

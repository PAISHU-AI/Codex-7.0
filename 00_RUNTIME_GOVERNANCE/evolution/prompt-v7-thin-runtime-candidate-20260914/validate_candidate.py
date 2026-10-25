#!/usr/bin/env python3
"""Read-only validation for the isolated PAISHU V7 prompt candidate."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
STAGING = Path(__file__).resolve().parent


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    failures: list[str] = []
    baseline = json.loads((STAGING / "BASELINE-V6.0.4.json").read_text(encoding="utf-8"))
    manifest = json.loads(
        (STAGING / "candidate/runtime-manifest-v7.candidate.json").read_text(encoding="utf-8")
    )

    if baseline.get("mutation_authority") is not False:
        failures.append("baseline_mutation_authority")
    for row in baseline.get("files", []):
        path = ROOT / row["path"]
        if not path.is_file():
            failures.append(f"baseline_missing:{row['path']}")
        elif digest(path) != row["sha256"]:
            failures.append(f"baseline_hash_drift:{row['path']}")

    if manifest.get("schema_version") != "paishu-runtime-manifest/v7-candidate":
        failures.append("manifest_schema")
    if manifest.get("status") != "staged_not_active":
        failures.append("manifest_status")
    if manifest.get("mutation_authority") is not False:
        failures.append("manifest_mutation_authority")
    if manifest.get("direct_dispatch") is not False:
        failures.append("manifest_direct_dispatch")
    if manifest.get("active_route_required") != "PAISHU Source Route":
        failures.append("manifest_active_route")
    for locator in manifest.get("authority_contracts", []):
        if not (ROOT / locator).is_file():
            failures.append(f"authority_contract_missing:{locator}")
    for locator in manifest.get("required_validators", []):
        if not (ROOT / locator).is_file():
            failures.append(f"required_validator_missing:{locator}")
    expected_order = [
        "CEO_SCOPE_V1",
        "CLEANER_SCOPE_V1",
        "GOVERNANCE_MASTER_SCOPE_V1",
        "CONTENT_DESIGN_SCOPE_V1",
        "EXECUTIVE_OWNER_DISPATCH_V1",
    ]
    if manifest.get("routing_gate_order") != expected_order:
        failures.append("manifest_gate_order")

    prompt = STAGING / manifest.get("candidate_prompt", "")
    if not prompt.is_file():
        failures.append("candidate_prompt_missing")
    else:
        text = prompt.read_text(encoding="utf-8")
        for marker in (
            "Not Active",
            "Canonical Portable",
            "A1/A2",
            "CEO, Cleaner, Governance Master, Content Design, then Executive Owner",
            "Platform permission is a separate gate",
            "evidence awaiting acceptance",
        ):
            if marker not in text:
                failures.append(f"prompt_marker:{marker}")

    required = [
        "README.md",
        "QUEUE-DISCOVERY.md",
        "BASELINE-V6.0.4.json",
        "RULE-OWNERSHIP-MATRIX.md",
        "BEHAVIOR-ACCEPTANCE-MATRIX.md",
        "V7-CANDIDATE-ARCHITECTURE.md",
        "FROZEN-IMPLEMENTATION-PLAN.md",
    ]
    for name in required:
        if not (STAGING / name).is_file():
            failures.append(f"staging_file_missing:{name}")

    result = {
        "schema_version": "paishu-prompt-v7/staging-validation-v1",
        "ok": not failures,
        "mutation_authority": False,
        "active_runtime_modified": False,
        "failures": failures,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

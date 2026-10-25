#!/usr/bin/env python3
"""Read-only acceptance checks for the complete V7 payload-v2 tree."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[3]
STAGING = Path(__file__).resolve().parent
PAYLOAD = STAGING / "payload-v2"
MANIFEST = STAGING / "V7-ATOMIC-EXACT-PREPOST-MANIFEST-v2.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    failures = []
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    targets = data.get("targets", [])
    if len(targets) != 16 or len({row["target_realpath"] for row in targets}) != 16:
        failures.append("target_count_or_uniqueness")
    if {row.get("writer_finding_id") for row in targets} != {"G02-V7-ATOMIC-IMPLEMENTATION"}:
        failures.append("writer_not_atomic")
    for row in targets:
        payload = Path(row["payload_path"])
        if not payload.is_file() or payload.is_symlink() or sha256(payload) != row["candidate_post_sha256"]:
            failures.append("payload_hash:" + payload.name)
    behavior_lines = [line for line in (STAGING / "BEHAVIOR-ACCEPTANCE-MATRIX.md").read_text(encoding="utf-8").splitlines() if line.startswith("| B")]
    if len(behavior_lines) != 26:
        failures.append("behavior_case_count")
    validator = PAYLOAD / "scripts/validate_runtime_manifest.py"
    proc = subprocess.run([sys.executable, "-B", str(validator), "--root", str(PROJECT), "--candidate-root", str(PAYLOAD)], text=True, capture_output=True, check=False)
    if proc.returncode != 0:
        failures.append("runtime_manifest_validator")
        manifest_result = {"unavailable": True}
    else:
        manifest_result = json.loads(proc.stdout)
    routing = (PAYLOAD / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md").read_text(encoding="utf-8")
    for marker in ("CEO_SCOPE_V1", "CLEANER_SCOPE_V1", "GOVERNANCE_MASTER_SCOPE_V1", "CONTENT_DESIGN_SCOPE_V1", "EXECUTIVE_OWNER_DISPATCH_V1", "CEO -> Owner -> Skill"):
        if marker not in routing:
            failures.append("routing_marker:" + marker)
    result = {
        "schema_version": "paishu-prompt-v7/payload-validation-v2",
        "ok": not failures,
        "failures": failures,
        "payload_count": len(targets),
        "posthash_count": sum(bool(row.get("candidate_post_sha256")) for row in targets),
        "unique_target_count": len({row["target_realpath"] for row in targets}),
        "writer_count": len({row.get("writer_finding_id") for row in targets}),
        "cross_finding_overlap": data.get("cross_finding_target_overlap"),
        "behavior_case_count": len(behavior_lines),
        "runtime_manifest_validation": manifest_result,
        "mutation_authority": False,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())


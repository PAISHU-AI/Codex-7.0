#!/usr/bin/env python3
"""Read-only validation for the root-owned V7 payload-v3."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[3]
STAGING = Path(__file__).resolve().parent
PAYLOAD = STAGING / "payload-v3"
MANIFEST = STAGING / "V7-ATOMIC-EXACT-PREPOST-MANIFEST-v3.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(argv: list[str], *, env: dict[str, str] | None = None) -> tuple[int, str]:
    completed = subprocess.run(
        argv,
        cwd=PROJECT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    return completed.returncode, completed.stdout + completed.stderr


def main() -> int:
    failures: list[str] = []
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    targets = data.get("targets", [])
    if len(targets) != 16 or len({row["target_realpath"] for row in targets}) != 16:
        failures.append("target_count_or_uniqueness")
    if {row.get("writer_finding_id") for row in targets} != {"G02-V7-ATOMIC-IMPLEMENTATION-V3"}:
        failures.append("writer_not_atomic")
    if data.get("cross_finding_target_overlap") != 0:
        failures.append("cross_finding_overlap")

    for row in targets:
        payload = Path(row["payload_path"])
        target = Path(row["target_realpath"])
        if not payload.is_file() or payload.is_symlink():
            failures.append("payload_not_regular:" + payload.name)
        elif sha256(payload) != row["candidate_post_sha256"]:
            failures.append("payload_posthash:" + payload.name)
        expected = row["source_pre_sha256"]
        if expected == "missing":
            if target.exists() or target.is_symlink():
                failures.append("target_expected_missing:" + target.name)
        elif not target.is_file() or target.is_symlink() or sha256(target) != expected:
            failures.append("target_prehash:" + target.name)

    environment = dict(os.environ)
    environment["PAISHU_PROJECT_ROOT"] = str(PROJECT)
    manifest_validator = PAYLOAD / "scripts/validate_runtime_manifest.py"
    rc, manifest_output = run(
        [
            sys.executable,
            "-B",
            str(manifest_validator),
            "--root",
            str(PROJECT),
            "--candidate-root",
            str(PAYLOAD),
        ],
        env=environment,
    )
    if rc:
        failures.append("runtime_manifest_validator")
        manifest_result = {"output": manifest_output[-1000:]}
    else:
        manifest_result = json.loads(manifest_output)

    prompt_validator = PAYLOAD / "scripts/validate_prompt_slimming_contract.py"
    rc, prompt_output = run(
        [
            sys.executable,
            "-B",
            str(prompt_validator),
            "--root",
            str(PROJECT),
            "--candidate-root",
            str(PAYLOAD),
        ],
        env=environment,
    )
    if rc:
        failures.append("prompt_validator")

    test_outputs: list[str] = []
    for test in (
        PAYLOAD / "tests/test_validate_runtime_manifest.py",
        PAYLOAD / "tests/test_validate_prompt_slimming_contract.py",
    ):
        rc, output = run([sys.executable, "-B", str(test)], env=environment)
        test_outputs.append(output.strip())
        if rc:
            failures.append("candidate_test:" + test.name)

    rc, routing_output = run(
        [sys.executable, "-B", "scripts/validate_runtime_routing_controls.py", "--format", "json"]
    )
    if rc:
        failures.append("routing_golden")

    behavior_count = sum(
        line.startswith("| B")
        for line in (STAGING / "BEHAVIOR-ACCEPTANCE-MATRIX.md").read_text(encoding="utf-8").splitlines()
    )
    if behavior_count != 26:
        failures.append("behavior_case_account")

    role_mesh = (
        PAYLOAD
        / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md"
    ).read_text(encoding="utf-8")
    if "2026-07-20 | Promoted the active title and direct runtime dependency marker to V6.0" not in role_mesh:
        failures.append("v6_history_not_preserved")
    if "2026-09-14 | Added the V7 title/runtime dependency marker" not in role_mesh:
        failures.append("v7_history_not_appended")

    communication = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/communication-style.md"
    if any(row["target_realpath"] == str(communication) for row in targets):
        failures.append("communication_behavior_was_targeted")

    for relative in (
        "portable-runtime/.codex/skills/yonghu-preferences/user-skills/INDEX.md",
        "portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md",
        "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md",
        "portable-runtime/.codex/skills/yonghu-preferences/references/v6-bootstrap-history.md",
    ):
        text = (PAYLOAD / relative).read_text(encoding="utf-8")
        for marker in (
            "updated_at=", "last_verified_at=", "authority_scope=",
            "source_hash=sha256:", "freshness_status=candidate-v7", "supersedes=",
        ):
            if marker not in text:
                failures.append("freshness:" + Path(relative).name + ":" + marker)

    result = {
        "schema_version": "paishu-prompt-v7/payload-validation-v3",
        "ok": not failures,
        "failures": failures,
        "payload_count": len(targets),
        "unique_target_count": len({row["target_realpath"] for row in targets}),
        "writer_count": len({row.get("writer_finding_id") for row in targets}),
        "cross_finding_overlap": data.get("cross_finding_target_overlap"),
        "behavior_case_count": behavior_count,
        "communication_behavior_preserved": "communication_behavior_was_targeted" not in failures,
        "runtime_manifest_validation": manifest_result,
        "prompt_validation_output": prompt_output[-2000:],
        "candidate_test_outputs": test_outputs,
        "routing_output": routing_output[-2000:],
        "mutation_authority": False,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

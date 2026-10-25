#!/usr/bin/env python3
"""Freeze the exact73 Live authorization from approved immutable inputs."""

import hashlib
import json
import os
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/skill-runtime-health-workbench-20260827-01/s5-live-memory-mirror-plan/executor-staging")
BINDINGS = ROOT / "EXACT73-BINDINGS.json"
CONTRACT = ROOT / "apply-contract.json"
APPROVAL = ROOT / "CURRENT-APPROVAL-BYTES.txt"
OUTPUT = ROOT / "LIVE-EXACT73-AUTHORIZATION.json"
EXPECTED = {
    "bindings": "sha256:e1f88c2d23458a682e037308b06c63c7f32afeeb1afb0ac8a3c725ec2db4acad",
    "contract": "sha256:0b0c6a80d1a6007f7a51eef34c0ad309f11ba8f1e03a4b9a47e0546176084ce7",
    "approval": "sha256:95b8cf12b97c00403fd90087607f6866cda8d16674c795b186d702def9d381e7",
}


def sha(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if sha(BINDINGS) != EXPECTED["bindings"] or sha(CONTRACT) != EXPECTED["contract"] or sha(APPROVAL) != EXPECTED["approval"]:
        raise RuntimeError("authorization_input_drift")
    bindings = json.loads(BINDINGS.read_text(encoding="utf-8"))
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    authorization = {
        "schema_version": "paishu-skill-health/live-memory-exact73-authorization-v1",
        "approved": True,
        "platform_permission_verified": True,
        "approval_is_identity_authentication": False,
        "executor_sha256": contract["executor_sha256"],
        "apply_contract_sha256": EXPECTED["contract"],
        "apply_contract_digest": contract["contract_digest"],
        "bindings_sha256": EXPECTED["bindings"],
        "mirror_plan_file_sha256": bindings["mirror_plan_file_sha256"],
        "mirror_plan_sha256": bindings["mirror_plan_sha256"],
        "source_set_digest": bindings["source_set_digest"],
        "target_binding_digest": bindings["target_binding_digest"],
        "portable_inventory_sha256": bindings["portable_inventory_sha256"],
        "live_inventory_sha256": bindings["live_inventory_sha256"],
        "targets": [row["target_path"] for row in bindings["targets"]],
        "approval_text_path": str(APPROVAL),
        "approval_text_sha256": EXPECTED["approval"],
    }
    if OUTPUT.exists() or OUTPUT.is_symlink():
        raise RuntimeError("authorization_output_exists")
    descriptor = os.open(OUTPUT, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
    try:
        data = json.dumps(authorization, ensure_ascii=False, indent=2, sort_keys=True).encode("utf-8") + b"\n"
        os.write(descriptor, data)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)
    print(json.dumps({"target_count": len(authorization["targets"]), "authorization_sha256": sha(OUTPUT), "approval_text_sha256": EXPECTED["approval"]}, sort_keys=True))


if __name__ == "__main__":
    main()

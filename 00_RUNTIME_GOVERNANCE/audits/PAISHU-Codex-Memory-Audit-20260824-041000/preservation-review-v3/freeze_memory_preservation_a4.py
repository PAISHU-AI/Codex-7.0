#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path
from typing import Any

ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/PAISHU-Codex-Memory-Audit-20260824-041000/preservation-review-v3")
PROPOSAL = ROOT / "FINAL-MEMORY-RESOLUTION-PROPOSAL-V3.1.json"
A3_RECEIPT = ROOT / "MEMORY-A3-PORTABLE-RECEIPT.json"
OUTPUT = ROOT / "MEMORY-A4-LIVE-APPLY-PROPOSAL.json"
EXPECTED_PROPOSAL = "ff35e322551d2705c85cdafcd774fdab4f1351ab54902b6a18e1f192210279e7"
EXPECTED_A3_RECEIPT = "ec7408313940a0cd69562f1d829909bc8447a6bab7a3beb670975bb3aed6169d"


def sha(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def canonical(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def exclusive(path: Path, payload: bytes) -> None:
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    try:
        os.fchmod(descriptor, 0o600)
        os.write(descriptor, payload)
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def main() -> int:
    require(sha(PROPOSAL) == EXPECTED_PROPOSAL and sha(A3_RECEIPT) == EXPECTED_A3_RECEIPT, "A4 source binding drift")
    require(not OUTPUT.exists() and not OUTPUT.is_symlink(), "A4 proposal exists")
    source = json.loads(PROPOSAL.read_text(encoding="utf-8"))
    rows = []
    for item in source["targets"]["A4"]:
        origin = Path(item["source_after_A3"])
        target = Path(item["target"])
        post_mode = int(item["mode"], 8)
        require(origin.is_file() and not origin.is_symlink() and sha(origin) == item["post_sha256"], "A4 source posthash drift")
        require(stat.S_IMODE(origin.stat().st_mode) == post_mode, "A4 source mode drift")
        if item["precondition"] == "absent":
            require(not target.exists() and not target.is_symlink(), "A4 absent target drift")
            pre_sha = None
            pre_mode = None
        else:
            require(target.is_file() and not target.is_symlink() and sha(target) == item["pre_sha256"], "A4 replacement prehash drift")
            pre_sha = item["pre_sha256"]
            pre_mode = f"{stat.S_IMODE(target.stat().st_mode):04o}"
        rows.append({
            "source": str(origin),
            "source_sha256": item["post_sha256"],
            "source_mode": item["mode"],
            "target": str(target),
            "precondition": item["precondition"],
            "pre_sha256": pre_sha,
            "pre_mode": pre_mode,
            "post_sha256": item["post_sha256"],
            "post_mode": item["mode"],
            "operation": item["operation"],
            "privacy_class": item.get("privacy_class"),
            "public_package_allowed": item.get("public_package_allowed"),
            "colleague_package_allowed": item.get("colleague_package_allowed"),
        })
    rows.sort(key=lambda row: row["target"])
    require(len(rows) == 67 and len({row["target"] for row in rows}) == 67, "A4 target count drift")
    parents = source["apply"]["required_parent_directories"]["A4"]
    for row in parents:
        path = Path(row["path"])
        immediate = Path(row["immediate_parent"])
        require(not path.exists() and not path.is_symlink(), "A4 parent is not absent")
        require(immediate.is_dir() and not immediate.is_symlink() and stat.S_IMODE(immediate.stat().st_mode) == 0o755, "A4 immediate parent drift")
    binding_digest = hashlib.sha256(canonical(rows)).hexdigest()
    proposal = {
        "schema_version": "paishu-rule-governor/memory-preservation-a4-live-proposal-v1",
        "status": "waiting_native_home_permission",
        "parent_proposal_sha256": EXPECTED_PROPOSAL,
        "a3_receipt_sha256": EXPECTED_A3_RECEIPT,
        "target_digest": source["target_digest"],
        "apply_digest": source["apply_digest"],
        "closure_digest": source["closure_digest"],
        "plan_digest": source["plan_digest"],
        "target_count": 67,
        "target_binding_digest": binding_digest,
        "target_bindings": rows,
        "parent_directories": parents,
        "rollback": {
            "replacements": "restore exact private process-local preimages in reverse order",
            "creates": "remove only transaction-created exact files in reverse order",
            "directories": "remove only transaction-created empty directories in reverse order",
        },
        "delete_existing": False,
        "current_rebuild": False,
        "restore_apply": False,
        "provider_action": False,
        "install": False,
    }
    exclusive(OUTPUT, canonical(proposal))
    print(json.dumps({
        "ok": True,
        "output": str(OUTPUT),
        "proposal_sha256": sha(OUTPUT),
        "target_count": 67,
        "target_binding_digest": binding_digest,
        "replacement_count": sum(row["precondition"] != "absent" for row in rows),
        "create_count": sum(row["precondition"] == "absent" for row in rows),
        "parent_directory_count": 2,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

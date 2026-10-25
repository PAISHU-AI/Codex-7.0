#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import stat
import subprocess
import sys
import tomllib
from pathlib import Path


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
BASE = PROJECT / "00_RUNTIME_GOVERNANCE/remediation/memory-generation-loop-root-fix-20260822"
PLAN = BASE / "FRESH-MEMORY-MIRROR-PLAN.json"
AUTHORIZATION = BASE / "FRESH-MEMORY-MIRROR-AUTHORIZATION-v2.json"
EXECUTOR = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/durable_memory_union.py"
CONFIG = Path("/Users/hinchamtsang/.codex/config.toml")

PLAN_FILE_SHA256 = "b0bc259df00150acc704f15a9a162b47d9e34174867da3229f32ce6769658d83"
PLAN_ID = "memory-union-eabbf4a0b0f79be8"
PLAN_SHA256 = "sha256:eabbf4a0b0f79be894b3eaf78e30a8ff31e158b0e0cdc82353028cd7b6ccd750"
EXECUTOR_SHA256 = "1d13a22c1c3ac5c3acb7894892df3052a0caa98654649f579ea55e55138cf652"
CONFIG_SHA256 = "4bad9455c029c77e830a6eb0dd1fae42a96ef8bdeb444d10bd99a081cd5d10da"
TARGET_SET_SHA256 = "5426c5089fbc9b3aa1fb3ebf4140d181bd533c6837125922d2b7b4afa3d7810c"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_private_json(path: Path) -> dict:
    if not path.exists():
        raise SystemExit(f"required bound file is absent: {path}")
    if path.is_symlink():
        raise SystemExit(f"symlink rejected: {path}")
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or stat.S_IMODE(info.st_mode) != 0o600:
        raise SystemExit(f"private regular mode-0600 file required: {path}")
    return json.loads(path.read_text())


if sha256(PLAN) != PLAN_FILE_SHA256:
    raise SystemExit("plan file hash drift")
if sha256(EXECUTOR) != EXECUTOR_SHA256:
    raise SystemExit("executor hash drift")
if sha256(CONFIG) != CONFIG_SHA256:
    raise SystemExit("memory root-fix config hash drift")
config = tomllib.loads(CONFIG.read_text())
if config.get("features", {}).get("memories") is not True:
    raise SystemExit("memory feature must remain enabled for reads")
if config.get("memories") != {"generate_memories": False, "use_memories": True}:
    raise SystemExit("memory root-fix semantics drift")

plan = load_private_json(PLAN)
if plan.get("plan_id") != PLAN_ID or plan.get("plan_sha256") != PLAN_SHA256:
    raise SystemExit("plan identity drift")
if plan.get("mutation_contract", {}).get("action_class") != "A4":
    raise SystemExit("plan action class drift")
live_root = Path(plan["roots"]["live"])
target_realpaths = sorted(str(live_root / entry["relative_path"]) for entry in plan["entries"])
if len(target_realpaths) != 50 or len(set(target_realpaths)) != 50:
    raise SystemExit("exact target cardinality drift")
target_set_sha256 = hashlib.sha256(
    json.dumps(target_realpaths, ensure_ascii=False, separators=(",", ":")).encode()
).hexdigest()
if target_set_sha256 != TARGET_SET_SHA256:
    raise SystemExit("exact target set drift")

authorization = load_private_json(AUTHORIZATION)
expected_authorization = {
    "schema_version": "paishu-ceo-agent/durable-memory-reconciliation-authorization-v2",
    "approved": True,
    "action_class": "A4",
    "plan_id": PLAN_ID,
    "plan_sha256": PLAN_SHA256,
    "target_realpaths": target_realpaths,
}
if authorization != expected_authorization:
    raise SystemExit("authorization fields or exact targets drift")

environment = dict(os.environ)
environment["PYTHONDONTWRITEBYTECODE"] = "1"
completed = subprocess.run(
    [
        sys.executable,
        "-B",
        str(EXECUTOR),
        "apply",
        "--plan",
        str(PLAN),
        "--authorization",
        str(AUTHORIZATION),
    ],
    cwd=str(PROJECT),
    env=environment,
    check=False,
)
raise SystemExit(completed.returncode)

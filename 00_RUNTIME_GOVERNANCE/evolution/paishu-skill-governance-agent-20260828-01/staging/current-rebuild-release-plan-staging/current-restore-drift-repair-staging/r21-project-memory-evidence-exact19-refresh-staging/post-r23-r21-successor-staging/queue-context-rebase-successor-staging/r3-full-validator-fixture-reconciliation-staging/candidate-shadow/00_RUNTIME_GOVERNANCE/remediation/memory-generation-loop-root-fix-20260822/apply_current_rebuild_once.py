#!/usr/bin/env python3
"""Run one hash-bound Current rebuild after durable-memory parity is green."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tomllib


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
BUILDER = PROJECT / "scripts/build_current_package.py"
CONFIG = Path("/Users/hinchamtsang/.codex/config.toml")
BUILDER_SHA256 = "a1d078392663db06d104e93b5294404b358c5ef724c3fbb259ea034611c3c7fa"
CONFIG_SHA256 = "4bad9455c029c77e830a6eb0dd1fae42a96ef8bdeb444d10bd99a081cd5d10da"
TARGET_PREHASHES = {
    "输出/资产包工作区/Current/PAISHU-Codex-Current.zip": "a804396db5fdc0e02e55fb8c6e2e5f8b67a1db504b07bb97768ff205af1e198e",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.SHA256.txt": "0b4eb42e97b0f168e52d6c7ea30205ff36b2e64b74f9d19cb88f7ecf425b19f6",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.install.sh": "7d565e8c682e1c2b3f2f33c0c64024dc32f04e29ba1e2f62fa7272e8c33668f6",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.install.sh.SHA256.txt": "413c994ab3580ab47852644ed19fa1a06f18adfc52fe680c1b9e2cf83673e767",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.system-prompt-runtime.txt": "7feda192de2ca4e2e81792e08c8036983c33d97be7cc5ae1ddeb0f5fca86524e",
    "输出/资产包工作区/Current/PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt": "5143153e438b57b3cba30fd22da72c66ef01cd350c8f94f8f461a90d1b5a5870",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


require(sha256(BUILDER) == BUILDER_SHA256, "builder hash drift")
require(sha256(CONFIG) == CONFIG_SHA256, "memory root-fix config drift")
config = tomllib.loads(CONFIG.read_text(encoding="utf-8"))
require(config.get("features", {}).get("memories") is True, "memory feature drift")
require(config.get("memories") == {"generate_memories": False, "use_memories": True}, "memory settings drift")

for relative, expected in TARGET_PREHASHES.items():
    target = PROJECT / relative
    require(target.is_file() and not target.is_symlink(), f"target identity drift: {relative}")
    require(sha256(target) == expected, f"target pre-hash drift: {relative}")

environment = dict(os.environ)
environment["PYTHONDONTWRITEBYTECODE"] = "1"
parity = subprocess.run(
    [sys.executable, "-B", str(PROJECT / "scripts/audit_portable_runtime.py")],
    cwd=PROJECT,
    env=environment,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
    check=False,
)
require(parity.returncode == 0, "runtime parity preflight failed")

build = subprocess.run(
    [sys.executable, "-B", str(BUILDER), "."],
    cwd=PROJECT,
    env=environment,
    check=False,
)
require(build.returncode == 0, "Current builder failed")

post_hashes = {relative: sha256(PROJECT / relative) for relative in sorted(TARGET_PREHASHES)}
zip_relative = "输出/资产包工作区/Current/PAISHU-Codex-Current.zip"
sidecar = (PROJECT / "输出/资产包工作区/Current/PAISHU-Codex-Current.SHA256.txt").read_text(encoding="utf-8")
require(post_hashes[zip_relative] in sidecar, "Current ZIP sidecar mismatch")
print(json.dumps({
    "ok": True,
    "operation": "single-current-rebuild",
    "target_count": len(TARGET_PREHASHES),
    "post_hashes": post_hashes,
    "delete_outside_builder_contract": False,
    "provider_called": False,
}, ensure_ascii=False, sort_keys=True))

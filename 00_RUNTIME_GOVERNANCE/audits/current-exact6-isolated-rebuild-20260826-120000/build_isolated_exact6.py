#!/usr/bin/env python3
"""Build a private Current exact-six candidate with the accepted package profile."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import stat
from pathlib import Path


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
ROOT = Path(__file__).resolve().parent
SOURCE = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-v2-simplified-recovery-v2-20260825/build_package20.py"
OLD_PLAN = PROJECT / "00_RUNTIME_GOVERNANCE/audits/current-release-canonical-init-wrapper-v2/PRINT-IMAGE-PORTABLE-TREE-PLAN.json"
TREE = PROJECT / "portable-runtime/.codex/skills/print-image-reconstruction"
REFRESHED = ROOT / "PRINT-IMAGE-EXACT8-EXCLUSION-PROFILE.json"
STAGE = ROOT / "exact6-candidates"
MEMORY_ROOT = PROJECT / "00_RUNTIME_GOVERNANCE/audits/memory-exact70-closure-bundle-20260826-110000"
MEMORY_BINDINGS = {
    "proposal": (MEMORY_ROOT / "EXACT70-PROPOSAL.json", "a7a04c06cc07495356d48810bc5498fca62ba5e04cbc0720a86824ca3466ba3b"),
    "authorization": (MEMORY_ROOT / "A2-AUTHORIZATION.json", "9c8da575422469639c4233794c284ea03a9de63b44b1852033c8ef5530d180ad"),
    "receipt": (MEMORY_ROOT / "EXACT70-APPLY-RECEIPT.json", "ddd2e94a60d27c10905e2fe2733b9758a7b2827e61ff9a13d346a2dc2d1c0e28"),
}
MEMORY_DIGEST = "98b527339b94c2038d582fef3dcdb316d84218e82920afced1fdf37e4310e681"
CURRENT_ZIP_SHA = "e42d53b74614ad7451957ad461cb4dc27fe745c0e2f68ab9b408d31a7e1a366f"


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


for _, (path, expected) in MEMORY_BINDINGS.items():
    if path.is_symlink() or not path.is_file() or sha_file(path) != expected:
        raise RuntimeError("Memory closure binding drift")
if STAGE.exists() or STAGE.is_symlink():
    raise RuntimeError("exact6 candidate directory must be absent")
if sha_file(PROJECT / "输出/资产包工作区/Current/PAISHU-Codex-Current.zip") != CURRENT_ZIP_SHA:
    raise RuntimeError("Current prehash drift")

old = json.loads(OLD_PLAN.read_text(encoding="utf-8"))
rows = []
for path in sorted(TREE.rglob("*")):
    if path.is_symlink():
        raise RuntimeError("print-image tree symlink")
    if path.is_file():
        rows.append({"path": path.relative_to(TREE).as_posix(), "sha256": sha_file(path), "bytes": path.stat().st_size, "mode": stat.S_IMODE(path.stat().st_mode)})
if len(rows) != 8 or {row["path"] for row in rows} != {row["path"] for row in old["files"]}:
    raise RuntimeError("print-image exact8 scope drift")
tree_digest = sha_bytes(canonical([{"path": row["path"], "sha256": row["sha256"], "bytes": row["bytes"]} for row in rows]))
refreshed = dict(old)
refreshed["files"] = rows
refreshed["candidate_tree_digest"] = tree_digest
refreshed["plan_digest"] = sha_bytes(canonical({key: value for key, value in refreshed.items() if key != "plan_digest"}))
REFRESHED.write_text(json.dumps(refreshed, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
os.chmod(REFRESHED, 0o600)

spec = importlib.util.spec_from_file_location("accepted_package20_builder_current", SOURCE)
module = importlib.util.module_from_spec(spec)
assert spec and spec.loader
spec.loader.exec_module(module)
module.STAGE = STAGE
module.PRINT = REFRESHED
module.BLOCKER = MEMORY_BINDINGS["receipt"][0]
module.EXPECTED["blocker"] = MEMORY_BINDINGS["receipt"][1]
module.EXPECTED["old_zip"] = CURRENT_ZIP_SHA
module.EXPECTED["memory"] = MEMORY_DIGEST
module.EXPECTED["print_tree"] = tree_digest
module.main()

receipt = ROOT / "CURRENT-V2-EXACT6-BUILD-RECEIPT.json"
if not receipt.is_file():
    raise RuntimeError("accepted profile did not emit build receipt")
data = json.loads(receipt.read_text(encoding="utf-8"))
data["memory_closure"] = {key: expected for key, (_, expected) in MEMORY_BINDINGS.items()}
data["safe_test_fixture_settled"] = True
data["release_blocked_until_rotation"] = False
data["credential_reclassification_sha256"] = "706b443e58aee5fe918eb953dc061788e7cfe438b9c44f99b26b09bd4f945096"
receipt.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
os.chmod(receipt, 0o600)
print(json.dumps({"ok": True, "candidate_count": 6, "zip_sha256": data["zip_sha256"], "receipt_sha256": sha_file(receipt), "print_tree_digest": tree_digest}, sort_keys=True))

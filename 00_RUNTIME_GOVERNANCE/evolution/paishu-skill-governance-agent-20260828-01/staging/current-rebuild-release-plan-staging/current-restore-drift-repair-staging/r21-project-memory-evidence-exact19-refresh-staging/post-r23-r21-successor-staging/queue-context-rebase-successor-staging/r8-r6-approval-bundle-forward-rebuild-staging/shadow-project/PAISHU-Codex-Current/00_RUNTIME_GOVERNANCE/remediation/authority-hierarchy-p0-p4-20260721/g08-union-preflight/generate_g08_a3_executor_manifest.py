#!/usr/bin/env python3
"""Adapt the reviewed G08 candidate into the exact A3 executor manifest."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
BUNDLE = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721"
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-092700-g08-lossless-union-fresh-audit.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
CANDIDATE_MANIFEST = BUNDLE / "g08-union-preflight/run-20260721-085800/G08-LOSSLESS-CANDIDATE-MANIFEST.json"
OUTPUT = BUNDLE / "g08-union-preflight/run-20260721-085800/queue-results-092700/G08-A3-EXECUTOR-MANIFEST.json"


def canonical(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def engine_module():
    spec = importlib.util.spec_from_file_location("g08_a3_manifest_queue_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_once(path: Path, payload: bytes) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise FileExistsError("A3 manifest output is unavailable")
    fd, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    engine = engine_module()
    queue, _ = engine.read_private_json_with_sha(QUEUE_PATH)
    task_id = "REMEDIATE-SLICE-e66e3dcab95a7f69619d35b8df5742a8"
    record = queue.get("tasks", {}).get(task_id, {})
    binding = record.get("definition", {}).get("phase_slice_binding")
    approval = record.get("approval")
    if (
        queue.get("revision") != 115 or record.get("status") != "READY"
        or not isinstance(binding, dict) or binding.get("parent_finding_id") != "G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED"
        or binding.get("phase") != "A3" or not isinstance(approval, dict)
    ):
        raise SystemExit("G08 A3 Queue slice is not current and approved")
    candidate = json.loads(CANDIDATE_MANIFEST.read_text(encoding="utf-8"))
    candidate_root = Path(candidate.get("target_root", ""))
    if candidate.get("entry_count") != 14 or not candidate_root.is_dir() or candidate_root.is_symlink():
        raise SystemExit("G08 candidate tree is unavailable")
    by_target = {row["candidate_target_realpath"]: row for row in candidate.get("entries", [])}
    targets = []
    for target in binding["target_realpaths"]:
        row = by_target.get(target)
        if not isinstance(row, dict):
            raise SystemExit("G08 phase target is not in the reviewed candidate")
        relative = row["relative_path"]
        source = candidate_root / relative
        if source.is_symlink() or not source.is_file() or sha256(source) != row["candidate_sha256"].removeprefix("sha256:"):
            raise SystemExit("G08 candidate bytes drifted")
        project_relative = Path(target).relative_to(ROOT).as_posix()
        targets.append({
            "finding_id": "G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED",
            "relative_target": project_relative,
            "target_realpath": target,
            "pre_sha256": binding["current_pre_hashes"][target],
            "candidate_sha256": row["candidate_sha256"].removeprefix("sha256:"),
            "action_class": "A3",
        })
    manifest = {
        "schema_version": "paishu-ceo-agent/a3-candidate-manifest-v1",
        "queue_id": queue["queue_id"], "run_id": queue["run_id"],
        "audit_id": binding["audit_id"], "artifact_set_sha256": binding["artifact_set_sha256"],
        "finding_snapshot_sha256": binding["finding_snapshot_sha256"],
        "candidate_root": str(candidate_root), "target_count": len(targets), "targets": targets,
        "mutation_authority": False, "portable_apply_performed": False,
        "live_sync_performed": False, "current_rebuild_performed": False,
        "sensitive_data_included": False, "raw_session_content_included": False,
    }
    write_once(OUTPUT, canonical(manifest))
    print(json.dumps({"ok": True, "task_id": task_id, "target_count": len(targets), "manifest_sha256": sha256(OUTPUT)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

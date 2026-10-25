#!/usr/bin/env python3
"""Freeze exact current G08 A3 and independent G15 A4 target bindings."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import stat
import sys
import tempfile
from pathlib import Path
from typing import Any


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-092700-g08-lossless-union-fresh-audit.json"
ENGINE_PATH = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
CANDIDATE_MANIFEST = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721/g08-union-preflight/run-20260721-085800/G08-LOSSLESS-CANDIDATE-MANIFEST.json"
RESULT = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721/g08-union-preflight/run-20260721-085800/queue-results-092700/REMEDIATE-TARGET-BINDINGS.json"
G15_PLAN = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721/g08-union-preflight/run-20260721-085800/G15-LIVE-MIRROR-PREFLIGHT.json"


def canonical(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_engine():
    spec = importlib.util.spec_from_file_location("g08_g15_binding_queue_engine", ENGINE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("Queue engine cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def ensure_root(path: Path, label: str) -> Path:
    if not path.is_absolute() or not path.is_dir() or path.is_symlink() or path.resolve(strict=True) != path:
        raise RuntimeError(f"{label} is unavailable")
    return path


def is_derived_runtime_cache(relative: Path) -> bool:
    """Keep interpreter caches out of portable-to-Live target bindings."""
    return "__pycache__" in relative.parts or relative.suffix in {".pyc", ".pyo"}


def inventory_mirror(source_root: Path, target_root: Path, group: str) -> list[dict[str, Any]]:
    source_root, target_root = ensure_root(source_root, f"{group} source"), ensure_root(target_root, f"{group} target")
    rows: list[dict[str, Any]] = []
    for source in sorted(source_root.rglob("*")):
        if source.is_symlink():
            raise RuntimeError(f"{group} source contains a symlink")
        if not source.is_file():
            continue
        relative = source.relative_to(source_root)
        if is_derived_runtime_cache(relative):
            continue
        if group == "codex_skills" and relative.parts[0] == ".system":
            continue
        target = Path(os.path.realpath(target_root / relative))
        if not str(target).startswith(str(target_root) + os.sep):
            raise RuntimeError(f"{group} target escaped its root")
        if target.exists() and (target.is_symlink() or not target.is_file()):
            raise RuntimeError(f"{group} target is unsafe")
        parent = target.parent
        missing_parent_parts: list[str] = []
        while parent != target_root and not parent.exists():
            missing_parent_parts.append(parent.name)
            parent = parent.parent
        if parent != target_root and (parent.is_symlink() or not parent.is_dir()):
            raise RuntimeError(f"{group} target parent is unsafe")
        if parent == target_root and (parent.is_symlink() or not parent.is_dir()):
            raise RuntimeError(f"{group} target root is unsafe")
        source_hash = sha256_file(source)
        target_hash = "missing" if not target.exists() else sha256_file(target)
        if source_hash == target_hash:
            continue
        rows.append({
            "group": group,
            "relative_path": relative.as_posix(),
            "source_realpath": str(source),
            "target_realpath": str(target),
            "source_sha256": source_hash,
            "source_mode": stat.S_IMODE(source.stat().st_mode),
            "target_pre_sha256": target_hash,
            "target_parent_missing": bool(missing_parent_parts),
        })
    return rows


def write_new(path: Path, value: Any) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError("binding output is unavailable")
    fd, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(canonical(value))
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def main() -> int:
    engine = load_engine()
    queue, _ = engine.read_private_json_with_sha(QUEUE_PATH)
    if (
        queue.get("queue_id") != "queue-f4f3143d4ab7af3da9f560e8"
        or queue.get("revision") != 106
        or queue.get("target_mode") != "REMEDIATE"
        or queue.get("tasks", {}).get("REMEDIATE-PLAN", {}).get("status") != "SUCCEEDED"
        or queue.get("tasks", {}).get("REMEDIATE-TARGET-BINDINGS", {}).get("status") != "READY"
    ):
        raise SystemExit("Queue is not at the exact target-binding boundary")
    candidate = json.loads(CANDIDATE_MANIFEST.read_text(encoding="utf-8"))
    if candidate.get("schema_version") != "paishu-ceo-agent/g08-lossless-union-candidate-v1" or candidate.get("entry_count") != 14:
        raise SystemExit("G08 candidate manifest is invalid")
    candidate_root = Path(candidate["target_root"])
    ensure_root(candidate_root, "G08 candidate root")
    g08_targets: list[str] = []
    g08_hashes: dict[str, str] = {}
    for entry in candidate.get("entries", []):
        target = Path(entry["candidate_target_realpath"])
        source = candidate_root / entry["relative_path"]
        if target.is_symlink() or (target.exists() and not target.is_file()) or source.is_symlink() or not source.is_file():
            raise SystemExit("G08 candidate target or source is unsafe")
        if sha256_file(source) != str(entry["candidate_sha256"]).removeprefix("sha256:"):
            raise SystemExit("G08 candidate source drifted")
        normalized = str(Path(os.path.realpath(target)))
        g08_targets.append(normalized)
        g08_hashes[normalized] = engine.sha256_path(Path(normalized))
    if len(g08_targets) != 14 or len(set(g08_targets)) != 14:
        raise SystemExit("G08 target count is not exact")

    groups = [
        ("codex_skills", ROOT / "portable-runtime/.codex/skills", Path("/Users/hinchamtsang/.codex/skills")),
        ("agents", ROOT / "portable-runtime/.codex/agents", Path("/Users/hinchamtsang/.codex/agents")),
    ]
    g15_rows = [row for group, source, target in groups for row in inventory_mirror(source, target, group)]
    g15_rows.sort(key=lambda row: row["target_realpath"])
    if len(g15_rows) != 39 or len({row["target_realpath"] for row in g15_rows}) != 39:
        raise SystemExit("G15 exact non-memory mirror target surface drifted")
    g15_targets = [row["target_realpath"] for row in g15_rows]
    g15_hashes = {row["target_realpath"]: row["target_pre_sha256"] for row in g15_rows}
    plan_body = {
        "schema_version": "paishu-ceo-agent/g15-exact-live-mirror-preflight-v1",
        "queue_id": queue["queue_id"],
        "audit_id": queue["audit_lineage"]["audit_id"],
        "finding_id": "G15-DERIVED-SURFACE-CONVERGENCE-REQUIRED",
        "entry_count": len(g15_rows),
        "entries": g15_rows,
        "mutation_authority": False,
        "delete_allowed": False,
        "portable_is_source_authority": True,
        "live_or_current_written": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    g15_plan = {**plan_body, "plan_sha256": "sha256:" + sha256_bytes(canonical(plan_body))}
    result = {
        "schema_version": "paishu-ceo-agent/task-result-v1",
        "task_id": "REMEDIATE-TARGET-BINDINGS",
        "outcome": "SUCCEEDED",
        "redacted_summary": "Bound 14 G08 Portable A3 candidate targets and 39 independent G15 non-memory Live A4 targets; no Runtime mutation was performed.",
        "evidence_refs": [
            "g08:candidate-manifest:14-targets",
            "g15:exact-live-mirror-preflight:39-targets",
            "boundary:no-delete-and-no-current-write",
        ],
        "finding_bindings": [
            {"finding_id": "G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED", "target_realpaths": g08_targets,
             "current_pre_hashes": g08_hashes, "compensation_scope": "G08 A3 only: atomic no-delete Portable promotion with in-transaction compensation; Live mirror requires a later fresh plan."},
            {"finding_id": "G15-DERIVED-SURFACE-CONVERGENCE-REQUIRED", "target_realpaths": g15_targets,
             "current_pre_hashes": g15_hashes, "compensation_scope": "G15 A4 only: atomic no-delete Portable-to-Live mirror of the exact non-memory target set with in-transaction compensation."},
        ],
        "runtime_mutation": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    write_new(G15_PLAN, g15_plan)
    try:
        write_new(RESULT, result)
    except Exception:
        G15_PLAN.unlink(missing_ok=True)
        raise
    print(json.dumps({"ok": True, "g08_targets": len(g08_targets), "g15_targets": len(g15_rows), "g15_plan_sha256": g15_plan["plan_sha256"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

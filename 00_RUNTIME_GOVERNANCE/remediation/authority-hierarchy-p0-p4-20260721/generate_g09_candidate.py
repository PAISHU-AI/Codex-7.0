#!/usr/bin/env python3
"""Build a bounded, append-only G09 candidate without touching canonical targets.

The candidate covers only the frozen G09 phase-slice targets.  It refreshes
stale evidence by adding replacement records and invalidations, then refreshes
only the graph hashes whose evidence bytes changed.  The generated files are
kept below the remediation bundle until the exact A3 executor validates and
applies them.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ").resolve()
BUNDLE = ROOT / "00_RUNTIME_GOVERNANCE/remediation/authority-hierarchy-p0-p4-20260721"
QUEUE_PATH = ROOT / "00_RUNTIME_GOVERNANCE/queues/queue-20260721-032819-authority-hierarchy-p0-p4-successor.json"
TASK_ID = "REMEDIATE-SLICE-0e2a3df4d4aaa62ba3681fa77b38a812"
FINDING_ID = "G09-PROJECT-EVIDENCE-HASH-DRIFT"
CANDIDATE_ROOT = BUNDLE / "candidate/g09-staging"
MANIFEST_PATH = BUNDLE / "G09-CANDIDATE-MANIFEST-REV107.json"
REPLACEMENT_PREFIX = "g09"


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def canonical_json(value: Any) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        + "\n"
    ).encode("utf-8")


def pretty_json(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def read_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path.name} must contain an object")
    return value


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        value = json.loads(line)
        if not isinstance(value, dict):
            raise ValueError(f"{path.name} contains a non-object row")
        rows.append(value)
    return rows


def jsonl_bytes(rows: list[dict[str, Any]]) -> bytes:
    return (
        "\n".join(
            json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            for row in rows
        )
        + "\n"
    ).encode("utf-8")


def atomic_create(path: Path, data: bytes, mode: int) -> None:
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"refusing to overwrite {path}")
    if not path.parent.is_dir() or path.parent.is_symlink():
        raise FileNotFoundError(f"output parent is unavailable: {path.parent}")
    temporary: Path | None = None
    try:
        fd, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
        temporary = Path(raw)
        os.fchmod(fd, mode)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, mode)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def atomic_create_nested(path: Path, data: bytes, mode: int) -> None:
    if path.exists() or path.is_symlink():
        raise FileExistsError(f"refusing to overwrite {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    os.chmod(path.parent, 0o700)
    temporary: Path | None = None
    try:
        fd, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
        temporary = Path(raw)
        os.fchmod(fd, mode)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, mode)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def candidate_path(relative: str) -> Path:
    value = Path(relative)
    if value.is_absolute() or ".." in value.parts:
        raise ValueError("candidate relative path is unsafe")
    return CANDIDATE_ROOT / value


def active_stale_evidence(
    evidence: list[dict[str, Any]], invalidations: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    invalidated = {str(row.get("target_id", "")) for row in invalidations}
    stale: list[dict[str, Any]] = []
    for row in evidence:
        row_id = str(row.get("id", ""))
        if not row_id or row_id in invalidated:
            continue
        source = Path(str(row.get("source", "")))
        if source.is_absolute() or not source.parts or ".." in source.parts:
            raise ValueError(f"active evidence source is unsafe: {row_id}")
        target = ROOT / source
        if not target.is_file():
            raise ValueError(f"active evidence source is missing: {row_id}")
        if row.get("source_hash") != f"sha256:{sha256_file(target)}":
            stale.append(row)
    return stale


def candidate_source_hash(source: str, staged_files: dict[str, bytes]) -> str:
    relative = Path(source)
    if relative.is_absolute() or not relative.parts or ".." in relative.parts:
        raise ValueError("candidate evidence source is unsafe")
    normalized = str(relative)
    data = staged_files.get(normalized)
    if data is not None:
        return f"sha256:{sha256_bytes(data)}"
    target = ROOT / relative
    if not target.is_file():
        raise ValueError("candidate evidence source is missing")
    return f"sha256:{sha256_file(target)}"


def validate_candidate(
    evidence: list[dict[str, Any]],
    invalidations: list[dict[str, Any]],
    graph: dict[str, Any],
    staged_files: dict[str, bytes],
) -> tuple[int, int]:
    ids = {str(row.get("id", "")) for row in evidence}
    invalidated = {str(row.get("target_id", "")) for row in invalidations}
    evidence_errors = 0
    for row in evidence:
        if str(row.get("id", "")) in invalidated:
            continue
        try:
            expected_hash = candidate_source_hash(str(row.get("source", "")), staged_files)
        except ValueError:
            evidence_errors += 1
            continue
        if row.get("source_hash") != expected_hash:
            evidence_errors += 1
    for row in invalidations:
        if str(row.get("target_id", "")) not in ids:
            evidence_errors += 1
        replacement = row.get("replacement_id")
        if replacement and str(replacement) not in ids:
            evidence_errors += 1
    graph_errors = 0
    for group in ("nodes", "edges"):
        rows = graph.get(group)
        if not isinstance(rows, list):
            raise ValueError(f"graph {group} must be an array")
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError(f"graph {group} contains a non-object")
            sources = row.get("evidence")
            if not isinstance(sources, list) or len(sources) != 1:
                raise ValueError(f"graph {group} must retain exactly one evidence path")
            try:
                expected_hash = candidate_source_hash(str(sources[0]), staged_files)
            except ValueError:
                graph_errors += 1
                continue
            if row.get("source_hash") != expected_hash:
                graph_errors += 1
    return evidence_errors, graph_errors


def main() -> int:
    global QUEUE_PATH, TASK_ID, CANDIDATE_ROOT, MANIFEST_PATH, REPLACEMENT_PREFIX
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", type=Path, default=QUEUE_PATH)
    parser.add_argument("--task-id", default=TASK_ID)
    parser.add_argument("--candidate-root", type=Path, default=CANDIDATE_ROOT)
    parser.add_argument("--manifest", type=Path, default=MANIFEST_PATH)
    parser.add_argument("--replacement-prefix", default=REPLACEMENT_PREFIX)
    args = parser.parse_args()
    QUEUE_PATH = args.queue.resolve()
    TASK_ID = str(args.task_id)
    CANDIDATE_ROOT = args.candidate_root.resolve()
    MANIFEST_PATH = args.manifest.resolve()
    REPLACEMENT_PREFIX = str(args.replacement_prefix)
    if (
        not QUEUE_PATH.is_relative_to(ROOT / "00_RUNTIME_GOVERNANCE/queues")
        or not TASK_ID.startswith("REMEDIATE-SLICE-")
        or not CANDIDATE_ROOT.is_relative_to(BUNDLE / "candidate")
        or not MANIFEST_PATH.is_relative_to(BUNDLE)
        or re.fullmatch(r"[a-z0-9][a-z0-9-]{0,31}", REPLACEMENT_PREFIX) is None
    ):
        raise SystemExit("G09 candidate arguments are outside the governed remediation scope")
    if MANIFEST_PATH.exists() or MANIFEST_PATH.is_symlink():
        raise SystemExit("G09 candidate manifest already exists; refusing replacement")
    resume = CANDIDATE_ROOT.exists()
    if resume and (not CANDIDATE_ROOT.is_dir() or CANDIDATE_ROOT.is_symlink()):
        raise SystemExit("G09 candidate root is not a safe directory")

    queue = read_json(QUEUE_PATH)
    record = queue.get("tasks", {}).get(TASK_ID)
    if not isinstance(record, dict) or record.get("status") != "WAITING_APPROVAL":
        raise SystemExit("G09 task is not a current WAITING_APPROVAL slice")
    binding = record.get("definition", {}).get("phase_slice_binding")
    if not isinstance(binding, dict) or binding.get("parent_finding_id") != FINDING_ID:
        raise SystemExit("G09 phase-slice binding is unavailable")

    target_paths = binding.get("target_realpaths")
    pre_hashes = binding.get("current_pre_hashes")
    if not isinstance(target_paths, list) or not isinstance(pre_hashes, dict):
        raise SystemExit("G09 phase-slice target binding is malformed")
    relative_targets = [str(Path(path).resolve().relative_to(ROOT)) for path in target_paths]
    expected = {
        "docs/memory/evidence/index.jsonl",
        "docs/memory/invalidations.jsonl",
        "docs/knowledge/project-graph.json",
    }
    if set(relative_targets) != expected:
        raise SystemExit("G09 target set is not the approved three-file scope")
    for target in target_paths:
        current = sha256_file(Path(target))
        if current != pre_hashes.get(target):
            raise SystemExit("G09 pre-hash drifted before candidate construction")

    evidence_path = ROOT / "docs/memory/evidence/index.jsonl"
    invalidations_path = ROOT / "docs/memory/invalidations.jsonl"
    graph_path = ROOT / "docs/knowledge/project-graph.json"
    evidence = read_jsonl(evidence_path)
    invalidations = read_jsonl(invalidations_path)
    graph = read_json(graph_path)
    stale = active_stale_evidence(evidence, invalidations)
    if not stale:
        raise SystemExit("G09 candidate has no active stale evidence to repair")

    if resume:
        existing_candidate_evidence = candidate_path("docs/memory/evidence/index.jsonl")
        if not existing_candidate_evidence.is_file() or existing_candidate_evidence.is_symlink():
            raise SystemExit("partial G09 candidate has no safe evidence ledger")
        candidate_stamps = {
            str(row.get("captured_at", ""))
            for row in read_jsonl(existing_candidate_evidence)
            if str(row.get("id", "")).startswith(f"ev.2026-07-21.{REPLACEMENT_PREFIX}.")
        }
        if len(candidate_stamps) != 1 or not next(iter(candidate_stamps)):
            raise SystemExit("partial G09 candidate has no stable replacement timestamp")
        stamp = next(iter(candidate_stamps))
    else:
        stamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    existing_ids = {str(row.get("id", "")) for row in evidence}
    existing_invalidations = {str(row.get("id", "")) for row in invalidations}

    updated_graph = json.loads(json.dumps(graph))
    refreshed_nodes = 0
    refreshed_edges = 0
    for group, counter in (("nodes", "node"), ("edges", "edge")):
        rows = updated_graph.get(group)
        if not isinstance(rows, list):
            raise SystemExit(f"graph {group} is malformed")
        for row in rows:
            if not isinstance(row, dict):
                raise SystemExit(f"graph {group} contains a non-object")
            evidence_paths = row.get("evidence")
            if not isinstance(evidence_paths, list) or len(evidence_paths) != 1:
                raise SystemExit(f"graph {group} evidence shape is unsupported")
            source = Path(str(evidence_paths[0]))
            source_path = ROOT / source
            if not source_path.is_file():
                raise SystemExit(f"graph {group} evidence is missing")
            expected_hash = f"sha256:{sha256_file(source_path)}"
            if row.get("source_hash") != expected_hash:
                row["source_hash"] = expected_hash
                row["last_verified"] = stamp
                if counter == "node":
                    refreshed_nodes += 1
                else:
                    refreshed_edges += 1
    updated_graph["generated_at"] = stamp
    staged_graph = pretty_json(updated_graph)

    replacements: list[dict[str, Any]] = []
    new_invalidations: list[dict[str, Any]] = []
    for index, old in enumerate(stale, start=1):
        replacement_id = f"ev.2026-07-21.{REPLACEMENT_PREFIX}.{index:03d}"
        invalidation_id = f"inv.2026-07-21.{REPLACEMENT_PREFIX}.{index:03d}"
        if replacement_id in existing_ids or invalidation_id in existing_invalidations:
            raise SystemExit("G09 replacement identifier collision")
        source = str(old["source"])
        replacement = dict(old)
        replacement.update(
            {
                "id": replacement_id,
                "captured_at": stamp,
                "source_hash": candidate_source_hash(
                    source, {"docs/knowledge/project-graph.json": staged_graph}
                ),
                "summary": f"Current G09 replacement for {old['id']}: {old['summary']}",
            }
        )
        replacements.append(replacement)
        new_invalidations.append(
            {
                "id": invalidation_id,
                "invalidated_at": stamp,
                "target_id": old["id"],
                "reason": "G09 source-hash drift; append-only replacement binds current source bytes.",
                "replacement_id": replacement_id,
                "evidence": [source],
            }
        )

    candidate_evidence = [*evidence, *replacements]
    candidate_invalidations = [*invalidations, *new_invalidations]
    file_data = {
        "docs/memory/evidence/index.jsonl": jsonl_bytes(candidate_evidence),
        "docs/memory/invalidations.jsonl": jsonl_bytes(candidate_invalidations),
        "docs/knowledge/project-graph.json": staged_graph,
    }
    evidence_errors, graph_errors = validate_candidate(
        candidate_evidence, candidate_invalidations, updated_graph, file_data
    )
    if evidence_errors or graph_errors:
        raise SystemExit("candidate verification failed before staging")

    if not resume:
        CANDIDATE_ROOT.mkdir(parents=True, exist_ok=False)
        os.chmod(CANDIDATE_ROOT, 0o700)
    for relative in relative_targets:
        source = ROOT / relative
        mode = stat.S_IMODE(source.stat().st_mode)
        if mode not in {0o600, 0o640, 0o644}:
            raise SystemExit("G09 source mode is not safely reproducible")
        target = candidate_path(relative)
        if resume:
            if (
                not target.is_file()
                or target.is_symlink()
                or target.read_bytes() != file_data[relative]
                or stat.S_IMODE(target.stat().st_mode) != mode
            ):
                raise SystemExit("partial G09 candidate does not match the fresh derived state")
        else:
            atomic_create_nested(target, file_data[relative], mode)

    targets = []
    for target in target_paths:
        relative = str(Path(target).resolve().relative_to(ROOT))
        targets.append(
            {
                "finding_id": FINDING_ID,
                "relative_target": relative,
                "target_realpath": target,
                "pre_sha256": pre_hashes[target],
                "candidate_sha256": sha256_file(candidate_path(relative)),
                "action_class": "A3",
            }
        )
    lineage = queue.get("audit_lineage")
    if not isinstance(lineage, dict):
        raise SystemExit("Queue audit lineage is unavailable")
    manifest = {
        "schema_version": "paishu-ceo-agent/a3-candidate-manifest-v1",
        "queue_id": queue["queue_id"],
        "run_id": queue["run_id"],
        "audit_id": lineage["audit_id"],
        "artifact_set_sha256": lineage["artifact_set_sha256"],
        "finding_snapshot_sha256": queue["finding_snapshot_sha256"],
        "candidate_root": str(CANDIDATE_ROOT),
        "target_count": len(targets),
        "targets": targets,
        "mutation_authority": False,
        "portable_apply_performed": False,
        "live_sync_performed": False,
        "current_rebuild_performed": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    atomic_create(MANIFEST_PATH, canonical_json(manifest), 0o600)
    print(
        json.dumps(
            {
                "ok": True,
                "candidate_root": str(CANDIDATE_ROOT),
                "manifest": str(MANIFEST_PATH),
                "manifest_sha256": sha256_file(MANIFEST_PATH),
                "target_count": len(targets),
                "evidence_replacements": len(replacements),
                "invalidations": len(new_invalidations),
                "graph_nodes_refreshed": refreshed_nodes,
                "graph_edges_refreshed": refreshed_edges,
                "mutation_performed": False,
            },
            ensure_ascii=False,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

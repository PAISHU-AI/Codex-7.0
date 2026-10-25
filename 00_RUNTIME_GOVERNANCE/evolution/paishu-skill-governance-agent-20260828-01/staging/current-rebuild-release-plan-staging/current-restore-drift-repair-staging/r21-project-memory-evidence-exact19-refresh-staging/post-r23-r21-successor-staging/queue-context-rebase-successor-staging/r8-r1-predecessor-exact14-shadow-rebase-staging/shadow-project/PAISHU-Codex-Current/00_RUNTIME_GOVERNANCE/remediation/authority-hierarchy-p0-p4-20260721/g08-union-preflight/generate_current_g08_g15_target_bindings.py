#!/usr/bin/env python3
"""Generate current G08/G15 target bindings at the exact queue boundary.

Both target sets are freshly verified here.  G08 is derived only from its
post-A3 Portable-authority A4 plan.  G15 is newly inventoried from Portable to
Live with the same exclusions as the portable runtime audit.  The script is
read-only with respect to both Runtime roots; it writes only new private
preflight/result artifacts for queue completion.
"""

from __future__ import annotations

import argparse
import copy
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any


G08_FINDING = "G08-DURABLE-MEMORY-LOSSLESS-UNION-REQUIRED"
G15_FINDING = "G15-DERIVED-SURFACE-CONVERGENCE-REQUIRED"
G08_PLAN_SCHEMA = "paishu-ceo-agent/durable-memory-reconciliation-plan-v2"
G08_AUDIT_SCHEMA = "paishu-ceo-agent/g08-post-a3-mirror-preflight-audit-v1"


def load_module(name: str, path: Path) -> Any:
    resolved = path.resolve(strict=True)
    if path.is_symlink() or not resolved.is_file():
        raise RuntimeError(f"{name} is unavailable")
    spec = importlib.util.spec_from_file_location(name, resolved)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {name}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def write_new(path: Path, payload: bytes) -> None:
    if not path.is_absolute() or path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError("output must be a new regular file under an existing directory")
    descriptor, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb", closefd=True) as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def canonical_path(root: Path, relative: str, label: str) -> Path:
    candidate = Path(os.path.realpath(root / relative))
    if candidate != root and root not in candidate.parents:
        raise RuntimeError(f"{label} escaped its governed root")
    return candidate


def raw_sha256(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.startswith("sha256:") or len(value) != 71:
        raise RuntimeError(f"{label} is not a sha256 proof")
    return value.removeprefix("sha256:")


def g08_binding_rows(
    engine: Any,
    plan_path: Path,
    audit_path: Path,
    portable_root: Path,
    live_root: Path,
) -> tuple[list[str], dict[str, str], str]:
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    if (
        not isinstance(plan, dict)
        or plan.get("schema_version") != G08_PLAN_SCHEMA
        or plan.get("strategy") != "mirror-portable-to-live"
        or plan.get("mutation_contract", {}).get("action_class") != "A4"
        or plan.get("mutation_contract", {}).get("portable_is_source_authority") is not True
        or plan.get("mutation_contract", {}).get("delete_allowed") is not False
        or plan.get("roots") != {"portable": str(portable_root), "live": str(live_root)}
        or not isinstance(audit, dict)
        or audit.get("schema_version") != G08_AUDIT_SCHEMA
        or audit.get("finding_id") != G08_FINDING
        or audit.get("plan_sha256") != plan.get("plan_sha256")
        or audit.get("memory_mutation_performed") is not False
        or audit.get("delete_allowed") is not False
    ):
        raise RuntimeError("G08 post-A3 A4 evidence is not current or exact")
    targets: list[str] = []
    hashes: dict[str, str] = {}
    entries = plan.get("entries")
    if not isinstance(entries, list) or not entries:
        raise RuntimeError("G08 plan has no target entries")
    for entry in entries:
        if not isinstance(entry, dict) or entry.get("operation") != "atomic-copy-no-delete":
            raise RuntimeError("G08 plan contains a non-mirror operation")
        relative = entry.get("relative_path")
        if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
            raise RuntimeError("G08 plan relative path is invalid")
        source = canonical_path(portable_root, relative, "G08 Portable source")
        target = canonical_path(live_root, relative, "G08 Live target")
        if source.is_symlink() or not source.is_file():
            raise RuntimeError("G08 Portable source is unavailable")
        if engine.sha256_path(source) != raw_sha256(entry.get("source_sha256"), "G08 source"):
            raise RuntimeError("G08 Portable source drifted after the post-A3 preflight")
        precondition = entry.get("target_precondition")
        if not isinstance(precondition, dict):
            raise RuntimeError("G08 target precondition is invalid")
        expected = "missing" if precondition.get("kind") == "absent" else raw_sha256(precondition.get("sha256"), "G08 target")
        actual = engine.sha256_path(target)
        if actual != expected:
            raise RuntimeError("G08 Live target drifted after the post-A3 preflight")
        normalized = str(target)
        targets.append(normalized)
        hashes[normalized] = actual
    if len(targets) != len(set(targets)):
        raise RuntimeError("G08 plan contains duplicate target paths")
    return targets, hashes, str(plan["plan_sha256"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--g15-preflight", type=Path, required=True)
    parser.add_argument("--result", type=Path, required=True)
    parser.add_argument("--g08-plan", type=Path, required=True)
    parser.add_argument("--g08-audit", type=Path, required=True)
    parser.add_argument("--portable-memory", type=Path, required=True)
    parser.add_argument("--live-memory", type=Path, required=True)
    parser.add_argument("--portable-skills", type=Path, required=True)
    parser.add_argument("--live-skills", type=Path, required=True)
    parser.add_argument("--portable-agents", type=Path, required=True)
    parser.add_argument("--live-agents", type=Path, required=True)
    parser.add_argument("--portable-agent-skills", type=Path, required=True)
    parser.add_argument("--live-agent-skills", type=Path, required=True)
    args = parser.parse_args(argv)

    engine = load_module("g08_g15_target_binding_engine", args.engine)
    g15 = load_module("g15_current_live_mirror_preflight", Path(__file__).with_name("g15_current_live_mirror_preflight.py"))
    queue, _ = engine.read_private_json_with_sha(args.queue.resolve())
    binding_task = queue.get("tasks", {}).get("REMEDIATE-TARGET-BINDINGS")
    if (
        queue.get("target_mode") != "REMEDIATE"
        or not isinstance(binding_task, dict)
        or binding_task.get("status") != "RUNNING"
        or queue.get("tasks", {}).get(f"REMEDIATE-FINDING-{G08_FINDING}", {}).get("definition", {}).get("finding_binding", {}).get("finding_action") != "approval_required"
        or queue.get("tasks", {}).get(f"REMEDIATE-FINDING-{G15_FINDING}", {}).get("definition", {}).get("finding_binding", {}).get("finding_action") != "approval_required"
    ):
        raise SystemExit("Queue is not at the exact G08/G15 target-binding boundary")

    portable_memory = g15.canonical_root(args.portable_memory, "Portable memory root")
    live_memory = g15.canonical_root(args.live_memory, "Live memory root")
    g08_targets, g08_hashes, g08_plan_sha256 = g08_binding_rows(
        engine, args.g08_plan.resolve(), args.g08_audit.resolve(), portable_memory, live_memory
    )
    preflight = g15.build_preflight([
        ("codex_skills", args.portable_skills, args.live_skills),
        ("agents", args.portable_agents, args.live_agents),
        ("agent_skills", args.portable_agent_skills, args.live_agent_skills),
    ])
    entries = preflight["entries"]
    if not entries:
        raise SystemExit("G15 Finding needs a fresh audit because no current A4 targets remain")
    g15_targets = [row["target_realpath"] for row in entries]
    g15_hashes = {row["target_realpath"]: row["target_pre_sha256"] for row in entries}
    result = {
        "schema_version": engine.RESULT_SCHEMA,
        "task_id": "REMEDIATE-TARGET-BINDINGS",
        "outcome": "SUCCEEDED",
        "redacted_summary": (
            f"Bound {len(g08_targets)} exact G08 memory A4 targets from the post-A3 Portable plan and "
            f"{len(g15_targets)} current G15 non-memory A4 targets; caches, Live-only assets, Live, and Current mutations remain excluded."
        ),
        "evidence_refs": [
            f"g08:post-a3-mirror-plan:{g08_plan_sha256}",
            f"g15:current-live-mirror-preflight:{preflight['preflight_sha256']}",
            "boundary:no-delete-no-current-write-no-live-write",
        ],
        "finding_bindings": [
            {
                "finding_id": G08_FINDING,
                "target_realpaths": g08_targets,
                "current_pre_hashes": g08_hashes,
                "compensation_scope": "G08 A4 only: exact Portable-to-Live no-delete memory mirror with per-target atomic replacement and pre-write compensation; Current remains outside this slice.",
            },
            {
                "finding_id": G15_FINDING,
                "target_realpaths": g15_targets,
                "current_pre_hashes": g15_hashes,
                "compensation_scope": "G15 A4 only: exact Portable-to-Live no-delete non-memory mirror with per-target atomic replacement and pre-write compensation; derived caches and Current remain outside this slice.",
            },
        ],
        "runtime_mutation": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    engine.validate_result(result, "REMEDIATE-TARGET-BINDINGS", binding_task)
    engine.apply_target_bindings(copy.deepcopy(queue), result["finding_bindings"])
    try:
        write_new(args.g15_preflight.resolve(), g15.canonical_json(preflight))
        write_new(args.result.resolve(), engine.canonical_json(result))
    except Exception:
        args.g15_preflight.resolve().unlink(missing_ok=True)
        raise
    print(json.dumps({
        "ok": True,
        "binding_revision": queue["revision"],
        "g08_target_count": len(g08_targets),
        "g15_target_count": len(g15_targets),
        "g15_preflight_sha256": preflight["preflight_sha256"],
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

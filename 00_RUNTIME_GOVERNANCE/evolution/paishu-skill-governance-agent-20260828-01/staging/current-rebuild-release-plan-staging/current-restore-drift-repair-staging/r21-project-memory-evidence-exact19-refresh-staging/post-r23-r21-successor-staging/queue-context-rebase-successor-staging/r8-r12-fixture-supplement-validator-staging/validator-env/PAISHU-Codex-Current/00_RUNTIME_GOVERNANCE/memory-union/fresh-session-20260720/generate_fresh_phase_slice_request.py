#!/usr/bin/env python3
"""Create one immutable no-authority phase-slice request from a frozen parent."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("paishu_phase_slice_queue", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load Queue engine: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument(
        "--finding-id",
        choices=(
            "G03-CATALOG-DOC-DRIFT",
            "G08-POST-FRESH-MEMORY-DRIFT",
            "G09-EVOLUTION-EVIDENCE-STALE",
        ),
        required=True,
    )
    parser.add_argument("--creator", default="rule-governor")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    engine = load_engine(args.engine.expanduser().resolve(strict=True))
    queue_path = args.queue.expanduser().resolve(strict=True)
    queue = engine.load_queue(queue_path)
    parent_task_id = f"REMEDIATE-FINDING-{args.finding_id}"
    record = queue["tasks"].get(parent_task_id)
    if not isinstance(record, dict):
        raise RuntimeError(f"missing parent Finding: {args.finding_id}")
    parent = record["definition"].get("finding_binding")
    if not isinstance(parent, dict) or parent.get("targets_bound") is not True:
        raise RuntimeError(f"unbound parent Finding: {args.finding_id}")
    targets = parent["target_realpaths"]
    project_root = Path(queue["project_root"]).resolve()
    if args.finding_id == "G08-POST-FRESH-MEMORY-DRIFT":
        project_targets = [target for target in targets if Path(target).is_relative_to(project_root)]
        live_targets = [target for target in targets if not Path(target).is_relative_to(project_root)]
        if len(project_targets) != 1 or len(live_targets) != 1:
            raise RuntimeError("G08 must bind exactly one Portable A3 root and one Live A4 root")
        slices = [
            {"phase": "A3", "target_realpaths": project_targets},
            {"phase": "A4", "target_realpaths": live_targets},
        ]
    else:
        if any(not Path(target).is_relative_to(project_root) for target in targets):
            raise RuntimeError("project-only Finding contains a non-project target")
        slices = [{"phase": "A3", "target_realpaths": targets}]

    value = {
        "schema_version": engine.PHASE_SLICE_REQUEST_SCHEMA,
        "queue_id": queue["queue_id"],
        "parent_finding_id": args.finding_id,
        "parent_binding_digest": engine.parent_finding_binding_digest(parent),
        "plan_digest": queue["plan_digest"],
        "target_bindings_digest": queue["target_bindings_digest"],
        "binding_revision": queue["revision"],
        "engine_sha256": engine.engine_sha256(),
        "creator": args.creator,
        "rationale": "Partition the frozen parent targets into exact A3 project and A4 Live phases without granting remediation authority.",
        "issued_at": engine.now(),
        "remediation_authority": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "slices": slices,
    }
    output = args.output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f".{output.name}.tmp-{os.getpid()}")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.chmod(temporary, 0o600)
    os.replace(temporary, output)
    print(json.dumps({"ok": True, "binding_revision": queue["revision"], "finding_id": args.finding_id, "slice_count": len(slices), "output": str(output)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

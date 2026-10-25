#!/usr/bin/env python3
"""Freeze the exact project and memory roots for the five-finding successor."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path


def load_engine(path: Path):
    spec = importlib.util.spec_from_file_location("paishu_target_binding_queue", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load Queue engine: {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def absolute_targets(root: Path, values: list[str | Path]) -> list[str]:
    result: list[str] = []
    for value in values:
        path = value if isinstance(value, Path) else root / value
        result.append(str(path.expanduser().resolve()))
    return result


def binding(engine, finding_id: str, targets: list[str], scope: str) -> dict[str, object]:
    return {
        "finding_id": finding_id,
        "target_realpaths": targets,
        "current_pre_hashes": {target: engine.sha256_path(Path(target)) for target in targets},
        "compensation_scope": scope,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", type=Path, required=True)
    parser.add_argument("--queue", type=Path, required=True)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--live-memory-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    engine = load_engine(args.engine.expanduser().resolve(strict=True))
    queue_path = args.queue.expanduser().resolve(strict=True)
    root = args.project_root.expanduser().resolve(strict=True)
    live_memory = args.live_memory_root.expanduser().resolve(strict=True)
    queue = engine.load_queue(queue_path)
    task_id = "REMEDIATE-TARGET-BINDINGS"
    record = queue["tasks"].get(task_id)
    if not isinstance(record, dict) or record.get("status") != "RUNNING":
        raise RuntimeError("REMEDIATE-TARGET-BINDINGS must be RUNNING")

    g03 = absolute_targets(root, [
        "AGENTS.md",
        ".ai_project.md",
        "00_RUNTIME_GOVERNANCE/audits/CURRENT_RUNTIME.md",
        "docs/CURRENT_OPERATING_STATE.md",
        "docs/release/V6.0_HARDENING.md",
        "docs/maintenance/debug-reports/runtime-failure-governance-20260720.md",
    ])
    g08 = [
        str((root / "portable-runtime/.codex/memories").resolve(strict=True)),
        str(live_memory),
    ]
    g09 = absolute_targets(root, [
        "docs/memory/evidence/index.jsonl",
        "docs/memory/invalidations.jsonl",
        "docs/knowledge/project-graph.json",
    ])
    rows = [
        binding(engine, "G03-CATALOG-DOC-DRIFT", g03, "project-governance-documents"),
        binding(engine, "G08-POST-FRESH-MEMORY-DRIFT", g08, "durable-memory-roots"),
        binding(engine, "G09-EVOLUTION-EVIDENCE-STALE", g09, "project-evidence-ledger-and-derived-graph"),
    ]
    value = {
        "schema_version": engine.RESULT_SCHEMA,
        "task_id": task_id,
        "outcome": "SUCCEEDED",
        "redacted_summary": "Frozen exact current pre-hashes for six project-governance documents, both durable-memory roots, and three project-evidence targets; manual-only findings carry no mutation targets.",
        "evidence_refs": [
            "finding:G03-CATALOG-DOC-DRIFT:6-targets",
            "finding:G08-POST-FRESH-MEMORY-DRIFT:2-roots",
            "finding:G09-EVOLUTION-EVIDENCE-STALE:3-targets",
            "memory-write-authority:not-granted-by-binding",
        ],
        "sensitive_data_included": False,
        "raw_session_content_included": False,
        "runtime_mutation": False,
        "finding_bindings": rows,
    }
    engine.validate_result(value, task_id, record)
    engine.apply_target_bindings(json.loads(json.dumps(queue)), rows)

    output = args.output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(f".{output.name}.tmp-{os.getpid()}")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.chmod(temporary, 0o600)
    os.replace(temporary, output)
    print(json.dumps({"ok": True, "finding_binding_count": len(rows), "output": str(output)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

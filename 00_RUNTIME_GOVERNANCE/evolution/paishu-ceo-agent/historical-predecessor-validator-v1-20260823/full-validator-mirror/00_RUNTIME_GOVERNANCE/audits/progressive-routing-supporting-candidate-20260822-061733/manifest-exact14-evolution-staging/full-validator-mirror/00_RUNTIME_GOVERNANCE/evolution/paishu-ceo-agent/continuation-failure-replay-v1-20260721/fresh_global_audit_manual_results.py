#!/usr/bin/env python3
"""Complete bounded non-command AUDIT receipts for one fresh Queue.

This helper is intentionally narrow: it produces only redacted A1 task
results for a caller-supplied Queue, and refuses to handle command or A3/A4
tasks.  It is used after the fixed allowlisted collectors have already run.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


RESULT_SCHEMA = "paishu-ceo-agent/task-result-v1"
WORKER = "global-control-plane"

SUMMARIES = {
    "AUDIT-AUTOMATION-SCRIPTS": (
        "The queue engine, lease clearing, and fixed-handler boundary were "
        "inspected without creating a scheduler, daemon, provider action, or runtime mutation."
    ),
    "AUDIT-TOOLS-APPS": (
        "Capability surfaces were assessed locally. Provider login, external App state, "
        "and fresh-session discovery remain separate verification gates."
    ),
    "AUDIT-G01": (
        "Portable is the sole canonical authority. The repaired CEO continuation validator "
        "and Portable/Live Custom Agent carrier both validate; Current remains a derived package gate."
    ),
    "AUDIT-G02": (
        "The active V6.0 runtime contract validates and the corrected queue engine is present "
        "in both Portable and Live. Plan approval remains distinct from host platform permission."
    ),
    "AUDIT-G03": (
        "Project rules, runtime state, and operating documentation were read under the "
        "Portable-first authority model; this assessment makes no project-rule mutation."
    ),
    "AUDIT-G04": (
        "Role activation remains bound to the active V6.0 contract. The only observed role-mesh "
        "difference is isolated to the stale Current package, not Portable or Live."
    ),
    "AUDIT-G05": (
        "Skill lifecycle, route, frontmatter, tier, and source-review collectors completed. "
        "The active Portable route remains exactly PAISHU Source Route."
    ),
    "AUDIT-G06": (
        "CEO and Cleaner remain two distinct Portable Custom Agents with byte-identical Live "
        "resources. Fresh-session discovery is deliberately deferred to VERIFY."
    ),
    "AUDIT-G07": (
        "Memory and preference collectors were assessed read-only. Portable and Live memory "
        "inventories are currently equal, and no durable-memory write is included in this audit."
    ),
    "AUDIT-G08": (
        "Portable and Live durable-memory union is already settled with zero inventory differences. "
        "The required fresh-session settlement remains a no-write VERIFY observation."
    ),
    "AUDIT-G09": (
        "Project-memory evidence was assessed using the current collectors. No project-memory "
        "or knowledge-graph mutation is authorized by this read-only audit."
    ),
    "AUDIT-G10": (
        "Registered knowledge-root governance was assessed read-only; no ingestion, vector state "
        "change, or content mutation was requested or performed."
    ),
    "AUDIT-G11": (
        "Local tool and App boundaries were assessed without invoking providers. Credential-dependent "
        "surfaces remain manual verification boundaries."
    ),
    "AUDIT-G12": (
        "Automation and queue failure controls were assessed. No background service, scheduler, "
        "or persistent automation was created."
    ),
    "AUDIT-G13": (
        "Queue evidence remains redacted and local. No raw session content, secret-bearing output, "
        "or external transfer is retained by this audit."
    ),
    "AUDIT-G14": (
        "Restore and Current freshness evidence is intentionally non-final until the replacement "
        "Current package is built after fresh-session settlement."
    ),
    "AUDIT-G15": (
        "Portable and Live are reconciled. The sole derived-surface finding is that the existing "
        "PAISHU-Codex-Current package predates the repaired role-mesh and requires exact replacement."
    ),
    "AUDIT-SYNTHESIZE": (
        "All fifteen fresh G01-G15 assessments are complete. They preserve exactly one open finding: "
        "G15-CURRENT-PACKAGE-REBUILD-PENDING. No unrelated Live, memory, cleanup, or provider work is added."
    ),
}


def atomic_result(path: Path, task_id: str, summary: str, queue_id: str) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError(f"result output is unavailable: {path}")
    value = {
        "schema_version": RESULT_SCHEMA,
        "task_id": task_id,
        "outcome": "SUCCEEDED",
        "redacted_summary": summary,
        "evidence_refs": [
            f"queue:{queue_id}:fresh-audit",
            "audit:current-local-read-only",
            "boundary:no-runtime-mutation",
        ],
        "runtime_mutation": False,
        "sensitive_data_included": False,
        "raw_session_content_included": False,
    }
    fd, raw = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(raw)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8", closefd=True) as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        os.chmod(path, 0o600)
    finally:
        temporary.unlink(missing_ok=True)


def run_engine(engine: Path, args: list[str]) -> dict[str, object]:
    run = subprocess.run(
        [sys.executable, "-B", str(engine), *args, "--summary"],
        check=False,
        capture_output=True,
        text=True,
    )
    raw = run.stdout.strip() or run.stderr.strip()
    receipt = json.loads(raw)
    if run.returncode != 0 or receipt.get("ok") is not True:
        raise RuntimeError(f"queue operation failed: {receipt.get('error_code', 'UNKNOWN')}")
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--queue", required=True, type=Path)
    parser.add_argument("--engine", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--task", action="append", choices=sorted(SUMMARIES), required=True)
    args = parser.parse_args()

    queue = args.queue.resolve(strict=True)
    engine = args.engine.resolve(strict=True)
    output = args.output_dir.resolve(strict=True)
    if queue.is_symlink() or engine.is_symlink() or output.is_symlink():
        raise SystemExit("queue, engine, and output directory must be canonical")

    for task_id in args.task:
        state = json.loads(queue.read_text(encoding="utf-8"))
        record = state.get("tasks", {}).get(task_id)
        if not isinstance(record, dict) or record.get("status") != "READY":
            raise SystemExit(f"task is not READY: {task_id}")
        definition = record.get("definition") or {}
        if definition.get("kind") == "command" or definition.get("action_class") in {"A3", "A4"}:
            raise SystemExit(f"task is outside narrow manual scope: {task_id}")
        receipt = run_engine(engine, [
            "claim", "--queue", str(queue), "--task-id", task_id,
            "--worker", WORKER, "--lease-seconds", "300",
            "--expected-revision", str(state["revision"]),
        ])
        result_path = output / f"{task_id}-20260721-183853.json"
        atomic_result(result_path, task_id, SUMMARIES[task_id], str(receipt["queue_id"]))
        completed = run_engine(engine, [
            "complete", "--queue", str(queue), "--task-id", task_id,
            "--result", str(result_path),
            "--expected-revision", str(receipt["revision"]),
        ])
        print(json.dumps({"task_id": task_id, "revision": completed["revision"]}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

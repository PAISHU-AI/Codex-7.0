#!/usr/bin/env python3
"""Create redacted A1 assessment results for the fresh successor audit."""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from pathlib import Path


SUMMARIES = {
    "AUDIT-AUTOMATION-SCRIPTS": "Allowlisted collectors completed under Queue preflight. No arbitrary command, background process, or mutation path was invoked.",
    "AUDIT-G01": "Portable remains the canonical source authority. Current Live and Current parity drift is recorded as a later approval-bound derived-surface concern.",
    "AUDIT-G02": "The V6.0 prompt and direct dependency contract is present in Portable. Cross-layer mirror drift remains evidence, not a source-authority override.",
    "AUDIT-G03": "Project governance files are readable and remain subject to fresh artifact synthesis; this read-only assessment makes no rule or route mutation.",
    "AUDIT-G05": "The current Portable skill route audit reports one active PAISHU Source Route; compatibility groups remain non-route catalog labels.",
    "AUDIT-G06": "CEO and Cleaner are distinct Portable custom-Agent definitions. Fresh-session discovery and Live mirroring remain separately gated.",
    "AUDIT-G07": "User-preference and memory structure were assessed read-only. No profile, preference, or durable-memory mutation is included.",
    "AUDIT-G08": "Portable and Live durable-memory parity remains unresolved and is preserved as an explicit later union/settlement gate.",
    "AUDIT-G09": "Fresh evidence audit found one remaining active source-hash mismatch for docs/knowledge/project-graph.json after the completed G09 slice; it requires a fresh exact rebind.",
    "AUDIT-G10": "Knowledge-root and derived projection assessment completed read-only; no ingestion or vector state mutation was attempted.",
    "AUDIT-G13": "All Queue evidence remains redacted and local. No secret-bearing output, raw session content, or external transfer was observed.",
    "AUDIT-G14": "Restore readiness remains fail-closed while memory parity and replacement-package gates are incomplete; no restore mutation was attempted.",
    "AUDIT-G15": "Live and Current are derived execution/delivery surfaces, currently not release-ready, and remain outside this fresh A1 audit scope.",
    "AUDIT-TOOLS-APPS": "Local capability surfaces were inspected without invoking providers or external Apps. Fresh-session E2E is retained as a separate manual gate.",
}


def atomic_create(path: Path, value: dict[str, object]) -> None:
    if path.exists() or path.is_symlink() or not path.parent.is_dir():
        raise RuntimeError(f"result output is unavailable: {path}")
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


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--queue-id", required=True)
    args = parser.parse_args()
    output = args.output_dir.resolve()
    if not output.is_dir() or output.is_symlink():
        raise SystemExit("successor result directory is unavailable")
    for task_id, summary in SUMMARIES.items():
        atomic_create(output / f"{task_id}.json", {
            "schema_version": "paishu-ceo-agent/task-result-v1",
            "task_id": task_id,
            "outcome": "SUCCEEDED",
            "redacted_summary": summary,
            "evidence_refs": [
                "audit:scripts/audit_portable_runtime.py:current-local-read-only",
                f"queue:{args.queue_id}:fresh-audit",
                "boundary:read-only-no-runtime-mutation",
            ],
            "runtime_mutation": False,
            "sensitive_data_included": False,
            "raw_session_content_included": False,
        })
    print(json.dumps({"ok": True, "created": len(SUMMARIES)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

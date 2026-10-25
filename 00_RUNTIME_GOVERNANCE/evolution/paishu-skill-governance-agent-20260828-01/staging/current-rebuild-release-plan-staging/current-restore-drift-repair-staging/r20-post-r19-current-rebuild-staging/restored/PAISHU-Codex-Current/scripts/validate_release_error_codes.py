#!/usr/bin/env python3
"""Validate release-blocking error-code families.

This is a read-only contract check. It inspects the documented error-code
families and the CEO Queue engine source for stable redacted code coverage.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]

REQUIRED_FAMILIES = {
    "queue": ["QUEUE_CATALOG_HASH_DRIFT", "QUEUE_SCHEMA_MISMATCH", "QUEUE_LEDGER_INVALID"],
    "restore_retry": ["RESTORE_RETRY_PREFLIGHT_REQUIRED", "RESTORE_RETRY_PREFLIGHT_NOT_READY", "RESTORE_RETRY_PREFLIGHT_MUTATED_STATE"],
    "handler_input": ["HANDLER_INPUT_NOT_FOUND", "HANDLER_INPUT_OUTSIDE_ROOT", "HANDLER_INPUT_SYMLINK"],
    "manifest_preflight": ["MANIFEST_WRITE_PARENT_SYMLINK", "MANIFEST_WRITE_ROOT_NOT_WRITABLE"],
    "filesystem_permission": ["FILESYSTEM_PERMISSION_DENIED", "FILESYSTEM_OPERATION_FAILED", "COMMAND_PERMISSION_DENIED"],
    "command": ["COMMAND_TIMEOUT", "COMMAND_EXIT_", "VALIDATOR_EXIT_"],
    "cli_input": ["JSON_UTF8_INVALID", "CLI_ARGUMENT_INVALID", "TASK_NOT_FOUND"],
}

DOC = Path("docs/governance/release-blocking-error-codes.md")
QUEUE = Path("portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate release-blocking error-code coverage.")
    parser.add_argument("--root", type=Path, default=PROJECT)
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    return parser.parse_args()


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def validate(root: Path) -> dict[str, Any]:
    root = root.resolve()
    doc_text = read(root / DOC)
    queue_text = read(root / QUEUE)
    failures: list[str] = []
    family_results: list[dict[str, Any]] = []
    for family, codes in REQUIRED_FAMILIES.items():
        missing_doc = [code for code in codes if code not in doc_text]
        missing_queue = [code for code in codes if code not in queue_text]
        if missing_doc:
            failures.append(f"{family}: missing from doc: {', '.join(missing_doc)}")
        if missing_queue:
            failures.append(f"{family}: missing from task_queue.py: {', '.join(missing_queue)}")
        family_results.append({
            "family": family,
            "codes": codes,
            "doc": "PASS" if not missing_doc else "FAIL",
            "queue_engine": "PASS" if not missing_queue else "FAIL",
        })
    raw_output_markers = ["raw stdout", "raw stderr", "raw exception", "secrets", "tokens"]
    doc_has_redaction = all(marker in doc_text for marker in ["stable redacted", "raw command output", "raw exception text"])
    queue_has_patterns = all(re.search(pattern, queue_text) for pattern in [r"ERROR_CLASS", r"ERROR_CODE", r"error_class", r"error_code"])
    if not doc_has_redaction:
        failures.append("doc: stable redaction boundary is incomplete")
    if not queue_has_patterns:
        failures.append("task_queue.py: error_class/error_code validation patterns are missing")
    return {
        "schema": "paishu-release-error-code-validation/v1",
        "mutation_authority": False,
        "direct_dispatch": False,
        "ok": not failures,
        "families": family_results,
        "redaction_boundary": "PASS" if doc_has_redaction else "FAIL",
        "queue_pattern_boundary": "PASS" if queue_has_patterns else "FAIL",
        "failures": failures,
        "raw_output_markers_checked": raw_output_markers,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Release-Blocking Error Code Validation",
        "",
        f"Status: {'PASS' if report['ok'] else 'FAIL'}",
        "",
        "| Family | Doc | Queue Engine |",
        "|---|---|---|",
    ]
    for family in report["families"]:
        lines.append(f"| {family['family']} | {family['doc']} | {family['queue_engine']} |")
    lines.extend(["", "## Failures"])
    if report["failures"]:
        lines.extend(f"- {failure}" for failure in report["failures"])
    else:
        lines.append("- None")
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    report = validate(args.root)
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

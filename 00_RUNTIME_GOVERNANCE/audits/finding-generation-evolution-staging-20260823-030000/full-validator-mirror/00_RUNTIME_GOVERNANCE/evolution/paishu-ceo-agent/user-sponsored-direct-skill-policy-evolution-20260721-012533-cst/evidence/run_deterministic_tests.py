#!/usr/bin/env python3
"""Run candidate tests without persisting raw command output."""

from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
TRANSACTION = HERE.parent
WORKSPACE = TRANSACTION.parents[3]
CANDIDATE_AGENTS = TRANSACTION / "candidate/staging-tree/portable-runtime/.codex/agents"
CANDIDATE = CANDIDATE_AGENTS / "paishu-ceo-agent"
CANONICAL_AGENTS = WORKSPACE / "portable-runtime/.codex/agents"
CANONICAL = CANONICAL_AGENTS / "paishu-ceo-agent"


def sha_bytes(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def run(command: list[str], cwd: Path) -> dict[str, Any]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    completed = subprocess.run(
        command,
        cwd=cwd,
        env=env,
        capture_output=True,
        timeout=180,
        check=False,
    )
    combined = completed.stdout + completed.stderr
    match = re.search(rb"Ran ([0-9]+) tests? in", combined)
    return {
        "command_id": Path(command[0]).name + ":" + ":".join(command[1:4]),
        "return_code": completed.returncode,
        "stdout_sha256": sha_bytes(completed.stdout),
        "stdout_bytes": len(completed.stdout),
        "stderr_sha256": sha_bytes(completed.stderr),
        "stderr_bytes": len(completed.stderr),
        "test_count": int(match.group(1)) if match else None,
        "pass": completed.returncode == 0,
    }


def source_function(path: Path, name: str) -> str:
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            return ast.dump(node, annotate_fields=True, include_attributes=False)
    raise RuntimeError(f"missing function: {name}")


def relative_hashes(toml: Path, resource: Path) -> dict[str, str]:
    result = {toml.name: sha_file(toml)}
    for path in sorted(resource.rglob("*")):
        if path.is_file() and not path.is_symlink():
            result[f"{resource.name}/{path.relative_to(resource).as_posix()}"] = sha_file(path)
    return result


def bytecode_hashes(resource: Path) -> dict[str, str]:
    return {
        path.relative_to(resource).as_posix(): sha_file(path)
        for path in sorted(resource.rglob("*.pyc"))
        if path.is_file() and not path.is_symlink()
    }


def main() -> int:
    canonical_hashes = relative_hashes(CANONICAL_AGENTS / "paishu-ceo-agent.toml", CANONICAL)
    candidate_hashes = relative_hashes(CANDIDATE_AGENTS / "paishu-ceo-agent.toml", CANDIDATE)
    all_paths = sorted(set(canonical_hashes) | set(candidate_hashes))
    changed = [path for path in all_paths if canonical_hashes.get(path) != candidate_hashes.get(path)]
    allowed = sorted([
        "paishu-ceo-agent.toml",
        "paishu-ceo-agent/AGENT_RUNTIME.md",
        "paishu-ceo-agent/contracts/single-entry-contract.md",
        "paishu-ceo-agent/contracts/skill-evolution-contract.md",
        "paishu-ceo-agent/scripts/repetition_store.py",
    ])

    canonical_auto = source_function(CANONICAL / "scripts/repetition_store.py", "candidates")
    candidate_auto = source_function(CANDIDATE / "scripts/repetition_store.py", "candidates")
    automatic_function_unchanged = canonical_auto == candidate_auto

    tests = run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", str(CANDIDATE / "tests"), "-p", "test_*.py"],
        CANDIDATE,
    )
    capability = run(
        [
            sys.executable,
            "-B",
            str(CANDIDATE / "scripts/validate_internal_capabilities.py"),
            "--registry",
            str(CANDIDATE / "contracts/internal-capability-registry.json"),
            "--catalog",
            str(CANDIDATE / "contracts/executable-task-catalog.json"),
            "--project-root",
            str(WORKSPACE.resolve()),
        ],
        WORKSPACE,
    )
    canonical_bytecode = bytecode_hashes(CANONICAL)
    candidate_bytecode = bytecode_hashes(CANDIDATE)
    bytecode_unchanged = candidate_bytecode == canonical_bytecode
    report = {
        "schema": "paishu-ceo-agent/deterministic-test-report-v1",
        "transaction_id": "0e740c82-e14e-428d-8a7b-a3ba88c470f9",
        "run_id": "646f5583-8794-41c2-a368-f43129fc1962",
        "candidate_changed_files": changed,
        "candidate_change_allowlist": allowed,
        "candidate_change_allowlist_exact": changed == allowed,
        "automatic_candidates_function_unchanged": automatic_function_unchanged,
        "automatic_minimum_occurrences": 3,
        "automatic_minimum_independent_run_ids": 2,
        "unit_tests": tests,
        "capability_validator": capability,
        "canonical_preexisting_bytecode": canonical_bytecode,
        "candidate_bytecode": candidate_bytecode,
        "bytecode_side_effect_free": bytecode_unchanged,
    }
    report["status"] = "pass" if all([
        report["candidate_change_allowlist_exact"],
        automatic_function_unchanged,
        tests["pass"],
        capability["pass"],
        bytecode_unchanged,
    ]) else "reject"
    output = HERE / "deterministic-test-report.json"
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "report_sha256": sha_file(output)}, sort_keys=True))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())

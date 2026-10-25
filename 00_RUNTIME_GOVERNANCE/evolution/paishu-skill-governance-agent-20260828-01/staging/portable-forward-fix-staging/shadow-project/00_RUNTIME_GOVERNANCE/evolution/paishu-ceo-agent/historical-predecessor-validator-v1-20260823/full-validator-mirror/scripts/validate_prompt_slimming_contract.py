#!/usr/bin/env python3
"""Validate the PAISHU prompt-slimming contract.

This read-only validator checks that the active prompt pair is contract-driven,
prompt sizes stay inside declared budgets, and machine-checkable facts have
contract/validator owners.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]
CONTRACT = Path("00_RUNTIME_GOVERNANCE/state/prompt-slimming-contract.json")
RUNTIME_VERSION = Path("00_RUNTIME_GOVERNANCE/state/runtime-version.json")
PROMPT_ROOT = Path("skill_system/codex-v5")
AGENTS = Path("AGENTS.md")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate prompt-slimming contract.")
    parser.add_argument("--root", type=Path, default=PROJECT)
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    return parser.parse_args()


def read_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return {}
    return payload if isinstance(payload, dict) else {}


def line_count(path: Path) -> int | None:
    try:
        return len(path.read_text(encoding="utf-8").splitlines())
    except (OSError, UnicodeDecodeError):
        return None


def validate(root: Path) -> dict[str, Any]:
    root = root.resolve()
    contract = read_json(root / CONTRACT)
    runtime_version = read_json(root / RUNTIME_VERSION)
    failures: list[str] = []
    if contract.get("schema") != "paishu-prompt-slimming-contract/v1":
        failures.append("contract schema mismatch")
    if contract.get("mutation_authority") is not False or contract.get("direct_dispatch") is not False:
        failures.append("contract must declare mutation_authority=false and direct_dispatch=false")
    active = runtime_version.get("active_prompt_files")
    if not isinstance(active, dict):
        failures.append("runtime-version active_prompt_files missing")
        active = {}
    max_lines = contract.get("max_lines")
    if not isinstance(max_lines, dict):
        failures.append("contract max_lines missing")
        max_lines = {}
    prompt_checks = []
    for key, budget_key in [("runtime", "runtime_prompt"), ("full", "full_prompt")]:
        filename = active.get(key)
        path = root / PROMPT_ROOT / str(filename)
        lines = line_count(path)
        limit = max_lines.get(budget_key)
        status = "PASS" if isinstance(lines, int) and isinstance(limit, int) and lines <= limit else "FAIL"
        if status != "PASS":
            failures.append(f"{budget_key}: lines={lines} limit={limit}")
        prompt_checks.append({"name": budget_key, "path": str(PROMPT_ROOT / str(filename)), "lines": lines, "limit": limit, "status": status})
    agents_lines = line_count(root / AGENTS)
    agents_limit = max_lines.get("project_agents")
    agents_status = "PASS" if isinstance(agents_lines, int) and isinstance(agents_limit, int) and agents_lines <= agents_limit else "FAIL"
    if agents_status != "PASS":
        failures.append(f"project_agents: lines={agents_lines} limit={agents_limit}")
    prompt_checks.append({"name": "project_agents", "path": str(AGENTS), "lines": agents_lines, "limit": agents_limit, "status": agents_status})
    required_contracts = contract.get("required_contracts", [])
    required_validators = contract.get("required_validators", [])
    if not isinstance(required_contracts, list) or not all(isinstance(item, str) for item in required_contracts):
        failures.append("required_contracts must be a list of paths")
        required_contracts = []
    if not isinstance(required_validators, list) or not all(isinstance(item, str) for item in required_validators):
        failures.append("required_validators must be a list of paths")
        required_validators = []
    missing_contracts = [item for item in required_contracts if not (root / item).exists()]
    missing_validators = [item for item in required_validators if not (root / item).is_file()]
    failures.extend(f"missing contract: {item}" for item in missing_contracts)
    failures.extend(f"missing validator: {item}" for item in missing_validators)
    return {
        "schema": "paishu-prompt-slimming-validation/v1",
        "mutation_authority": False,
        "direct_dispatch": False,
        "ok": not failures,
        "contract": str(CONTRACT),
        "prompt_checks": prompt_checks,
        "required_contract_count": len(required_contracts),
        "required_validator_count": len(required_validators),
        "missing_contracts": missing_contracts,
        "missing_validators": missing_validators,
        "failures": failures,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Prompt Slimming Contract Validation",
        "",
        f"Status: {'PASS' if report['ok'] else 'FAIL'}",
        "",
        "| Prompt | Lines | Limit | Status |",
        "|---|---:|---:|---|",
    ]
    for check in report["prompt_checks"]:
        lines.append(f"| {check['name']} | {check['lines']} | {check['limit']} | {check['status']} |")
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

#!/usr/bin/env python3
"""Validate the PAISHU Forward Deployed Engineer personal Custom Agent."""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]
CODEX_HOME = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).expanduser()
AGENT_NAME = "paishu-fde-agent"
PORTABLE_AGENTS = PROJECT / "portable-runtime/.codex/agents"
PORTABLE_TOML = PORTABLE_AGENTS / f"{AGENT_NAME}.toml"
PORTABLE_ROOT = PORTABLE_AGENTS / AGENT_NAME
LIVE_AGENTS = CODEX_HOME / "agents"
LIVE_TOML = LIVE_AGENTS / f"{AGENT_NAME}.toml"
LIVE_ROOT = LIVE_AGENTS / AGENT_NAME

REQUIRED_FILES = {
    "AGENT_RUNTIME.md",
    "contracts/fde-delivery-contract.md",
    "schemas/engagement-brief-v1.json",
    "schemas/delivery-ledger-v1.json",
    "schemas/productization-candidate-v1.json",
    "schemas/delivery-closeout-v1.json",
    "scripts/intake_policy.py",
    "evals/fde-intake-cases.jsonl",
    "tests/test_agent_definition.py",
    "tests/test_intake_policy.py",
    "tests/test_schema_contracts.py",
}
REQUIRED_MARKERS = (
    "Forward Deployed Engineer",
    "not a Skill",
    "not a thirteenth Executive Owner",
    "Version 1 creates no FDE_SCOPE_V1",
    "paishu-cto-agent",
    "FIELD_DISCOVERY",
    "MVP_SLICE",
    "PRODUCTIZATION_REVIEW",
    "E0",
    "E1",
    "E2",
    "E3",
    "engagement-brief-v1",
    "delivery-ledger-v1",
    "productization-candidate-v1",
    "delivery-closeout-v1",
    "mutation_authority=false",
    "skill_dispatch_authority=false",
    "product_promotion_authority=false",
)
FORBIDDEN_TOML_FIELDS = ("model", "model_reasoning_effort", "skills", "mcp_servers")


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=PROJECT,
        text=True,
        capture_output=True,
        check=False,
        timeout=180,
    )


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def tree_snapshot(root: Path) -> dict[str, str]:
    if not root.is_dir():
        return {}
    return {
        path.relative_to(root).as_posix(): sha256(path)
        for path in sorted(root.rglob("*"))
        if path.is_file()
        and "__pycache__" not in path.parts
        and path.suffix not in {".pyc", ".pyo"}
    }


def validate_toml(errors: list[str]) -> dict[str, Any]:
    if not PORTABLE_TOML.is_file():
        errors.append("portable-agent-toml-missing")
        return {}
    try:
        config = tomllib.loads(PORTABLE_TOML.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        errors.append(f"portable-agent-toml-invalid:{exc}")
        return {}

    if config.get("name") != AGENT_NAME:
        errors.append("agent-name-mismatch")
    for key in ("description", "developer_instructions"):
        if not isinstance(config.get(key), str) or not config[key].strip():
            errors.append(f"toml-field-invalid:{key}")
    if config.get("sandbox_mode") != "read-only":
        errors.append("sandbox-must-default-read-only")
    if config.get("approval_policy") != "on-request":
        errors.append("approval-policy-must-be-on-request")
    if config.get("approvals_reviewer") != "user":
        errors.append("approvals-reviewer-must-be-user")
    for field in FORBIDDEN_TOML_FIELDS:
        if field in config:
            errors.append(f"forced-runtime-field-forbidden:{field}")

    agents = config.get("agents")
    if not isinstance(agents, dict):
        errors.append("agents-table-missing")
    else:
        max_threads = agents.get("max_threads")
        runtime = agents.get("job_max_runtime_seconds")
        if not isinstance(max_threads, int) or not 1 <= max_threads <= 3:
            errors.append("max-threads-must-be-1-to-3")
        if agents.get("max_depth") != 1:
            errors.append("max-depth-must-equal-one")
        if not isinstance(runtime, int) or not 1 <= runtime <= 900:
            errors.append("job-runtime-must-be-bounded")
    return config


def validate_resources(errors: list[str]) -> None:
    if not PORTABLE_ROOT.is_dir():
        errors.append("portable-agent-root-missing")
        return
    present = {
        path.relative_to(PORTABLE_ROOT).as_posix()
        for path in PORTABLE_ROOT.rglob("*")
        if path.is_file()
    }
    for relative in sorted(REQUIRED_FILES - present):
        errors.append(f"required-resource-missing:{relative}")
    if list(PORTABLE_ROOT.rglob("SKILL.md")):
        errors.append("custom-agent-resource-must-not-contain-skill")
    if (PROJECT / f"portable-runtime/.codex/skills/{AGENT_NAME}").exists():
        errors.append("same-named-codex-skill-forbidden")
    if (PROJECT / f"portable-runtime/.agents/skills/{AGENT_NAME}").exists():
        errors.append("same-named-agent-skill-forbidden")


def validate_markers(errors: list[str]) -> None:
    paths = (
        PORTABLE_TOML,
        PORTABLE_ROOT / "AGENT_RUNTIME.md",
        PORTABLE_ROOT / "contracts/fde-delivery-contract.md",
    )
    combined = "\n".join(
        path.read_text(encoding="utf-8", errors="ignore")
        for path in paths
        if path.is_file()
    )
    for marker in REQUIRED_MARKERS:
        if marker not in combined:
            errors.append(f"agent-marker-missing:{marker}")


def validate_json_schemas(errors: list[str]) -> int:
    count = 0
    for path in sorted((PORTABLE_ROOT / "schemas").glob("*.json")):
        count += 1
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"schema-invalid:{path.name}:{exc}")
            continue
        if payload.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
            errors.append(f"schema-draft-invalid:{path.name}")
        if payload.get("type") != "object":
            errors.append(f"schema-root-type-invalid:{path.name}")
        if payload.get("additionalProperties") is not False:
            errors.append(f"schema-must-close-additional-properties:{path.name}")
        required = payload.get("required")
        properties = payload.get("properties")
        if not isinstance(required, list) or "schema_version" not in required:
            errors.append(f"schema-version-required-missing:{path.name}")
        if not isinstance(properties, dict) or "schema_version" not in properties:
            errors.append(f"schema-version-property-missing:{path.name}")
    if count != 4:
        errors.append(f"schema-count-mismatch:{count}")
    return count


def count_unit_tests(errors: list[str]) -> int:
    count = 0
    for path in sorted((PORTABLE_ROOT / "tests").glob("test_*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (OSError, SyntaxError) as exc:
            errors.append(f"test-source-invalid:{path.name}:{exc}")
            continue
        count += sum(
            1
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            and node.name.startswith("test_")
        )
    return count


def validate_policy_and_tests(errors: list[str]) -> tuple[dict[str, Any], int, int, int]:
    eval_path = PORTABLE_ROOT / "evals/fde-intake-cases.jsonl"
    eval_cases: list[dict[str, Any]] = []
    if eval_path.is_file():
        try:
            eval_cases = [
                json.loads(line)
                for line in eval_path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"eval-cases-invalid:{exc}")
    eval_count = len(eval_cases)
    negative_count = sum(
        1
        for case in eval_cases
        if case.get("must_accept") is False or case.get("expect_error") is True
    )
    if eval_count < 12:
        errors.append(f"eval-case-count-too-low:{eval_count}")
    if negative_count < 6:
        errors.append(f"negative-eval-count-too-low:{negative_count}")

    eval_result = run(
        [
            sys.executable,
            "-B",
            str(PORTABLE_ROOT / "scripts/intake_policy.py"),
            "--eval-cases",
            str(eval_path),
        ]
    )
    test_result = run(
        [
            sys.executable,
            "-B",
            "-m",
            "unittest",
            "discover",
            "-s",
            str(PORTABLE_ROOT / "tests"),
            "-p",
            "test_*.py",
        ]
    )
    if eval_result.returncode != 0:
        errors.append("intake-eval-failed")
    if test_result.returncode != 0:
        errors.append("unit-tests-failed")
    unit_count = count_unit_tests(errors)
    if unit_count < 10:
        errors.append(f"unit-test-count-too-low:{unit_count}")
    commands = {
        "intake_eval_returncode": eval_result.returncode,
        "unit_tests_returncode": test_result.returncode,
    }
    return commands, unit_count, eval_count, negative_count


def validate_live_parity(errors: list[str], portable_only: bool) -> tuple[str, bool]:
    if portable_only:
        return "pending_live_mirror", False
    if not LIVE_TOML.is_file() or not LIVE_ROOT.is_dir():
        errors.append("live-mirror-missing")
        return "missing", False
    if sha256(PORTABLE_TOML) != sha256(LIVE_TOML):
        errors.append("live-agent-toml-differs")
    portable_tree = tree_snapshot(PORTABLE_ROOT)
    live_tree = tree_snapshot(LIVE_ROOT)
    if portable_tree != live_tree:
        errors.append("live-agent-resource-tree-differs")
    parity = not any(error.startswith("live-") for error in errors)
    return "present" if parity else "drift", parity


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--portable-only",
        action="store_true",
        help="Validate the canonical Portable candidate without requiring Live parity.",
    )
    args = parser.parse_args(argv)

    errors: list[str] = []
    validate_toml(errors)
    validate_resources(errors)
    validate_markers(errors)
    schema_count = validate_json_schemas(errors)
    commands, unit_count, eval_count, negative_count = validate_policy_and_tests(errors)
    live_status, live_parity = validate_live_parity(errors, args.portable_only)

    output = {
        "ok": not errors,
        "agent": AGENT_NAME,
        "carrier": "personal_custom_agent",
        "explicit_only": True,
        "primary_owner": "paishu-cto-agent",
        "portable_root": str(PORTABLE_ROOT),
        "portable_toml": str(PORTABLE_TOML),
        "portable_only": args.portable_only,
        "live_status": live_status,
        "live_parity": live_parity,
        "schema_count": schema_count,
        "unit_test_count": unit_count,
        "eval_case_count": eval_count,
        "negative_eval_count": negative_count,
        "command_results": commands,
        "errors": errors,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Validate the PAISHU Content Design personal Custom Agent candidate."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tomllib
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
HOME = Path.home()
AGENT_NAME = "paishu-content-design-agent"
PORTABLE_AGENTS = PROJECT / "portable-runtime/.codex/agents"
PORTABLE_TOML = PORTABLE_AGENTS / f"{AGENT_NAME}.toml"
PORTABLE_ROOT = PORTABLE_AGENTS / AGENT_NAME
LIVE_TOML = HOME / ".codex/agents" / f"{AGENT_NAME}.toml"
LIVE_ROOT = HOME / ".codex/agents" / AGENT_NAME

REQUIRED_FILES = {
    "AGENT_RUNTIME.md",
    "contracts/content-design-control-plane.md",
    "contracts/bplus-closed-loop-contract.md",
    "schemas/content-brief-v1.json",
    "schemas/knowledge-gate-receipt-v1.json",
    "schemas/owner-handoff-v1.json",
    "schemas/artifact-manifest-v1.json",
    "schemas/qa-evidence-v1.json",
    "schemas/delivery-package-v1.json",
    "scripts/routing_policy.py",
    "evals/content-design-routing-cases.jsonl",
    "tests/test_agent_definition.py",
    "tests/test_routing_policy.py",
    "tests/test_schema_contracts.py",
}
MARKERS = (
    "content-production control plane",
    "not a Skill",
    "not a second CEO",
    "content-brief-v1",
    "knowledge-gate-receipt-v1",
    "owner-handoff-v1",
    "artifact-manifest-v1",
    "qa-evidence-v1",
    "delivery-package-v1",
    "mutation_authority=false",
    "primary_owner",
    "final_owner",
    "GPT-Image-2-only path",
    "gpt-image-2-visual-engine",
    "WAITING_INPUT",
)


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=PROJECT,
        text=True,
        capture_output=True,
        check=False,
        timeout=180,
    )


def validate_toml(errors: list[str]) -> dict[str, object]:
    if not PORTABLE_TOML.is_file():
        errors.append("portable-agent-toml-missing")
        return {}
    try:
        config = tomllib.loads(PORTABLE_TOML.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        errors.append(f"portable-agent-toml-invalid:{exc}")
        return {}
    for key in ("name", "description", "developer_instructions"):
        if not isinstance(config.get(key), str) or not str(config.get(key)).strip():
            errors.append(f"toml-field-invalid:{key}")
    if config.get("name") != AGENT_NAME:
        errors.append("agent-name-mismatch")
    if config.get("sandbox_mode") != "read-only":
        errors.append("sandbox-must-default-read-only")
    if config.get("approval_policy") != "on-request":
        errors.append("approval-policy-must-be-on-request")
    if config.get("approvals_reviewer") != "user":
        errors.append("approvals-reviewer-must-be-user")
    for forbidden in ("model", "model_reasoning_effort", "skills", "mcp_servers"):
        if forbidden in config:
            errors.append(f"forced-runtime-field-forbidden:{forbidden}")
    agents = config.get("agents")
    if not isinstance(agents, dict):
        errors.append("agents-table-missing")
    else:
        if not isinstance(agents.get("max_threads"), int) or not 1 <= agents["max_threads"] <= 3:
            errors.append("max-threads-must-be-1-to-3")
        if agents.get("max_depth") != 1:
            errors.append("max-depth-must-equal-one")
        if not isinstance(agents.get("job_max_runtime_seconds"), int) or not 1 <= agents["job_max_runtime_seconds"] <= 900:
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
    texts = []
    for path in (
        PORTABLE_TOML,
        PORTABLE_ROOT / "AGENT_RUNTIME.md",
        PORTABLE_ROOT / "contracts/content-design-control-plane.md",
        PORTABLE_ROOT / "contracts/bplus-closed-loop-contract.md",
    ):
        if path.is_file():
            texts.append(path.read_text(encoding="utf-8", errors="ignore"))
    combined = "\n".join(texts)
    for marker in MARKERS:
        if marker not in combined:
            errors.append(f"agent-marker-missing:{marker}")


def validate_json_schemas(errors: list[str]) -> None:
    for path in sorted((PORTABLE_ROOT / "schemas").glob("*.json")):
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


def validate_policy_and_tests(errors: list[str]) -> dict[str, object]:
    result: dict[str, object] = {}
    eval_result = run([
        sys.executable,
        "-B",
        str(PORTABLE_ROOT / "scripts/routing_policy.py"),
        "--eval-cases",
        str(PORTABLE_ROOT / "evals/content-design-routing-cases.jsonl"),
    ])
    result["routing_eval_returncode"] = eval_result.returncode
    if eval_result.returncode != 0:
        errors.append("routing-eval-failed")
    test_result = run([
        sys.executable,
        "-B",
        "-m",
        "unittest",
        "discover",
        "-s",
        str(PORTABLE_ROOT / "tests"),
    ])
    result["unit_tests_returncode"] = test_result.returncode
    if test_result.returncode != 0:
        errors.append("unit-tests-failed")
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--portable-only", action="store_true", help="Do not require Live mirror parity.")
    args = parser.parse_args(argv)

    errors: list[str] = []
    validate_toml(errors)
    validate_resources(errors)
    validate_markers(errors)
    validate_json_schemas(errors)
    command_results = validate_policy_and_tests(errors)

    live_status = "not_checked"
    if args.portable_only:
        live_status = "pending_live_mirror"
    else:
        if not LIVE_TOML.is_file() or not LIVE_ROOT.is_dir():
            errors.append("live-mirror-missing")
            live_status = "missing"
        else:
            live_status = "present"

    output = {
        "ok": not errors,
        "agent": AGENT_NAME,
        "portable_root": str(PORTABLE_ROOT),
        "portable_toml": str(PORTABLE_TOML),
        "portable_only": args.portable_only,
        "live_status": live_status,
        "command_results": command_results,
        "errors": errors,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

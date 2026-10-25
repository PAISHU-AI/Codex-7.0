#!/usr/bin/env python3
"""Validate the PAISHU Cleaner personal Custom Agent and its runtime carrier."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
HOME = Path.home()
AGENT_NAME = "paishu-cleaner-agent"
PORTABLE_AGENTS = PROJECT / "portable-runtime/.codex/agents"
PORTABLE_TOML = PORTABLE_AGENTS / f"{AGENT_NAME}.toml"
PORTABLE_ROOT = PORTABLE_AGENTS / AGENT_NAME
LIVE_AGENTS = HOME / ".codex/agents"
LIVE_TOML = LIVE_AGENTS / f"{AGENT_NAME}.toml"
LIVE_ROOT = LIVE_AGENTS / AGENT_NAME
ROUTING_CORE = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md"
SKILL_ROUTER = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/skill-router-style.md"
RUNTIME_CONTRACT = PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"
RUNTIME_MANIFEST = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/references/runtime-manifest.json"
EVAL_CASES = PORTABLE_ROOT / "evals/cases.json"
ROUTING_POLICY = PORTABLE_ROOT / "scripts/routing_policy.py"
HIGH_RISK_AUDIT = PORTABLE_ROOT / "scripts/high_risk_audit.py"
HIGH_RISK_CONTRACT = PORTABLE_ROOT / "contracts/high-risk-audit-contract.md"
TEST_ROOT = PORTABLE_ROOT / "tests"

REQUIRED_FILES = {
    "AGENT_RUNTIME.md",
    "contracts/cleanup-safety-contract.md",
    "scripts/routing_policy.py",
    "scripts/cleanup_engine.py",
    "scripts/high_risk_audit.py",
    "contracts/high-risk-audit-contract.md",
    "evals/cases.json",
    "tests/test_high_risk_audit.py",
}
EXCLUDED_PARTS = {"__pycache__", ".pytest_cache"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tree_inventory(root: Path) -> dict[str, str]:
    if not root.is_dir():
        return {}
    rows: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if any(part in EXCLUDED_PARTS for part in relative.parts):
            continue
        if path.suffix in EXCLUDED_SUFFIXES:
            continue
        rows[relative.as_posix()] = sha256(path)
    return rows


def parse_test_count(output: str) -> int:
    match = re.search(r"Ran\s+(\d+)\s+tests?", output)
    return int(match.group(1)) if match else 0


def run_command(command: list[str], *, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=cwd,
        text=True,
        capture_output=True,
        check=False,
        timeout=180,
    )


def active_prompt_texts() -> tuple[str, str]:
    try:
        contract = json.loads(RUNTIME_CONTRACT.read_text(encoding="utf-8"))
        active = contract["active_prompt_files"]
    except (OSError, KeyError, json.JSONDecodeError, TypeError):
        return "", ""
    prompt_root = PROJECT / "skill_system/codex"
    runtime = prompt_root / active.get("runtime", "")
    full = prompt_root / active.get("full", "")
    return (
        runtime.read_text(encoding="utf-8") if runtime.is_file() else "",
        full.read_text(encoding="utf-8") if full.is_file() else "",
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--portable-only",
        action="store_true",
        help="Validate the staged Portable definition without requiring Live parity.",
    )
    args = parser.parse_args(argv)

    errors: list[str] = []
    config: dict[str, object] = {}
    if not PORTABLE_TOML.is_file():
        errors.append("portable-agent-toml-missing")
    else:
        try:
            config = tomllib.loads(PORTABLE_TOML.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
            errors.append(f"portable-agent-toml-invalid:{exc}")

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
    agents = config.get("agents", {})
    if not isinstance(agents, dict):
        errors.append("agents-config-invalid")
    else:
        if not isinstance(agents.get("max_threads"), int) or not 1 <= agents.get("max_threads", 0) <= 2:
            errors.append("max-threads-must-be-bounded")
        if agents.get("max_depth") != 1:
            errors.append("max-depth-must-equal-one")
        runtime_seconds = agents.get("job_max_runtime_seconds")
        if not isinstance(runtime_seconds, int) or not 1 <= runtime_seconds <= 900:
            errors.append("job-runtime-must-be-bounded")

    present = {
        path.relative_to(PORTABLE_ROOT).as_posix()
        for path in PORTABLE_ROOT.rglob("*")
        if path.is_file()
    } if PORTABLE_ROOT.is_dir() else set()
    for relative in sorted(REQUIRED_FILES - present):
        errors.append(f"required-resource-missing:{relative}")
    if list(PORTABLE_ROOT.rglob("SKILL.md")):
        errors.append("custom-agent-resource-must-not-contain-skill")
    if (PROJECT / f"portable-runtime/.codex/skills/{AGENT_NAME}").exists():
        errors.append("same-named-codex-skill-forbidden")
    if (PROJECT / f"portable-runtime/.agents/skills/{AGENT_NAME}").exists():
        errors.append("same-named-agent-skill-forbidden")

    combined = "\n".join(
        path.read_text(encoding="utf-8", errors="ignore")
        for path in (
            PORTABLE_TOML,
            PORTABLE_ROOT / "AGENT_RUNTIME.md",
            PORTABLE_ROOT / "contracts/cleanup-safety-contract.md",
            HIGH_RISK_CONTRACT,
        )
        if path.is_file()
    )
    for marker in (
        "CLEANER_SCOPE_V1",
        "paishu-cleaner/scan-report-v2",
        "paishu-cleaner/scan-report-v1",
        "paishu-cleaner/p0-plan-v2",
        "S1_FAST",
        "S2_DEEP",
        "deep_scan_queue",
        "Session ID",
        "Batch ID",
        "Zone ID",
        "SCAN",
        "APPLY_P0",
        "P0",
        "P1",
        "P2",
        "P3",
        "read-only",
        "foreground",
        "plan",
    ):
        if marker not in combined:
            errors.append(f"agent-contract-marker-missing:{marker}")
    for marker in ("not a Skill", "daemon", "approval"):
        if marker.lower() not in combined.lower():
            errors.append(f"agent-safety-marker-missing:{marker}")

    high_risk_text = "\n".join(
        path.read_text(encoding="utf-8", errors="ignore")
        for path in (
            PORTABLE_TOML,
            PORTABLE_ROOT / "AGENT_RUNTIME.md",
            HIGH_RISK_CONTRACT,
            HIGH_RISK_AUDIT,
        )
        if path.is_file()
    )
    for marker in (
        "AUDIT_HIGH_RISK",
        "REVIEW_HIGH_RISK_SELECTION",
        "paishu-cleaner/high-risk-audit-request-v1",
        "paishu-cleaner/high-risk-audit-report-v1",
        "paishu-cleaner/high-risk-selection-plan-v1",
        "paishu-cleaner/high-risk-review-intake-v1",
        "platform_memory",
        "project_memory_evidence_kg",
        "user_preferences_profile_user_skills",
        "live_runtime",
        "current_package_artifacts",
        "governance_mechanism",
        "other_governed_asset",
        "selection_block_zh",
        "【PAISHU 高风险治理资产选择单 v1】",
        "【选择单结束】",
        "运行ID：",
        "计划SHA-256：",
        "复核绑定：",
        "REVIEW-HIGH-RISK:",
        "mutation_authority=false",
    ):
        if marker not in high_risk_text:
            errors.append(f"high-risk-contract-marker-missing:{marker}")
    for marker in (
        "outside P0-P4",
        "review intake",
        "no delete",
        "no move",
        "Live",
        "Current",
    ):
        if marker.lower() not in high_risk_text.lower():
            errors.append(f"high-risk-safety-marker-missing:{marker}")
    if HIGH_RISK_AUDIT.is_file():
        high_risk_source = HIGH_RISK_AUDIT.read_text(encoding="utf-8", errors="ignore")
        for forbidden_call in (
            "os.unlink(",
            "os.remove(",
            "os.rmdir(",
            "os.rename(",
            "os.replace(",
            "shutil.rmtree(",
        ):
            if forbidden_call in high_risk_source:
                errors.append(f"high-risk-mutation-call-forbidden:{forbidden_call}")

    route_text = ROUTING_CORE.read_text(encoding="utf-8") if ROUTING_CORE.is_file() else ""
    skill_router_text = SKILL_ROUTER.read_text(encoding="utf-8") if SKILL_ROUTER.is_file() else ""
    runtime_text, full_text = active_prompt_texts()
    try:
        runtime_manifest = json.loads(RUNTIME_MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        runtime_manifest = {}
    for label, text in (
        ("routing-core", route_text),
        ("runtime-prompt", runtime_text),
        ("full-prompt", full_text),
    ):
        if "CLEANER_SCOPE_V1" not in text:
            errors.append(f"cleaner-routing-marker-missing:{label}")
    if "CLEANER_SCOPE_V1" not in skill_router_text or AGENT_NAME not in skill_router_text:
        errors.append("cleaner-routing-marker-missing:skill-router")
    gate_order = runtime_manifest.get("routing_gate_order")
    gate_entrypoints = runtime_manifest.get("gate_policy_entrypoints")
    expected_cleaner_entrypoint = (
        "portable-runtime/.codex/agents/paishu-cleaner-agent/scripts/routing_policy.py"
    )
    if (
        not isinstance(gate_entrypoints, dict)
        or gate_entrypoints.get("CLEANER_SCOPE_V1") != [expected_cleaner_entrypoint]
    ):
        errors.append("cleaner-runtime-manifest-entrypoint-invalid")
    for marker in (
        "S1_FAST", "S2_DEEP", "deep_scan_queue", "60", "50,000", "300", "250,000",
    ):
        if marker not in combined:
            errors.append(f"cleaner-two-tier-contract-marker-missing:{marker}")
    for marker in (
        "AUDIT_HIGH_RISK",
        "REVIEW_HIGH_RISK_SELECTION",
        "paishu-cleaner/high-risk-audit-report-v1",
        "paishu-cleaner/high-risk-review-intake-v1",
        "【PAISHU 高风险治理资产选择单 v1】",
        "mutation_authority=false",
    ):
        if marker not in high_risk_text:
            errors.append(f"cleaner-high-risk-contract-marker-missing:{marker}")
    if (
        not isinstance(gate_order, list)
        or "CEO_SCOPE_V1" not in gate_order
        or "CLEANER_SCOPE_V1" not in gate_order
        or gate_order.index("CEO_SCOPE_V1") >= gate_order.index("CLEANER_SCOPE_V1")
    ):
        errors.append("cleaner-gate-must-follow-ceo-gate")

    unit_test_count = 0
    test_output = ""
    if TEST_ROOT.is_dir():
        test_result = run_command(
            [
                sys.executable,
                "-B",
                "-m",
                "unittest",
                "discover",
                "-s",
                str(TEST_ROOT),
                "-p",
                "test_*.py",
                "-v",
            ],
            cwd=PORTABLE_ROOT,
        )
        test_output = test_result.stdout + test_result.stderr
        unit_test_count = parse_test_count(test_output)
        if test_result.returncode != 0:
            errors.append("cleaner-unit-tests-failed")
        if unit_test_count < 1:
            errors.append("cleaner-unit-tests-not-discovered")
    else:
        errors.append("cleaner-test-root-missing")

    eval_case_count = 0
    negative_eval_count = 0
    eval_output: dict[str, object] = {}
    if EVAL_CASES.is_file():
        try:
            eval_payload = json.loads(EVAL_CASES.read_text(encoding="utf-8"))
            cases = eval_payload.get("cases", eval_payload) if isinstance(eval_payload, dict) else eval_payload
            if not isinstance(cases, list):
                raise ValueError("eval cases root must be a list or contain cases")
            eval_case_count = len(cases)
            negative_eval_count = sum(case.get("must_route") is False for case in cases if isinstance(case, dict))
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            errors.append(f"cleaner-eval-cases-invalid:{exc}")
        if ROUTING_POLICY.is_file():
            eval_result = run_command(
                [sys.executable, "-B", str(ROUTING_POLICY), "--eval-cases", str(EVAL_CASES)],
                cwd=PORTABLE_ROOT,
            )
            try:
                eval_output = json.loads(eval_result.stdout)
            except json.JSONDecodeError:
                eval_output = {}
            if eval_result.returncode != 0 or eval_output.get("ok") is not True:
                errors.append("cleaner-routing-evals-failed")
    else:
        errors.append("cleaner-eval-cases-missing")

    two_tier_checks_ok = True
    if ROUTING_POLICY.is_file():
        ordinary_signals = {
            "schema_version": "CLEANER_SCOPE_V1",
            "intent": "cleanup_scan",
            "explicit_agent_request": False,
            "target_roots": [str(PROJECT)],
        }
        ordinary_default = run_command(
            [
                sys.executable,
                "-B",
                str(ROUTING_POLICY),
                "--signals",
                json.dumps(ordinary_signals, ensure_ascii=False),
            ],
            cwd=PORTABLE_ROOT,
        )
        try:
            ordinary_default_payload = json.loads(ordinary_default.stdout)
        except json.JSONDecodeError:
            ordinary_default_payload = {}
        if (
            ordinary_default.returncode != 0
            or ordinary_default_payload.get("delegate") is not True
            or ordinary_default_payload.get("mode") != "SCAN"
            or ordinary_default_payload.get("scan_tier") != "S1_FAST"
            or ordinary_default_payload.get("safety_disposition")
            != "fast_read_only_scan"
        ):
            errors.append("ordinary-cleanup-must-default-to-s1-fast")
            two_tier_checks_ok = False

        explicit_deep = run_command(
            [
                sys.executable,
                "-B",
                str(ROUTING_POLICY),
                "--signals",
                json.dumps(
                    {**ordinary_signals, "deep_scan_requested": True},
                    ensure_ascii=False,
                ),
            ],
            cwd=PORTABLE_ROOT,
        )
        try:
            explicit_deep_payload = json.loads(explicit_deep.stdout)
        except json.JSONDecodeError:
            explicit_deep_payload = {}
        if (
            explicit_deep.returncode != 0
            or explicit_deep_payload.get("delegate") is not True
            or explicit_deep_payload.get("scan_tier") != "S2_DEEP"
            or explicit_deep_payload.get("safety_disposition")
            != "deep_batched_read_only_scan"
        ):
            errors.append("explicit-deep-cleanup-must-route-to-s2-deep")
            two_tier_checks_ok = False

        unconfirmed_deep = run_command(
            [
                sys.executable,
                "-B",
                str(ROUTING_POLICY),
                "--signals",
                json.dumps(
                    {**ordinary_signals, "scan_tier": "S2_DEEP"},
                    ensure_ascii=False,
                ),
            ],
            cwd=PORTABLE_ROOT,
        )
        try:
            unconfirmed_deep_payload = json.loads(unconfirmed_deep.stdout)
        except json.JSONDecodeError:
            unconfirmed_deep_payload = {}
        if (
            unconfirmed_deep.returncode != 0
            or unconfirmed_deep_payload.get("delegate") is not False
            or unconfirmed_deep_payload.get("scope")
            != "DEEP_SCAN_CONFIRMATION_REQUIRED"
            or unconfirmed_deep_payload.get("safety_disposition")
            != "ask_for_confirmation"
        ):
            errors.append("s2-deep-without-explicit-intent-must-not-route")
            two_tier_checks_ok = False

        governed_signals = {
            "schema_version": "CLEANER_SCOPE_V1",
            "intent": "governed_asset_audit",
            "explicit_agent_request": False,
            "target_roots": [str(PROJECT)],
        }
        default_high_risk = run_command(
            [
                sys.executable,
                "-B",
                str(ROUTING_POLICY),
                "--signals",
                json.dumps(governed_signals, ensure_ascii=False),
            ],
            cwd=PORTABLE_ROOT,
        )
        try:
            default_high_risk_payload = json.loads(default_high_risk.stdout)
        except json.JSONDecodeError:
            default_high_risk_payload = {}
        if (
            default_high_risk.returncode != 0
            or default_high_risk_payload.get("delegate") is not True
            or default_high_risk_payload.get("mode") != "AUDIT_HIGH_RISK"
            or default_high_risk_payload.get("safety_disposition")
            != "metadata_only_high_risk_audit"
        ):
            errors.append("governed-asset-audit-must-default-to-high-risk-mode")

        for ordinary_mode in ("APPLY_P0", "APPLY_P1", "REVIEW_P2"):
            incompatible = run_command(
                [
                    sys.executable,
                    "-B",
                    str(ROUTING_POLICY),
                    "--signals",
                    json.dumps(
                        {**governed_signals, "requested_mode": ordinary_mode},
                        ensure_ascii=False,
                    ),
                ],
                cwd=PORTABLE_ROOT,
            )
            try:
                incompatible_payload = json.loads(incompatible.stdout)
            except json.JSONDecodeError:
                incompatible_payload = {}
            if (
                incompatible.returncode == 0
                and incompatible_payload.get("delegate") is True
                and incompatible_payload.get("mode") == ordinary_mode
            ):
                errors.append(
                    f"governed-asset-audit-ordinary-mode-forbidden:{ordinary_mode}"
                )

    live_parity: bool | str
    if args.portable_only:
        live_parity = "not_checked"
    else:
        if not LIVE_TOML.is_file() or not LIVE_ROOT.is_dir():
            live_parity = False
            errors.append("live-cleaner-agent-missing")
        else:
            live_parity = (
                sha256(PORTABLE_TOML) == sha256(LIVE_TOML)
                and tree_inventory(PORTABLE_ROOT) == tree_inventory(LIVE_ROOT)
            )
            if live_parity is not True:
                errors.append("cleaner-portable-live-parity-failed")

    result = {
        "ok": not errors,
        "agent": AGENT_NAME,
        "carrier": "personal-custom-agent",
        "portable_root": str(PORTABLE_ROOT),
        "live_root": str(LIVE_ROOT),
        "live_parity": live_parity,
        "resource_file_count": len(tree_inventory(PORTABLE_ROOT)),
        "unit_test_count": unit_test_count,
        "eval_case_count": eval_case_count,
        "negative_eval_count": negative_eval_count,
        "two_tier_scan_contract": two_tier_checks_ok
        and not any(
            error.startswith("cleaner-two-tier-routing-marker-missing")
            for error in errors
        ),
        "high_risk_review_only": not any(
            error.startswith("high-risk-")
            or error.startswith("cleaner-high-risk-routing-marker-missing")
            for error in errors
        ),
        "errors": errors,
        "test_output_tail": test_output.splitlines()[-20:] if errors and test_output else [],
        "eval_failures": eval_output.get("failures", []) if isinstance(eval_output, dict) else [],
        "fresh_session_discovery": "manual_check",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

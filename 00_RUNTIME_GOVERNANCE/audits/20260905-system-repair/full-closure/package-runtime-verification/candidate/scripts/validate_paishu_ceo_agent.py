#!/usr/bin/env python3
"""Validate the PAISHU CEO custom Agent and its governance boundary.

The default mode is a release gate: the canonical Portable definition and the
personal Live definition must both exist and be byte-identical, while the
superseded Skill carrier must be absent from both runtimes.  Migration tooling
may use ``--portable-only`` and ``--allow-legacy-skill`` explicitly while the
replacement is staged, but the default remains strict.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]
AGENT_NAME = "paishu-ceo-agent"
PORTABLE_CODEX_HOME = PROJECT / "portable-runtime/.codex"
PORTABLE_AGENTS = PORTABLE_CODEX_HOME / "agents"
PORTABLE_CONFIG = PORTABLE_AGENTS / f"{AGENT_NAME}.toml"
AGENT_RESOURCES = PORTABLE_AGENTS / AGENT_NAME
LIVE_CODEX_HOME = Path(
    os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))
).expanduser()
LIVE_CONFIG = LIVE_CODEX_HOME / "agents" / f"{AGENT_NAME}.toml"
RUNTIME_PRESERVATION_CONTRACT = (
    PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-preservation-contract.json"
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


LEGACY_SKILLS = (
    PORTABLE_CODEX_HOME / "skills" / AGENT_NAME,
    LIVE_CODEX_HOME / "skills" / AGENT_NAME,
)

REQUIRED_RESOURCE_FILES = (
    "AGENT_RUNTIME.md",
    "LICENSE",
    "contracts/control-plane-contract.md",
    "contracts/single-entry-contract.md",
    "contracts/internal-capability-registry.json",
    "contracts/runtime-asset-governance-contract.md",
    "contracts/owner-environment-capsule.md",
    "contracts/g01-g15-audit.md",
    "contracts/skill-evolution-contract.md",
    "contracts/agent-self-evolution-contract.md",
    "contracts/authority-hierarchy-contract.md",
    "contracts/authority-hierarchy-registry.json",
    "contracts/durable-memory-union.md",
    "contracts/governance-master-contract.md",
    "contracts/status-audit-remediate-queue.md",
    "contracts/executable-task-catalog.json",
    "contracts/source-attribution.md",
    "scripts/validate_ceo_run.py",
    "scripts/validate_internal_capabilities.py",
    "scripts/skill_factory.py",
    "scripts/task_queue.py",
    "scripts/export_visible_threads.py",
    "scripts/repetition_store.py",
    "scripts/routing_policy.py",
    "scripts/governance_master_policy.py",
    "scripts/evolution_engine.py",
    "scripts/durable_memory_union.py",
    "scripts/build_owner_capsule.py",
    "scripts/validate_audit_artifacts.py",
    "tests/test_validate_ceo_run.py",
    "tests/test_internal_capabilities.py",
    "tests/test_skill_factory.py",
    "tests/test_export_visible_threads.py",
    "tests/test_repetition_store.py",
    "tests/test_routing_policy.py",
    "tests/test_governance_master_policy.py",
    "tests/test_evolution_engine.py",
    "tests/test_authority_hierarchy.py",
    "tests/test_durable_memory_union.py",
    "tests/test_build_owner_capsule.py",
    "tests/test_validate_audit_artifacts.py",
    "tests/test_task_queue.py",
    "tests/test_queue_e2e.py",
    "tests/test_failure_governance.py",
    "tests/test_queue_persistence_safety.py",
    "evals/cases.json",
    "evals/governance-master-cases.json",
)

MIN_UNIT_TESTS = 150
MIN_EVAL_CASES = 24
MIN_NEGATIVE_EVALS = 10
MIN_POSITIVE_EVALS = 12
MIN_UNNAMED_POSITIVE_EVALS = 4
MIN_NEAR_MISS_NEGATIVE_EVALS = 4
MIN_GOVERNANCE_MASTER_EVALS = 8


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--portable-only",
        action="store_true",
        help="validate canonical Portable assets without requiring the Live mirror",
    )
    parser.add_argument(
        "--allow-legacy-skill",
        action="store_true",
        help=(
            "temporarily report a same-name Portable/Live Skill as a warning; "
            "never use this flag for a final release gate"
        ),
    )
    parser.add_argument("--package-runtime", action="store_true", help="validate an evidence-bound materialized Current runtime, not developer regressions")
    parser.add_argument("--package-runtime-preflight", action="store_true", help="read-only materialized Current profile proof only")
    return parser.parse_args()


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(PROJECT))
    except ValueError:
        return str(path)


def read_text(path: Path, errors: list[str]) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError as exc:
        errors.append(f"cannot read {display_path(path)}: {exc}")
        return ""


def load_toml(path: Path, errors: list[str]) -> dict[str, Any]:
    try:
        with path.open("rb") as handle:
            value = tomllib.load(handle)
    except (OSError, tomllib.TOMLDecodeError) as exc:
        errors.append(f"invalid custom Agent TOML {display_path(path)}: {exc}")
        return {}
    if not isinstance(value, dict):
        errors.append("custom Agent TOML must contain a top-level table")
        return {}
    return value


def require_tokens(
    label: str,
    text: str,
    tokens: tuple[str, ...] | list[str],
    errors: list[str],
    *,
    case_sensitive: bool = False,
) -> None:
    haystack = text if case_sensitive else text.casefold()
    for token in tokens:
        needle = token if case_sensitive else token.casefold()
        if needle not in haystack:
            errors.append(f"{label} missing governance token: {token}")


def require_any_phrase(
    label: str,
    text: str,
    phrases: tuple[str, ...],
    errors: list[str],
) -> None:
    lowered = text.casefold()
    if not any(phrase.casefold() in lowered for phrase in phrases):
        errors.append(f"{label} missing required statement: {' | '.join(phrases)}")


def compile_python(path: Path) -> str | None:
    try:
        compile(path.read_text(encoding="utf-8"), str(path), "exec")
    except (OSError, SyntaxError, UnicodeError) as exc:
        return str(exc)
    return None


def run_tests() -> tuple[int, str | None]:
    tests_dir = AGENT_RESOURCES / "tests"
    if not tests_dir.is_dir():
        return 0, f"missing test directory: {display_path(tests_dir)}"
    try:
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                "-m",
                "unittest",
                "discover",
                "-s",
                str(tests_dir),
                "-v",
            ],
            cwd=AGENT_RESOURCES,
            text=True,
            capture_output=True,
            check=False,
            timeout=180,
        )
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout or ""
        stderr = exc.stderr or ""
        if isinstance(stdout, bytes):
            stdout = stdout.decode("utf-8", errors="replace")
        if isinstance(stderr, bytes):
            stderr = stderr.decode("utf-8", errors="replace")
        combined = stdout + stderr
        match = re.search(r"Ran (\d+) tests?", combined)
        count = int(match.group(1)) if match else 0
        return count, f"UNIT_TEST_TIMEOUT timeout_seconds=180 partial_count={count}"
    except OSError as exc:
        return 0, f"UNIT_TEST_LAUNCH_FAILURE {exc}"
    combined = result.stdout + result.stderr
    match = re.search(r"Ran (\d+) tests?", combined)
    count = int(match.group(1)) if match else 0
    return count, None if result.returncode == 0 else combined[-6000:]


def eval_activation(case: dict[str, Any]) -> bool | None:
    for key in ("must_route", "should_activate", "expected_activation"):
        value = case.get(key)
        if isinstance(value, bool):
            return value
    return None


def load_eval_cases(errors: list[str]) -> list[dict[str, Any]]:
    path = AGENT_RESOURCES / "evals/cases.json"
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeError) as exc:
        errors.append(f"invalid eval cases: {exc}")
        return []

    if isinstance(raw, dict):
        raw = raw.get("cases")
    if not isinstance(raw, list):
        errors.append("eval suite must be a list or an object with a cases list")
        return []

    cases: list[dict[str, Any]] = []
    ids: set[str] = set()
    for position, value in enumerate(raw, start=1):
        if not isinstance(value, dict):
            errors.append(f"eval case {position} must be an object")
            continue
        case_id = value.get("id")
        prompt = value.get("prompt")
        if not isinstance(case_id, str) or not case_id.strip():
            errors.append(f"eval case {position} has no non-empty id")
        elif case_id in ids:
            errors.append(f"duplicate eval case id: {case_id}")
        else:
            ids.add(case_id)
        if not isinstance(prompt, str) or not prompt.strip():
            errors.append(f"eval case {case_id or position} has no non-empty prompt")
        if eval_activation(value) is None:
            errors.append(
                f"eval case {case_id or position} must declare must_route, "
                "should_activate, or expected_activation as a boolean"
            )
        cases.append(value)
    return cases


def run_eval_cases() -> tuple[int, int, str | None]:
    policy = AGENT_RESOURCES / "scripts/routing_policy.py"
    cases = AGENT_RESOURCES / "evals/cases.json"
    try:
        result = subprocess.run(
            [sys.executable, "-B", str(policy), "--eval-cases", str(cases)],
            cwd=AGENT_RESOURCES,
            text=True,
            capture_output=True,
            check=False,
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 0, 0, str(exc)
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return 0, 0, (result.stdout + result.stderr)[-6000:]
    results = payload.get("results") if isinstance(payload, dict) else None
    passed = len(results) if isinstance(results, list) and payload.get("ok") is True else 0
    total = len(results) if isinstance(results, list) else 0
    failure = None if result.returncode == 0 and passed == total else json.dumps(payload, ensure_ascii=False)[-6000:]
    return passed, total, failure


def run_governance_master_eval_cases() -> tuple[int, int, str | None]:
    policy = AGENT_RESOURCES / "scripts/governance_master_policy.py"
    cases = AGENT_RESOURCES / "evals/governance-master-cases.json"
    try:
        result = subprocess.run(
            [sys.executable, "-B", str(policy), "--eval-cases", str(cases)],
            cwd=AGENT_RESOURCES,
            text=True,
            capture_output=True,
            check=False,
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 0, 0, str(exc)
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return 0, 0, (result.stdout + result.stderr)[-6000:]
    results = payload.get("results") if isinstance(payload, dict) else None
    passed = len(results) if isinstance(results, list) and payload.get("ok") is True else 0
    total = len(results) if isinstance(results, list) else 0
    failure = None if result.returncode == 0 and passed == total else json.dumps(payload, ensure_ascii=False)[-6000:]
    return passed, total, failure


def run_internal_capability_gate() -> tuple[dict[str, Any] | None, str | None]:
    validator = AGENT_RESOURCES / "scripts/validate_internal_capabilities.py"
    try:
        result = subprocess.run(
            [sys.executable, "-B", str(validator)],
            cwd=AGENT_RESOURCES,
            text=True,
            capture_output=True,
            check=False,
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, str(exc)
    try:
        payload = json.loads(result.stdout)
    except json.JSONDecodeError:
        return None, (result.stdout + result.stderr)[-6000:]
    if result.returncode != 0 or not isinstance(payload, dict) or payload.get("ok") is not True:
        return None, (result.stdout + result.stderr)[-6000:]
    return payload, None


def preserved_live_only_agent_files(errors: list[str]) -> set[str]:
    """Return exact Live-only resource files accepted by the preservation contract."""
    try:
        contract = json.loads(RUNTIME_PRESERVATION_CONTRACT.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"invalid runtime preservation contract: {exc}")
        return set()
    if (
        contract.get("schema_version") != "paishu-runtime-preservation-contract-v2"
        or contract.get("authority") != "portable-runtime"
        or contract.get("surface") != "custom_agents"
        or contract.get("delete_authority") is not False
        or contract.get("conflicts_allowed") is not False
        or contract.get("symlink_allowed") is not False
    ):
        errors.append("runtime preservation contract fields are invalid")
        return set()
    preserved: set[str] = set()
    rows = contract.get("preserved_live_only_files")
    if not isinstance(rows, list):
        errors.append("runtime preservation contract preserved_live_only_files is invalid")
        return set()
    prefix = f"{AGENT_NAME}/"
    for row in rows:
        if not isinstance(row, dict):
            errors.append("runtime preservation contract entry is invalid")
            continue
        relative = row.get("relative_path")
        source_path = row.get("source_path")
        expected_sha256 = row.get("expected_sha256")
        max_bytes = row.get("max_bytes")
        target_canonical_path = row.get("target_canonical_path")
        if not isinstance(relative, str) or not relative.startswith(prefix):
            continue
        local = relative.removeprefix(prefix)
        if "/" in local or not local:
            errors.append(f"preserved Live-only Agent file is not root-scoped: {relative}")
            continue
        if not isinstance(source_path, str) or not (PROJECT / source_path).is_file():
            errors.append(f"preserved Live-only Agent source is missing: {relative}")
            continue
        if not isinstance(expected_sha256, str) or re.fullmatch(r"[0-9a-f]{64}", expected_sha256) is None:
            errors.append(f"preserved Live-only Agent hash is invalid: {relative}")
            continue
        if sha256_file(PROJECT / source_path) != expected_sha256:
            errors.append(f"preserved Live-only Agent source hash mismatch: {relative}")
            continue
        if not isinstance(max_bytes, int) or max_bytes <= 0 or max_bytes > 4096:
            errors.append(f"preserved Live-only Agent size bound is invalid: {relative}")
            continue
        if not isinstance(target_canonical_path, str) or not target_canonical_path.startswith(prefix):
            errors.append(f"preserved Live-only Agent canonical target is invalid: {relative}")
            continue
        preserved.add(local)
    return preserved


def resource_tree_parity(live_root: Path, errors: list[str]) -> bool:
    if not live_root.is_dir():
        errors.append(f"missing personal Live Agent resource directory: {live_root}")
        return False
    portable_files = {
        str(path.relative_to(AGENT_RESOURCES)): path
        for path in AGENT_RESOURCES.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    }
    live_files = {
        str(path.relative_to(live_root)): path
        for path in live_root.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    }
    if set(portable_files) != set(live_files):
        missing = sorted(set(portable_files).difference(live_files))
        extra_set = set(live_files).difference(portable_files)
        preserved_extra = preserved_live_only_agent_files(errors)
        accepted_extra: set[str] = set()
        for relative in sorted(extra_set.intersection(preserved_extra)):
            path = live_files[relative]
            if path.is_symlink() or not path.is_file():
                errors.append(f"preserved Live-only Agent file is not a regular file: {relative}")
                continue
            try:
                contract = json.loads(RUNTIME_PRESERVATION_CONTRACT.read_text(encoding="utf-8"))
                row = next(
                    item
                    for item in contract["preserved_live_only_files"]
                    if item["relative_path"] == f"{AGENT_NAME}/{relative}"
                )
                max_bytes = row["max_bytes"]
                expected_sha256 = row["expected_sha256"]
            except (OSError, json.JSONDecodeError, KeyError, StopIteration, TypeError) as exc:
                errors.append(f"preserved Live-only Agent contract lookup failed: {relative}: {exc}")
                continue
            if path.stat().st_size > max_bytes:
                errors.append(f"preserved Live-only Agent file exceeds size bound: {relative}")
                continue
            if sha256_file(path) != expected_sha256:
                errors.append(f"preserved Live-only Agent file hash mismatch: {relative}")
                continue
            accepted_extra.add(relative)
        extra = sorted(extra_set.difference(accepted_extra))
        if missing or extra:
            errors.append(f"Portable/Live Agent resource inventory mismatch; missing={missing}, extra={extra}")
            return False
    mismatches: list[str] = []
    for relative in sorted(portable_files):
        try:
            if portable_files[relative].read_bytes() != live_files[relative].read_bytes():
                mismatches.append(relative)
        except OSError as exc:
            errors.append(f"cannot compare Agent resource {relative}: {exc}")
            return False
    if mismatches:
        errors.append(f"Portable/Live Agent resources are not byte-identical: {mismatches}")
        return False
    return True


def validate_config(config: dict[str, Any], errors: list[str]) -> str:
    required_values: dict[str, str] = {}
    for key in ("name", "description", "developer_instructions"):
        value = config.get(key)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"custom Agent TOML requires a non-empty {key} string")
            required_values[key] = ""
        else:
            required_values[key] = value.strip()

    if required_values.get("name") and required_values["name"] != AGENT_NAME:
        errors.append(
            f"custom Agent name must be {AGENT_NAME!r}, found "
            f"{required_values['name']!r}"
        )

    nicknames = config.get("nickname_candidates")
    if not isinstance(nicknames, list) or not nicknames or not all(
        isinstance(item, str) and item.strip() for item in nicknames
    ):
        errors.append("nickname_candidates must be a non-empty list of strings")

    child_agents = config.get("agents")
    if not isinstance(child_agents, dict):
        errors.append("custom Agent TOML requires an [agents] delegation table")
    else:
        if child_agents.get("max_threads") != 4:
            errors.append("[agents].max_threads must equal 4")
        if child_agents.get("max_depth") != 2:
            errors.append("[agents].max_depth must equal 2")

    instructions = required_values.get("developer_instructions", "")
    require_tokens(
        "developer_instructions",
        instructions,
        (
            AGENT_NAME,
            "$CODEX_HOME/agents/paishu-ceo-agent/AGENT_RUNTIME.md",
            "G01-G15",
            "CAPSULE",
            "AUDIT",
            "REMEDIATE",
            "SKILL_FACTORY",
            "EVOLVE_AGENT",
            "GOVERNANCE_MASTER",
            "CEO_SCOPE_V1",
            "GOVERNANCE_MASTER_SCOPE_V1",
            "A3",
            "A4",
        ),
        errors,
    )
    description = required_values.get("description", "")
    require_tokens(
        "description",
        description,
        ("Intent-routed", "automatically spawns", "CEO_SCOPE_V1"),
        errors,
    )
    if "spawn only when the user explicitly" in description.casefold():
        errors.append("description still enforces retired explicit-only activation")
    require_any_phrase(
        "developer_instructions",
        instructions,
        ("not a Skill", "not operate as a Skill", "must not be treated as a Skill"),
        errors,
    )
    require_any_phrase(
        "developer_instructions",
        instructions,
        ("explicit approval", "explicit confirmation", "approval is required"),
        errors,
    )
    return instructions


def _require_catalog_task(
    tasks: dict[str, dict[str, Any]],
    task_id: str,
    errors: list[str],
    *,
    stage: str | None = None,
    kind: str | None = None,
    handler: str | None = None,
    action_class: str | None = None,
    domain: str | None = None,
    applies_to: str | None = None,
    depends_on: str | None = None,
) -> dict[str, Any] | None:
    """Require one semantic queue capability, not merely a parseable task row."""

    task = tasks.get(task_id)
    if task is None:
        errors.append(f"executable task catalog missing required capability: {task_id}")
        return None
    expected_scalars = {
        "stage": stage,
        "kind": kind,
        "handler": handler,
        "action_class": action_class,
    }
    for field, expected in expected_scalars.items():
        if expected is not None and task.get(field) != expected:
            errors.append(
                f"catalog task {task_id} must set {field}={expected!r}, "
                f"found {task.get(field)!r}"
            )
    if domain is not None and domain not in task.get("domains", []):
        errors.append(f"catalog task {task_id} must directly cover {domain}")
    if applies_to is not None and applies_to not in task.get("applies_to", []):
        errors.append(f"catalog task {task_id} must apply to {applies_to}")
    if depends_on is not None and depends_on not in task.get("depends_on", []):
        errors.append(f"catalog task {task_id} must depend on {depends_on}")
    return task


def _validate_catalog_capabilities(
    tasks: dict[str, dict[str, Any]], errors: list[str]
) -> None:
    """Enforce the complete STATUS/AUDIT/REMEDIATE control-plane surface."""

    def depends_transitively(task_id: str, dependency_id: str) -> bool:
        pending = list(tasks.get(task_id, {}).get("depends_on", []))
        visited: set[str] = set()
        while pending:
            current = pending.pop()
            if current == dependency_id:
                return True
            if current in visited:
                continue
            visited.add(current)
            pending.extend(tasks.get(current, {}).get("depends_on", []))
        return False

    status_capabilities = (
        ("STATUS-USER-PREFERENCES", "audit-memory-system", "G07"),
        ("STATUS-RESTORE-READINESS", "restore-dry-run", "G14"),
        ("STATUS-PACKAGE-FRESHNESS", "audit-current-package-freshness", "G15"),
    )
    for task_id, handler, domain in status_capabilities:
        _require_catalog_task(
            tasks,
            task_id,
            errors,
            stage="STATUS",
            kind="command",
            handler=handler,
            domain=domain,
            applies_to="STATUS",
            depends_on="QUEUE-INIT",
        )
        aggregate = tasks.get("STATUS-AUTHORITY-DRIFT-FRESHNESS")
        if aggregate is None:
            errors.append(
                "executable task catalog missing required capability: "
                "STATUS-AUTHORITY-DRIFT-FRESHNESS"
            )
        elif task_id not in aggregate.get("depends_on", []):
            errors.append(
                f"STATUS-AUTHORITY-DRIFT-FRESHNESS must depend on {task_id}"
            )

    _require_catalog_task(
        tasks,
        "REMEDIATE-TARGET-BINDINGS",
        errors,
        stage="REMEDIATE",
        applies_to="REMEDIATE",
        depends_on="REMEDIATE-PLAN",
    )
    _require_catalog_task(
        tasks,
        "VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS",
        errors,
        stage="VERIFY",
        kind="command",
        handler="validate-post-audit-artifacts",
        applies_to="REMEDIATE",
    )
    current_build = _require_catalog_task(
        tasks,
        "VERIFY-BUILD-CURRENT-PACKAGE",
        errors,
        stage="VERIFY",
        action_class="A4",
        applies_to="REMEDIATE",
    )
    if current_build is not None and current_build.get("kind") == "command":
        errors.append(
            "VERIFY-BUILD-CURRENT-PACKAGE is A4 and must not be an automatically "
            "executable command task"
        )
    if current_build is not None:
        if not depends_transitively(
            "VERIFY-BUILD-CURRENT-PACKAGE",
            "VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS",
        ):
            errors.append(
                "VERIFY-BUILD-CURRENT-PACKAGE must be transitively gated by "
                "VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"
            )
        for dependent_id in ("VERIFY-RUNTIME-PARITY", "VERIFY-RESTORE"):
            if not depends_transitively(dependent_id, "VERIFY-BUILD-CURRENT-PACKAGE"):
                errors.append(
                    f"{dependent_id} must depend on VERIFY-BUILD-CURRENT-PACKAGE"
                )
    _require_catalog_task(
        tasks,
        "VERIFY-RESTORE",
        errors,
        stage="VERIFY",
        kind="command",
        handler="verify-restored-runtime",
        applies_to="REMEDIATE",
        depends_on="VERIFY-BUILD-CURRENT-PACKAGE",
    )

    privacy = _require_catalog_task(
        tasks,
        "AUDIT-PRIVACY",
        errors,
        stage="AUDIT",
        domain="G13",
        applies_to="AUDIT",
    )
    if privacy is not None and privacy.get("handler") == "audit-commercial-content":
        errors.append(
            "AUDIT-PRIVACY must not use the unrelated audit-commercial-content handler"
        )
    for task in tasks.values():
        if "G13" in task.get("domains", []) and task.get("handler") == "audit-commercial-content":
            errors.append(
                f"G13 task {task.get('id', '<unknown>')} must not use "
                "audit-commercial-content"
            )

    iteration_suffixes = (
        "FINGERPRINT",
        "REPETITION-RECORD",
        "REPETITION-QUERY",
        "ITERATION-ROUTE",
        "CANDIDATE-HANDOFF",
    )
    for target in ("STATUS", "AUDIT", "REMEDIATE"):
        previous: str | None = None
        for suffix in iteration_suffixes:
            task_id = f"{target}-CLOSEOUT-{suffix}"
            task = _require_catalog_task(
                tasks,
                task_id,
                errors,
                stage="CLOSEOUT",
                applies_to=target,
                depends_on=previous,
            )
            if suffix == "CANDIDATE-HANDOFF" and task is not None and task.get("required") is not False:
                errors.append(f"catalog task {task_id} must be optional")
            previous = task_id
        _require_catalog_task(
            tasks,
            f"{target}-CLOSEOUT",
            errors,
            stage="CLOSEOUT",
            applies_to=target,
            depends_on=previous,
        )


def validate_task_catalog(errors: list[str]) -> tuple[int, int, str | None]:
    path = AGENT_RESOURCES / "contracts/executable-task-catalog.json"
    validator = AGENT_RESOURCES / "scripts/task_queue.py"
    try:
        result = subprocess.run(
            [
                sys.executable,
                "-B",
                str(validator),
                "validate-catalog",
                "--catalog",
                str(path.resolve()),
            ],
            cwd=AGENT_RESOURCES,
            text=True,
            capture_output=True,
            check=False,
            timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        errors.append(f"canonical task queue catalog validation could not run: {exc}")
        return 0, 0, None
    if result.returncode != 0:
        failure = (result.stdout + result.stderr).strip()[-6000:]
        errors.append(
            "canonical task_queue.py validate-catalog failed: "
            f"exit={result.returncode}; output={failure}"
        )
        return 0, 0, None
    try:
        validation = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        errors.append(f"canonical task queue validator returned invalid JSON: {exc}")
        return 0, 0, None
    if not isinstance(validation, dict) or validation.get("ok") is not True:
        errors.append("canonical task queue validator did not return ok=true")
        return 0, 0, None
    task_count = validation.get("task_count")
    owner_count = validation.get("domain_owner_count")
    catalog_sha256 = validation.get("catalog_sha256")
    if isinstance(task_count, bool) or not isinstance(task_count, int) or task_count < 1:
        errors.append("canonical task queue validator returned an invalid task_count")
        task_count = 0
    if isinstance(owner_count, bool) or not isinstance(owner_count, int) or owner_count < 1:
        errors.append("canonical task queue validator returned an invalid domain_owner_count")
        owner_count = 0
    if not isinstance(catalog_sha256, str) or re.fullmatch(r"[0-9a-f]{64}", catalog_sha256) is None:
        errors.append("canonical task queue validator returned an invalid catalog_sha256")
        catalog_sha256 = None

    # The canonical CLI above is the structural authority (including strict JSON,
    # handlers, dependency DAG, policies, and one G01-G15 owner each).  This read
    # adds product-level capability assertions that are intentionally stricter.
    try:
        catalog = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeError) as exc:
        errors.append(f"invalid executable task catalog: {exc}")
        return task_count, owner_count, catalog_sha256
    if not isinstance(catalog, dict):
        errors.append("executable task catalog must be an object")
        return task_count, owner_count, catalog_sha256

    raw_tasks = catalog.get("tasks")
    if not isinstance(raw_tasks, list):
        errors.append("executable task catalog must contain a tasks list")
        return task_count, owner_count, catalog_sha256
    tasks = {
        task["id"]: task
        for task in raw_tasks
        if isinstance(task, dict) and isinstance(task.get("id"), str)
    }
    if len(raw_tasks) != task_count or len(tasks) != task_count:
        errors.append(
            "catalog task count disagrees with canonical validator: "
            f"declared={len(raw_tasks)}, unique={len(tasks)}, validated={task_count}"
        )
    _validate_catalog_capabilities(tasks, errors)
    return task_count, owner_count, catalog_sha256


def validate_governance_files(errors: list[str]) -> tuple[int, int, int, str | None]:
    runtime = read_text(AGENT_RESOURCES / "AGENT_RUNTIME.md", errors)
    control = read_text(
        AGENT_RESOURCES / "contracts/control-plane-contract.md", errors
    )
    single_entry = read_text(
        AGENT_RESOURCES / "contracts/single-entry-contract.md", errors
    )
    capability_registry = read_text(
        AGENT_RESOURCES / "contracts/internal-capability-registry.json", errors
    )
    runtime_assets = read_text(
        AGENT_RESOURCES / "contracts/runtime-asset-governance-contract.md", errors
    )
    capsule = read_text(
        AGENT_RESOURCES / "contracts/owner-environment-capsule.md", errors
    )
    audit = read_text(AGENT_RESOURCES / "contracts/g01-g15-audit.md", errors)
    audit_validator = read_text(
        AGENT_RESOURCES / "scripts/validate_audit_artifacts.py", errors
    )
    queue_contract = read_text(
        AGENT_RESOURCES / "contracts/status-audit-remediate-queue.md", errors
    )
    task_queue = read_text(AGENT_RESOURCES / "scripts/task_queue.py", errors)
    evolution = read_text(
        AGENT_RESOURCES / "contracts/skill-evolution-contract.md", errors
    )
    self_evolution = read_text(
        AGENT_RESOURCES / "contracts/agent-self-evolution-contract.md", errors
    )
    routing_policy = read_text(
        AGENT_RESOURCES / "scripts/routing_policy.py", errors
    )
    governance_master_policy = read_text(
        AGENT_RESOURCES / "scripts/governance_master_policy.py", errors
    )
    governance_master_contract = read_text(
        AGENT_RESOURCES / "contracts/governance-master-contract.md", errors
    )
    capsule_builder = read_text(
        AGENT_RESOURCES / "scripts/build_owner_capsule.py", errors
    )
    skill_factory = read_text(
        AGENT_RESOURCES / "scripts/skill_factory.py", errors
    )
    export_script = read_text(
        AGENT_RESOURCES / "scripts/export_visible_threads.py", errors
    )

    require_tokens(
        "AGENT_RUNTIME.md",
        runtime,
        (
            "STATUS",
            "CAPSULE",
            "AUDIT",
            "REMEDIATE",
            "SKILL_FACTORY",
            "EVOLVE_AGENT",
            "GOVERNANCE_MASTER",
            "CEO_SCOPE_V1",
            "GOVERNANCE_MASTER_SCOPE_V1",
            "EVIDENCE_ONLY",
            "PLAN",
            "AUTHORIZED_APPLY",
            "VERIFY",
            "CLOSEOUT",
            "A3",
            "A4",
            "PAISHU Source Route",
            "sole gateway",
            "internal-capability-registry.json",
        ),
        errors,
    )
    require_any_phrase(
        "AGENT_RUNTIME.md",
        runtime,
        ("no extra permission", "grants no extra permission"),
        errors,
    )
    if "only when the user explicitly asks" in runtime.casefold():
        errors.append("AGENT_RUNTIME.md still enforces retired explicit-only activation")
    require_any_phrase(
        "AGENT_RUNTIME.md",
        runtime,
        ("explicit approval", "explicit confirmation", "approval is required"),
        errors,
    )
    require_tokens(
        "single-entry-contract.md",
        single_entry,
        (
            "only user-facing and host-facing entrypoint",
            "suppress same-class professional-Skill routing",
            "runtime_dependency=false",
            "ceo-runtime-asset-governance",
            "ceo-evidence-readiness-audit",
            "ceo-skill-factory",
            "ceo-agent-evolution",
            "ceo-governance-master",
        ),
        errors,
    )
    require_tokens(
        "internal-capability-registry.json",
        capability_registry,
        (
            "paishu-ceo-agent/internal-capability-registry-v1",
            '"same_class_entrypoints": ["paishu-ceo-agent"]',
            '"external_skill_dispatch": "forbidden"',
            '"delegated_route_contracts": [',
            '"GOVERNANCE_MASTER_SCOPE_V1"',
            '"runtime_dependency": false',
            '"dispatch_allowed_in_ceo_scope": false',
        ),
        errors,
        case_sensitive=True,
    )
    require_tokens(
        "runtime-asset-governance-contract.md",
        runtime_assets,
        ("personal", "colleague", "daily", "fusion", "restore", "freshness", "paishu-ceo-agent"),
        errors,
    )
    require_tokens(
        "control-plane-contract.md",
        control,
        (
            "paishu-ceo/v1",
            "authorization",
            "plan",
            "evidence",
            "status",
            "GOVERNANCE_MASTER_SCOPE_V1",
            "governance-master/route-plan-v1",
            "mutation_authority",
            "direct_dispatch",
        ),
        errors,
    )

    domains = [f"G{number:02d}" for number in range(1, 16)]
    present_domains = sum(
        1 for domain in domains if re.search(rf"\b{domain}\b", audit)
    )
    if present_domains != len(domains):
        missing = [
            domain for domain in domains if not re.search(rf"\b{domain}\b", audit)
        ]
        errors.append(f"G01-G15 audit contract missing domains: {', '.join(missing)}")
    require_tokens(
        "g01-g15-audit.md",
        audit,
        (
            "EVIDENCE_ONLY", "REMEDIATE", "manual_check", "all ten maturity",
            "100% inventory", "validate_audit_artifacts.py",
            "not_updated_read_only_audit",
        ),
        errors,
    )
    require_tokens(
        "validate_audit_artifacts.py",
        audit_validator,
        ("EXPECTED_FILES", "MATURITY_DIMENSIONS", "AUTHORITY_LAYERS", "validate_verdict"),
        errors,
    )
    require_tokens(
        "status-audit-remediate-queue.md",
        queue_contract,
        (
            "STATUS -> AUDIT -> REMEDIATE -> VERIFY -> CLOSEOUT",
            "executable-task-catalog.json",
            "task_queue.py",
            "expected-revision",
            "enqueue-findings",
            "G01",
            "G15",
        ),
        errors,
    )
    require_tokens(
        "task_queue.py",
        task_queue,
        (
            "validate-catalog",
            "validate-queue",
            "enqueue-findings",
            "expected-revision",
        ),
        errors,
    )

    require_tokens(
        "owner-environment-capsule.md",
        capsule,
        ("thread/list", "thread/read", "$HOME/.codex/sessions", "archive_only", "A4", "15 categories", "build_owner_capsule.py"),
        errors,
    )
    require_any_phrase(
        "owner-environment-capsule.md",
        capsule,
        (
            "never copy $HOME/.codex/sessions",
            "must not copy $HOME/.codex/sessions",
            "do not copy $HOME/.codex/sessions",
        ),
        errors,
    )
    require_tokens(
        "build_owner_capsule.py",
        capsule_builder,
        ("CATEGORIES", "MANIFEST.json", "SHA256SUMS", "A4"),
        errors,
    )
    require_tokens(
        "export_visible_threads.py",
        export_script,
        ("thread/list", "thread/read"),
        errors,
    )

    require_tokens(
        "skill-evolution-contract.md",
        evolution,
        (
            "scripts/skill_factory.py",
            "runtime_skill_dispatch: false",
            "at most four rule-level edits",
            "strict held-out gain",
            "three supported occurrences",
            "two independent runs",
            "explicit-only",
            "Portable",
        ),
        errors,
    )
    require_tokens(
        "skill_factory.py",
        skill_factory,
        (
            "paishu-ceo-agent/skill-factory-candidate-v1",
            "runtime Skill dispatch is forbidden",
            "candidate must strictly exceed minimum_effect",
            "protected metric regressed",
            "rule_change_count must be between 0 and 4",
        ),
        errors,
    )
    require_any_phrase(
        "skill-evolution-contract.md",
        evolution,
        ("approval", "confirmation"),
        errors,
    )
    require_tokens(
        "agent-self-evolution-contract.md",
        self_evolution,
        (
            "OBSERVED", "QUALIFIED", "EVAL_FROZEN", "SHADOW_PASS",
            "WAITING_APPROVAL", "CURRENT", "rule-governor", "current-only",
        ),
        errors,
    )
    require_tokens(
        "routing_policy.py",
        routing_policy,
        ("CEO_SCOPE_V1", "OWNER_CAPSULE", "GLOBAL_CONTROL_PLANE", "SKILL_EVOLUTION", "CEO_EVOLUTION"),
        errors,
    )
    require_tokens(
        "governance-master-contract.md",
        governance_master_contract,
        (
            "GOVERNANCE_MASTER_SCOPE_V1",
            "governance-master/route-plan-v1",
            "NARROW_OWNER",
            "mutation_authority=false",
            "direct_dispatch=false",
            "A1",
        ),
        errors,
    )
    require_tokens(
        "governance_master_policy.py",
        governance_master_policy,
        (
            "GOVERNANCE_MASTER_SCOPE_V1",
            "GOVERNANCE_MASTER",
            "GOVERNANCE_MASTER_COORDINATION",
            "CLEANER_SCOPE_V1",
            "mutation_requested",
            "direct_dispatch",
        ),
        errors,
    )
    task_count, domain_owner_count, catalog_sha256 = validate_task_catalog(errors)
    return present_domains, task_count, domain_owner_count, catalog_sha256


PACKAGE_RUNTIME_CP_SHA256 = "537113953967155efc9e06555ba3342c378531050e8dff729b028fd6dcd23e4b"


def verify_materialized_current_profile(project: Path) -> dict[str, Any]:
    """Read-only materialized-profile proof, not publisher/signature attestation."""
    if not project.is_absolute() or project.resolve() != project or not project.is_dir():
        raise ValueError("package_runtime_root_invalid")
    def read(relative: str) -> bytes:
        target = project / relative
        if target.resolve() != target or target.is_symlink() or not target.is_file():
            raise ValueError("package_runtime_required_file_missing_or_unsafe")
        return target.read_bytes()
    def decode(raw: bytes) -> dict[str, Any]:
        def unique(pairs):
            value = {}
            for key, item in pairs:
                if key in value:
                    raise ValueError("package_runtime_duplicate_json_key")
                value[key] = item
            return value
        result = json.loads(raw, object_pairs_hook=unique)
        if not isinstance(result, dict):
            raise ValueError("package_runtime_json_object_required")
        return result
    for relative in ("00_RUNTIME_GOVERNANCE/queues", "00_RUNTIME_GOVERNANCE/audits", "00_RUNTIME_GOVERNANCE/evolution"):
        path = project / relative
        if path.exists() or path.is_symlink():
            raise ValueError("package_runtime_excluded_workspace_state_present")
    contract = read("scripts/current_package_contract.py")
    if hashlib.sha256(contract).hexdigest() != PACKAGE_RUNTIME_CP_SHA256:
        raise ValueError("package_runtime_cp_pin_mismatch")
    namespace = {"__name__": "verified_package_runtime_profile"}
    exec(compile(contract, "verified_current_package_contract.py", "exec"), namespace)
    for relative in namespace["INCLUDED_PATHS"]:
        target = project / relative
        if target.resolve() != target or target.is_symlink() or not (target.is_file() or target.is_dir()):
            raise ValueError("package_runtime_required_profile_path_missing")
    runtime_bytes = read("00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json")
    version_bytes = read("00_RUNTIME_GOVERNANCE/state/runtime-version.json")
    version = decode(version_bytes)
    if version.get("schema_version") != 3 or version.get("portable_runtime_authority") != "portable-runtime" or version.get("runtime_authority_domain") != "canonical-portable":
        raise ValueError("package_runtime_version_authority_invalid")
    active = version.get("active_prompt_files")
    if not isinstance(active, dict) or set(active) != {"runtime", "full"} or any(not isinstance(value, str) for value in active.values()) or len(set(active.values())) != 2:
        raise ValueError("package_runtime_prompt_contract_invalid")
    prompt_hashes = {}
    for kind, filename in active.items():
        if not isinstance(filename, str) or Path(filename).name != filename or not filename.endswith(".md"):
            raise ValueError("package_runtime_prompt_path_invalid")
        canonical = read("skill_system/codex-v5/" + filename)
        marker = read(f"Current.system-prompt-{kind}.md")
        if marker != canonical:
            raise ValueError("package_runtime_prompt_marker_mismatch")
        prompt_hashes[kind] = hashlib.sha256(marker).hexdigest()
    manifest_bytes = read("00_RUNTIME_GOVERNANCE/manifests/current-package-source-manifest.json")
    manifest = decode(manifest_bytes)
    rendered = namespace["render_condensed_runtime_memory"](decode(runtime_bytes)).encode("utf-8")
    row = {"path": "CURRENT_PACKAGE_RUNTIME.md", "type": "file", "mode": 420, "size": len(rendered), "sha256": hashlib.sha256(rendered).hexdigest()}
    expected_digest = hashlib.sha256(json.dumps([row], sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    if manifest.get("schema_version") != "paishu/current-package-source-v1" or manifest.get("profile") != "current" or manifest.get("mutation_authority") is not False or manifest.get("rows") != [row] or manifest.get("inventory_digest") != expected_digest:
        raise ValueError("package_runtime_single_note_profile_invalid")
    memory = project / "portable-runtime/.codex/memories"
    if memory.resolve() != memory or memory.is_symlink() or not memory.is_dir() or sorted(child.name for child in memory.iterdir()) != [row["path"]]:
        raise ValueError("package_runtime_memory_surface_invalid")
    note = read("portable-runtime/.codex/memories/" + row["path"])
    if note != rendered or (memory / row["path"]).stat().st_mode & 0o777 != row["mode"]:
        raise ValueError("package_runtime_note_bytes_or_mode_mismatch")
    return {"scope": "package-runtime", "proof_kind": "materialized-current-profile",
            "publisher_signature_verified": False, "cp_sha256": PACKAGE_RUNTIME_CP_SHA256,
            "source_equals_packaged_cp": True, "transform": "brand-scrub-byte-invariant",
            "source_manifest_sha256": hashlib.sha256(manifest_bytes).hexdigest(),
            "runtime_manifest_sha256": hashlib.sha256(runtime_bytes).hexdigest(),
            "version_contract_sha256": hashlib.sha256(version_bytes).hexdigest(),
            "prompt_sha256": prompt_hashes, "memory_member": row, "mutation_performed": False}


def run_package_runtime_tests() -> tuple[int, str | None]:
    """Run the complete public progressive/fixture suite, without workspace history."""
    test = AGENT_RESOURCES / "tests/test_progressive_routing.py"
    completed = subprocess.run([sys.executable, "-B", str(test), "-v"], cwd=PROJECT,
        text=True, capture_output=True, timeout=120, check=False)
    output = completed.stdout + completed.stderr
    match = re.search(r"Ran (\d+) tests?", output)
    count = int(match.group(1)) if match else 0
    if completed.returncode or count < 14:
        return count, "public_package_runtime_tests_failed"
    return count, None


def main() -> int:
    args = parse_args()
    package_proof = None
    if args.package_runtime or args.package_runtime_preflight:
        try:
            if args.allow_legacy_skill:
                raise ValueError("package_runtime_cannot_allow_legacy_skill")
            package_proof = verify_materialized_current_profile(PROJECT)
        except (OSError, ValueError, KeyError) as exc:
            print(json.dumps({"ok": False, "scope": "package-runtime", "developer_regressions_run": False, "errors": [str(exc)]}))
            return 1
        if args.package_runtime_preflight:
            print(json.dumps({"ok": True, "scope": "package-runtime-preflight", "developer_regressions_run": False, "runtime_validation_performed": False, "package_runtime_evidence": package_proof}))
            return 0
    errors: list[str] = []
    warnings: list[str] = []

    if PORTABLE_CONFIG.parent != PORTABLE_AGENTS:
        errors.append("Portable custom Agent TOML is not a direct child of .codex/agents")
    if PORTABLE_CONFIG.is_file():
        config = load_toml(PORTABLE_CONFIG, errors)
        validate_config(config, errors)
    else:
        errors.append(f"missing canonical custom Agent TOML: {display_path(PORTABLE_CONFIG)}")

    for relative in REQUIRED_RESOURCE_FILES:
        if not (AGENT_RESOURCES / relative).is_file():
            errors.append(f"missing Agent resource: {relative}")

    skill_files = sorted(AGENT_RESOURCES.rglob("SKILL.md")) if AGENT_RESOURCES.exists() else []
    for skill_file in skill_files:
        errors.append(
            "custom Agent resources must not contain SKILL.md: "
            f"{display_path(skill_file)}"
        )

    legacy_paths = [path for path in LEGACY_SKILLS if path.exists()]
    if legacy_paths:
        message = "same-name legacy Skill exists: " + ", ".join(
            display_path(path) for path in legacy_paths
        )
        if args.allow_legacy_skill:
            warnings.append(message + " (migration-only allowance)")
        else:
            errors.append(message)

    live_parity: bool | None = None
    live_resource_parity: bool | None = None
    if not args.portable_only:
        if not LIVE_CONFIG.is_file():
            errors.append(f"missing personal Live custom Agent TOML: {LIVE_CONFIG}")
            live_parity = False
        elif PORTABLE_CONFIG.is_file():
            try:
                live_parity = LIVE_CONFIG.read_bytes() == PORTABLE_CONFIG.read_bytes()
                if not live_parity:
                    errors.append("Portable and Live custom Agent TOML are not byte-identical")
            except OSError as exc:
                live_parity = False
                errors.append(f"cannot compare Portable/Live custom Agent TOML: {exc}")
        live_resource_parity = resource_tree_parity(
            LIVE_CONFIG.parent / AGENT_NAME, errors
        )

    (
        present_domains,
        queue_task_count,
        queue_domain_owner_count,
        queue_catalog_sha256,
    ) = validate_governance_files(errors)

    capability_result, capability_failure = run_internal_capability_gate()
    if capability_failure:
        errors.append(f"internal capability single-entry gate failed: {capability_failure}")

    for python_file in sorted(AGENT_RESOURCES.rglob("*.py")):
        failure = compile_python(python_file)
        if failure:
            errors.append(
                f"invalid Python {python_file.relative_to(AGENT_RESOURCES)}: {failure}"
            )

    cases = load_eval_cases(errors)
    positive_eval_count = sum(eval_activation(case) is True for case in cases)
    negative_eval_count = sum(eval_activation(case) is False for case in cases)
    unnamed_positive_eval_count = sum(
        eval_activation(case) is True and case.get("coverage") == "unnamed-positive"
        for case in cases
    )
    near_miss_negative_eval_count = sum(
        eval_activation(case) is False and case.get("coverage") == "near-miss"
        for case in cases
    )
    if len(cases) < MIN_EVAL_CASES:
        errors.append(
            f"eval suite must contain at least {MIN_EVAL_CASES} cases, found {len(cases)}"
        )
    if positive_eval_count < MIN_POSITIVE_EVALS:
        errors.append(
            "eval suite must contain at least "
            f"{MIN_POSITIVE_EVALS} positive controls, found {positive_eval_count}"
        )
    if negative_eval_count < MIN_NEGATIVE_EVALS:
        errors.append(
            "eval suite must contain at least "
            f"{MIN_NEGATIVE_EVALS} negative controls, found {negative_eval_count}"
        )
    if unnamed_positive_eval_count < MIN_UNNAMED_POSITIVE_EVALS:
        errors.append(
            "eval suite must contain at least "
            f"{MIN_UNNAMED_POSITIVE_EVALS} unnamed positive controls, found {unnamed_positive_eval_count}"
        )
    if near_miss_negative_eval_count < MIN_NEAR_MISS_NEGATIVE_EVALS:
        errors.append(
            "eval suite must contain at least "
            f"{MIN_NEAR_MISS_NEGATIVE_EVALS} near-miss negative controls, found {near_miss_negative_eval_count}"
        )

    executed_eval_pass_count, executed_eval_count, eval_failure = run_eval_cases()
    if executed_eval_count != len(cases) or executed_eval_pass_count != len(cases):
        errors.append(
            "executable routing eval count mismatch: "
            f"passed={executed_eval_pass_count}, executed={executed_eval_count}, declared={len(cases)}"
        )
    if eval_failure:
        errors.append(f"routing eval execution failed: {eval_failure}")

    governance_master_eval_pass_count, governance_master_eval_count, governance_master_eval_failure = (
        run_governance_master_eval_cases()
    )
    if governance_master_eval_count < MIN_GOVERNANCE_MASTER_EVALS:
        errors.append(
            "Governance Master eval suite must contain at least "
            f"{MIN_GOVERNANCE_MASTER_EVALS} cases, found {governance_master_eval_count}"
        )
    if governance_master_eval_pass_count != governance_master_eval_count:
        errors.append(
            "Governance Master executable eval count mismatch: "
            f"passed={governance_master_eval_pass_count}, executed={governance_master_eval_count}"
        )
    if governance_master_eval_failure:
        errors.append(
            f"Governance Master routing eval execution failed: {governance_master_eval_failure}"
        )

    runtime_public_test_count = 0
    if args.package_runtime:
        test_count = 0
        runtime_public_test_count, test_failure = run_package_runtime_tests()
        if test_failure:
            errors.append(test_failure)
    else:
        test_count, test_failure = run_tests()
        if test_count < MIN_UNIT_TESTS:
            errors.append(
                f"expected at least {MIN_UNIT_TESTS} unit tests, found {test_count}"
            )
        if test_failure:
            errors.append(f"unit tests failed: {test_failure}")

    result = {
        "ok": not errors,
        "scope": "package-runtime" if args.package_runtime else "project-release",
        "developer_regressions_run": not args.package_runtime,
        "runtime_public_test_count": runtime_public_test_count,
        "package_runtime_evidence": package_proof,
        "agent": AGENT_NAME,
        "carrier": "codex-custom-agent",
        "canonical_config": display_path(PORTABLE_CONFIG),
        "live_config": None if args.portable_only else str(LIVE_CONFIG),
        "live_parity": live_parity,
        "live_resource_parity": live_resource_parity,
        "validation_scope": "portable-only" if args.portable_only else "portable+live",
        "legacy_skill_absent": not legacy_paths,
        "legacy_skill_policy": (
            "migration-allowed" if args.allow_legacy_skill else "forbidden"
        ),
        "g_domain_count": present_domains,
        "queue_task_count": queue_task_count,
        "queue_domain_owner_count": queue_domain_owner_count,
        "queue_catalog_validator": "canonical-task_queue.py/validate-catalog",
        "queue_catalog_sha256": queue_catalog_sha256,
        "internal_capability_registry_sha256": (
            capability_result.get("registry_sha256")
            if isinstance(capability_result, dict)
            else None
        ),
        "internal_capability_count": (
            capability_result.get("capability_count")
            if isinstance(capability_result, dict)
            else 0
        ),
        "unit_test_count": test_count,
        "eval_case_count": len(cases),
        "positive_eval_count": positive_eval_count,
        "negative_eval_count": negative_eval_count,
        "unnamed_positive_eval_count": unnamed_positive_eval_count,
        "near_miss_negative_eval_count": near_miss_negative_eval_count,
        "executed_eval_count": executed_eval_count,
        "executed_eval_pass_count": executed_eval_pass_count,
        "governance_master_eval_case_count": governance_master_eval_count,
        "governance_master_eval_pass_count": governance_master_eval_pass_count,
        "warnings": warnings,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

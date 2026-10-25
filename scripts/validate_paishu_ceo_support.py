#!/usr/bin/env python3
"""Configuration, resource parity, and task-catalog checks for the CEO validator."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).resolve().parents[1]
AGENT_NAME = "paishu-ceo-agent"
PORTABLE_CODEX_HOME = PROJECT / "portable-runtime/.codex"
PORTABLE_AGENTS = PORTABLE_CODEX_HOME / "agents"
AGENT_RESOURCES = PORTABLE_AGENTS / AGENT_NAME
LIVE_CODEX_HOME = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).expanduser()
RUNTIME_PRESERVATION_CONTRACT = PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-preservation-contract.json"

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

def sha256_file(path: Path) -> str:
    import hashlib
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def require_tokens(label: str, text: str, tokens: tuple[str, ...], errors: list[str]) -> None:
    for token in tokens:
        if token not in text:
            errors.append(f"{label} missing required token: {token}")

def require_any_phrase(label: str, text: str, phrases: tuple[str, ...], errors: list[str]) -> None:
    if not any(phrase in text for phrase in phrases):
        errors.append(f"{label} missing one of required phrases: {phrases}")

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


__all__ = [name for name in globals() if not name.startswith("__")]

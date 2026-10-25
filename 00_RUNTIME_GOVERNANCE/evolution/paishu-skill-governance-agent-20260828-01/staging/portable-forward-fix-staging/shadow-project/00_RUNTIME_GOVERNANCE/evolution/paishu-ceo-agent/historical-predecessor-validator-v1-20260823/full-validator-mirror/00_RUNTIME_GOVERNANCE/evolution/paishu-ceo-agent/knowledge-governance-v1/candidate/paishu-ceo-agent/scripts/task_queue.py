#!/usr/bin/env python3
"""Durable STATUS -> AUDIT -> REMEDIATE control-plane queue.

The engine deliberately exposes no generic command runner.  A catalog may name
only a handler in ``HANDLER_BUILDERS`` and every handler expands to fixed argv.
Queue files contain redacted summaries and hashes, never command output.
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import fcntl
import hashlib
import json
import os
import re
import secrets
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable, Iterator


CATALOG_SCHEMA = "paishu-ceo-agent/control-plane-task-catalog-v1"
QUEUE_SCHEMA = "paishu-ceo-agent/control-plane-queue-v1"
RESULT_SCHEMA = "paishu-ceo-agent/task-result-v1"
APPROVAL_SCHEMA = "paishu-ceo-agent/task-approval-v1"
STAGES = ("STATUS", "AUDIT", "REMEDIATE", "VERIFY", "CLOSEOUT")
TARGETS = ("STATUS", "AUDIT", "REMEDIATE")
TASK_STATES = {
    "PENDING", "READY", "RUNNING", "WAITING_APPROVAL", "SUCCEEDED",
    "FAILED", "MANUAL_CHECK", "BLOCKED", "CANCELLED", "SKIPPED",
}
TERMINAL = {"SUCCEEDED", "FAILED", "MANUAL_CHECK", "BLOCKED", "CANCELLED", "SKIPPED"}
DEPENDENCY_SUCCESS = {"SUCCEEDED", "MANUAL_CHECK", "SKIPPED"}
DEPENDENCY_FAILURE = {"FAILED", "BLOCKED", "CANCELLED"}
QUEUE_STATES = {"RUNNING", "WAITING_APPROVAL", "PARTIAL", "BLOCKED", "COMPLETE", "CANCELLED"}
KINDS = {"queue-operation", "command", "agent-inspection", "aggregate", "domain-assessment", "approval-gate", "finding-remediation"}
ACTIONS = {"A1", "A2", "A3", "A4"}
FAILURE_POLICIES = {"block_dependents"}
FINDING_ACTIONS = {"auto_fix_safe", "approval_required", "manual_only", "accepted_risk"}
FINDING_STATUSES = {"open", "fixed", "manual_check", "accepted_risk"}
SEVERITIES = {"blocker", "high", "medium", "low"}
DOMAINS = {f"G{i:02d}" for i in range(1, 16)}
SLUG = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$")
FINDING_ID = re.compile(r"^G(?:0[1-9]|1[0-5])-[A-Z0-9][A-Z0-9-]{1,126}$")
AUDIT_DIR = re.compile(r"^PAISHU-Codex-Global-Audit-\d{8}-\d{6}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
EXPECTED_AUDIT_FILES = (
    "GLOBAL-AUDIT-REPORT.md", "G01-G15-STATUS.json", "FINDINGS.jsonl",
    "EVIDENCE-INDEX.jsonl", "INVENTORY-PARITY.json", "REMEDIATION-PLAN.md",
    "VALIDATION-SUMMARY.md",
)
REQUIRED_TASKS = {
    "QUEUE-INIT", "STATUS-USER-PREFERENCES", "STATUS-RESTORE-READINESS",
    "STATUS-PACKAGE-FRESHNESS", "STATUS-AUTHORITY-DRIFT-FRESHNESS", "STATUS-NEXT-TASK",
    "STATUS-CLOSEOUT", "AUDIT-PREFLIGHT", "AUDIT-SYNTHESIZE",
    "AUDIT-GENERATE-ARTIFACTS", "AUDIT-VALIDATE-ARTIFACTS", "AUDIT-CLOSEOUT",
    "AUDIT-COMMERCIAL-CONTENT", "REMEDIATE-INGEST-FINDINGS", "REMEDIATE-PLAN",
    "REMEDIATE-TARGET-BINDINGS", "REMEDIATE-APPROVAL-GATE", "REMEDIATE-PREHASH-CHECK",
    "REMEDIATE-APPLY-BARRIER", "REMEDIATE-PROJECT-RECORD", "REMEDIATE-RUNTIME-MEMORY-SYNC",
    "REMEDIATE-REFRESH-MANIFESTS", "REMEDIATE-SYNC-LIVE", "REMEDIATE-SAFE-CLEANUP",
    "VERIFY-FINDINGS", "VERIFY-POST-AUDIT-PREFLIGHT", "VERIFY-POST-AUDIT-SYNTHESIZE",
    "VERIFY-POST-AUDIT-GENERATE-ARTIFACTS", "VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS",
    "VERIFY-RUNTIME-PARITY", "VERIFY-REGISTRY-DISCOVERY", "VERIFY-BUILD-CURRENT-PACKAGE",
    "VERIFY-RESTORE", "VERIFY-PACKAGE-FRESHNESS", "VERIFY-CHECKSUM",
    "VERIFY-RELEASE", "VERIFY-FINAL-STATUS", "REMEDIATE-CLOSEOUT",
}
CURRENT_PACKAGE_TARGETS = [
    "PAISHU-Codex-Current",
    "PAISHU-Codex-Current.zip",
    "PAISHU-Codex-Current.SHA256.txt",
]


class QueueError(ValueError):
    """Fail-closed input, state, or authority error."""


def _reject_constant(value: str) -> None:
    raise QueueError(f"non-finite JSON constant is forbidden: {value}")


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise QueueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def strict_json_text(text: str, label: str) -> Any:
    try:
        value = json.loads(text, object_pairs_hook=_pairs, parse_constant=_reject_constant)
    except (json.JSONDecodeError, QueueError) as exc:
        raise QueueError(f"invalid JSON in {label}: {exc}") from exc
    return value


def read_json(path: Path, *, require_absolute: bool = True) -> Any:
    if require_absolute and not path.is_absolute():
        raise QueueError(f"path must be absolute: {path}")
    if path.is_symlink() or not path.is_file():
        raise QueueError(f"regular non-symlink file required: {path}")
    return strict_json_text(path.read_text(encoding="utf-8"), str(path))


def canonical_json(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def sha256_path(path: Path) -> str:
    """Hash one exact file or directory target without following symlinks."""
    if not path.exists():
        return "missing"
    if path.is_symlink():
        raise QueueError(f"exact target may not be a symlink: {path}")
    if path.is_file():
        return sha256_file(path)
    if not path.is_dir():
        raise QueueError(f"exact target must be a file or directory: {path}")
    rows: list[list[str]] = []
    for item in sorted(path.rglob("*")):
        if item.is_symlink():
            raise QueueError(f"exact target tree may not contain symlinks: {item}")
        if item.is_file():
            rows.append([item.relative_to(path).as_posix(), sha256_file(item)])
    return sha256_bytes(canonical_json(rows))


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def parse_time(value: Any, label: str) -> dt.datetime:
    if not isinstance(value, str):
        raise QueueError(f"{label} must be an ISO timestamp")
    try:
        parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise QueueError(f"{label} must be an ISO timestamp") from exc
    if parsed.tzinfo is None:
        raise QueueError(f"{label} must include an offset")
    return parsed


def _fixed(project: Path, *argv: str) -> list[str]:
    resolved: list[str] = []
    for item in argv:
        if item.startswith("@/"):
            resolved.append(str(project / item[2:]))
        else:
            resolved.append(item)
    return resolved


def _python(script: str, *args: str) -> Callable[[Path, dict[str, Any]], list[str]]:
    return lambda project, queue: _fixed(project, sys.executable, "-B", f"@/{script}", *args)


HANDLER_BUILDERS: dict[str, Callable[[Path, dict[str, Any]], list[str]]] = {
    "validate-ceo-agent": _python("scripts/validate_paishu_ceo_agent.py"),
    "audit-runtime-version": _python("scripts/audit_runtime_version_contract.py"),
    "audit-portable-runtime": _python("scripts/audit_portable_runtime.py"),
    "audit-role-activation": _python("scripts/audit_role_activation_contract.py"),
    "audit-skill-lifecycle": _python("scripts/audit_skill_lifecycle.py"),
    "audit-project-memory-evidence": _python("scripts/audit_project_memory_evidence.py"),
    "audit-project-agents": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-agents.mjs"),
    "audit-project-memory": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-project-memory.mjs"),
    "audit-memory-system": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/audit-memory-system.mjs"),
    "audit-skill-execution-tiers": _python("scripts/audit_skill_execution_tiers.py"),
    "audit-skill-frontmatter": _python("scripts/audit_skill_frontmatter_yaml.py"),
    "verify-skill-routes": lambda p, q: _fixed(p, "node", "@/portable-runtime/.codex/skills/yonghu-preferences/scripts/verify-skill-routes.mjs"),
    "check-skill-source-review": _python("scripts/generate_skill_source_review.py", "--check"),
    "audit-knowledge-governance": lambda p, q: [
        sys.executable,
        "-B",
        str(Path(__file__).resolve().parent / "knowledge_governance.py"),
        "audit",
        "--project-root",
        str(p),
        "--service-mode",
        "auto",
    ],
    "audit-commercial-content": _python("scripts/audit_commercial_pack_content.py"),
    "restore-dry-run": lambda p, q: _fixed(p, "bash", "@/scripts/restore_on_new_mac.sh", "--dry-run"),
    "audit-current-package-freshness": _python("scripts/audit_asset_pack_freshness.py", "--package", "PAISHU-Codex-Current"),
    "generate-runtime-governance-manifests": _python("scripts/generate_runtime_governance_manifests.py"),
    "validate-audit-artifacts": lambda p, q: _fixed(
        p,
        sys.executable,
        "-B",
        "@/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py",
        "--directory",
        q["audit_directory"],
    ),
    "validate-post-audit-artifacts": lambda p, q: _fixed(
        p,
        sys.executable,
        "-B",
        "@/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py",
        "--directory",
        q["post_audit_directory"],
    ),
    "verify-current-checksum": lambda p, q: _fixed(p, "bash", "@/scripts/verify_colleague_pack_checksum.sh", "PAISHU-Codex-Current.SHA256.txt"),
    "final-release-check": lambda p, q: _fixed(p, "bash", "@/scripts/final_release_check.sh", "--package", "PAISHU-Codex-Current"),
}


def _string(value: Any, label: str, *, pattern: re.Pattern[str] | None = None, limit: int = 2000) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise QueueError(f"{label} must be a non-empty string up to {limit} characters")
    if pattern and not pattern.fullmatch(value):
        raise QueueError(f"{label} has invalid format")
    return value


def _bool(value: Any, label: str) -> bool:
    if not isinstance(value, bool):
        raise QueueError(f"{label} must be boolean")
    return value


def _int(value: Any, label: str, low: int, high: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise QueueError(f"{label} must be an integer in {low}..{high}")
    return value


def _str_list(value: Any, label: str, *, nonempty: bool = False) -> list[str]:
    if not isinstance(value, list) or (nonempty and not value):
        raise QueueError(f"{label} must be {'a non-empty' if nonempty else 'an'} array")
    result = []
    for index, item in enumerate(value):
        result.append(_string(item, f"{label}[{index}]", limit=1000))
    if len(result) != len(set(result)):
        raise QueueError(f"{label} contains duplicates")
    return result


def effective_task(task: dict[str, Any], policy: dict[str, Any]) -> dict[str, Any]:
    result = dict(task)
    for field in ("required", "timeout_seconds", "max_attempts", "failure_policy", "output_contract"):
        result.setdefault(field, policy[field])
    if result.get("kind") == "command":
        result.setdefault("command_semantics", "gate")
        result.setdefault("accepted_exit_codes", [0])
    return result


def validate_catalog_data(catalog: Any) -> dict[str, Any]:
    if not isinstance(catalog, dict) or catalog.get("schema_version") != CATALOG_SCHEMA:
        raise QueueError("catalog schema_version mismatch")
    _string(catalog.get("catalog_version"), "catalog_version", pattern=re.compile(r"^\d+\.\d+\.\d+$"))
    if catalog.get("stage_order") != list(STAGES) or catalog.get("target_modes") != list(TARGETS):
        raise QueueError("catalog stage_order or target_modes mismatch")
    capability_registry = catalog.get("capability_registry")
    if (
        not isinstance(capability_registry, dict)
        or capability_registry.get("path") != "contracts/internal-capability-registry.json"
        or not isinstance(capability_registry.get("sha256"), str)
        or re.fullmatch(r"sha256:[0-9a-f]{64}", capability_registry["sha256"]) is None
    ):
        raise QueueError("catalog capability registry binding is invalid")
    policy = catalog.get("default_task_policy")
    if not isinstance(policy, dict):
        raise QueueError("default_task_policy must be an object")
    _bool(policy.get("required"), "default_task_policy.required")
    _int(policy.get("timeout_seconds"), "default timeout", 1, 86400)
    _int(policy.get("max_attempts"), "default max_attempts", 1, 20)
    if policy.get("failure_policy") not in FAILURE_POLICIES or policy.get("output_contract") != "redacted-evidence-v1":
        raise QueueError("unsafe default task policy")
    raw_tasks = catalog.get("tasks")
    if not isinstance(raw_tasks, list) or not raw_tasks:
        raise QueueError("catalog tasks must be a non-empty array")
    tasks: dict[str, dict[str, Any]] = {}
    for index, raw in enumerate(raw_tasks):
        if not isinstance(raw, dict):
            raise QueueError(f"tasks[{index}] must be an object")
        task = effective_task(raw, policy)
        task_id = _string(task.get("id"), f"tasks[{index}].id", pattern=SLUG)
        if task_id in tasks:
            raise QueueError(f"duplicate task id: {task_id}")
        _string(task.get("title"), f"{task_id}.title")
        if task.get("stage") not in STAGES or task.get("kind") not in KINDS or task.get("action_class") not in ACTIONS:
            raise QueueError(f"{task_id} has invalid stage, kind, or action_class")
        applies = _str_list(task.get("applies_to"), f"{task_id}.applies_to", nonempty=True)
        if any(mode not in TARGETS for mode in applies):
            raise QueueError(f"{task_id} has invalid applies_to")
        _string(task.get("owner"), f"{task_id}.owner", pattern=SLUG)
        _str_list(task.get("depends_on"), f"{task_id}.depends_on")
        domains = _str_list(task.get("domains"), f"{task_id}.domains")
        if any(domain not in DOMAINS for domain in domains):
            raise QueueError(f"{task_id} has invalid domains")
        _bool(task.get("required"), f"{task_id}.required")
        _int(task.get("timeout_seconds"), f"{task_id}.timeout_seconds", 1, 86400)
        _int(task.get("max_attempts"), f"{task_id}.max_attempts", 1, 20)
        if task.get("failure_policy") not in FAILURE_POLICIES or task.get("output_contract") != "redacted-evidence-v1":
            raise QueueError(f"{task_id} has invalid execution policy")
        handler = task.get("handler")
        if task["kind"] == "command":
            if handler not in HANDLER_BUILDERS:
                raise QueueError(f"{task_id} uses unknown handler: {handler}")
            if task["action_class"] in {"A3", "A4"}:
                raise QueueError(f"{task_id} cannot auto-execute an A3/A4 command")
            semantics = task.get("command_semantics")
            codes = task.get("accepted_exit_codes")
            if semantics not in {"collector", "gate"} or not isinstance(codes, list) or not codes or any(isinstance(code, bool) or not isinstance(code, int) for code in codes) or len(codes) != len(set(codes)):
                raise QueueError(f"{task_id} has invalid command semantics")
            if semantics == "gate" and codes != [0]:
                raise QueueError(f"{task_id} gate must accept only Exit Code 0")
            if semantics == "collector" and codes not in ([0], [0, 1]):
                raise QueueError(f"{task_id} collector may accept only [0] or [0,1]")
        elif handler is not None:
            raise QueueError(f"{task_id} non-command task cannot declare a handler")
        tasks[task_id] = task
    missing = REQUIRED_TASKS - tasks.keys()
    if missing:
        raise QueueError(f"catalog missing required tasks: {sorted(missing)}")
    if catalog.get("catalog_version") != "1.2.0" or len(tasks) != 103:
        raise QueueError("canonical queue catalog must be version 1.2.0 with exactly 103 fixed tasks")
    for task in tasks.values():
        if task["kind"] == "command" and task["stage"] in {"STATUS", "AUDIT"}:
            strict_validator = task["id"] == "AUDIT-VALIDATE-ARTIFACTS"
            expected = ("gate", [0]) if strict_validator else ("collector", [0, 1])
            if (task.get("command_semantics"), task.get("accepted_exit_codes")) != expected:
                raise QueueError(f"{task['id']} has invalid STATUS/AUDIT collector semantics")
    if tasks["AUDIT-PRIVACY"].get("handler") == "audit-commercial-content" or tasks["AUDIT-COMMERCIAL-CONTENT"].get("handler") != "audit-commercial-content":
        raise QueueError("G13 privacy and G15 commercial-content evidence handlers must remain separate")
    if tasks["REMEDIATE-APPROVAL-GATE"]["depends_on"] != ["REMEDIATE-TARGET-BINDINGS"]:
        raise QueueError("remediation approval must follow exact target binding")
    post_domains = {task["domains"][0] for task in tasks.values() if task["id"].startswith("VERIFY-POST-AUDIT-G") and task["id"][-2:].isdigit() and len(task["domains"]) == 1}
    if post_domains != DOMAINS or tasks["VERIFY-POST-AUDIT-VALIDATE-ARTIFACTS"].get("handler") != "validate-post-audit-artifacts":
        raise QueueError("post-remediation audit must contain G01-G15 and the distinct strict validator")
    build = tasks["VERIFY-BUILD-CURRENT-PACKAGE"]
    if build.get("action_class") != "A4" or build.get("kind") == "command" or build.get("handler") is not None or build.get("exact_project_targets") != CURRENT_PACKAGE_TARGETS or tasks["VERIFY-PACKAGE-FRESHNESS"]["depends_on"] != [build["id"]]:
        raise QueueError("Current build must be a non-automatic exact-target A4 task before freshness")
    for mode in TARGETS:
        prefix = f"{mode}-CLOSEOUT"
        chain = [f"{prefix}-FINGERPRINT", f"{prefix}-REPETITION-RECORD", f"{prefix}-REPETITION-QUERY", f"{prefix}-ITERATION-ROUTE", f"{prefix}-CANDIDATE-HANDOFF", prefix]
        if any(task_id not in tasks for task_id in chain):
            raise QueueError(f"{mode} closeout iteration chain is incomplete")
        for previous, current in zip(chain, chain[1:]):
            if tasks[current]["depends_on"] != [previous]:
                raise QueueError(f"{mode} closeout iteration dependency is invalid: {current}")
        handoff = tasks[f"{prefix}-CANDIDATE-HANDOFF"]
        if handoff.get("required") is not False or handoff.get("action_class") != "A2":
            raise QueueError(f"{mode} candidate handoff must be optional isolated A2 work")
    owners = {domain: [] for domain in DOMAINS}
    for task in tasks.values():
        if task.get("domain_owner") is True:
            if len(task["domains"]) != 1:
                raise QueueError(f"{task['id']} domain owner must own exactly one domain")
            owners[task["domains"][0]].append(task["id"])
        for dependency in task["depends_on"]:
            if dependency not in tasks:
                raise QueueError(f"{task['id']} depends on missing task {dependency}")
            if STAGES.index(tasks[dependency]["stage"]) > STAGES.index(task["stage"]):
                raise QueueError(f"{task['id']} has forward dependency {dependency}")
        for mode in task["applies_to"]:
            for dependency in task["depends_on"]:
                if mode not in tasks[dependency]["applies_to"]:
                    raise QueueError(f"{task['id']} has target-mode dependency gap on {dependency} for {mode}")
    bad_owners = {domain: ids for domain, ids in owners.items() if len(ids) != 1}
    if bad_owners:
        raise QueueError(f"each G01-G15 domain needs exactly one owner task: {bad_owners}")
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(task_id: str) -> None:
        if task_id in visiting:
            raise QueueError(f"catalog dependency cycle at {task_id}")
        if task_id in visited:
            return
        visiting.add(task_id)
        for dependency in tasks[task_id]["depends_on"]:
            visit(dependency)
        visiting.remove(task_id)
        visited.add(task_id)

    for task_id in tasks:
        visit(task_id)
    return {"task_count": len(tasks), "domain_owner_count": sum(map(len, owners.values())), "tasks": tasks}


def load_catalog(path: Path) -> tuple[dict[str, Any], str, dict[str, Any]]:
    path = path.resolve()
    data = read_json(path)
    summary = validate_catalog_data(data)
    binding = data["capability_registry"]
    registry_path = path.parents[1] / binding["path"]
    if not registry_path.is_file():
        raise QueueError("bound internal capability registry is missing")
    if binding["sha256"] != "sha256:" + sha256_file(registry_path):
        raise QueueError("bound internal capability registry hash mismatch")
    return data, sha256_file(path), summary


def task_record(definition: dict[str, Any], status: str = "PENDING") -> dict[str, Any]:
    return {
        "definition": definition, "status": status, "attempts": 0, "lease": None,
        "approval": None, "result": None, "command_evidence": None,
        "dynamic_depends_on": [],
    }


def append_event(queue: dict[str, Any], event: str, task_id: str | None, detail: str) -> None:
    events = queue.setdefault("events", [])
    events.append({"seq": len(events) + 1, "timestamp": now(), "event": event, "task_id": task_id, "detail": detail[:500]})


def _target_closeout(target: str) -> str:
    return {"STATUS": "STATUS-CLOSEOUT", "AUDIT": "AUDIT-CLOSEOUT", "REMEDIATE": "REMEDIATE-CLOSEOUT"}[target]


def refresh(queue: dict[str, Any]) -> None:
    tasks = queue["tasks"]
    changed = True
    while changed:
        changed = False
        for task_id, record in tasks.items():
            if record["status"] in TERMINAL | {"RUNNING", "WAITING_APPROVAL"}:
                continue
            dependencies = record["definition"]["depends_on"] + record.get("dynamic_depends_on", [])
            states = [tasks[item]["status"] for item in dependencies]
            target = "PENDING"
            if any(state in DEPENDENCY_FAILURE for state in states):
                target = "BLOCKED"
            elif all(state in DEPENDENCY_SUCCESS for state in states):
                if record["definition"]["action_class"] in {"A3", "A4"} and record["approval"] is None:
                    target = "WAITING_APPROVAL"
                else:
                    target = "READY"
            if record["status"] != target:
                record["status"] = target
                changed = True
    nonterminal = [(task_id, rec) for task_id, rec in tasks.items() if rec["status"] not in TERMINAL]
    if queue.get("cancel_requested"):
        queue["state"] = "CANCELLED"
    elif not nonterminal:
        queue["state"] = "COMPLETE" if tasks[_target_closeout(queue["target_mode"])]["status"] == "SUCCEEDED" else "PARTIAL"
    elif any(rec["status"] == "READY" or rec["status"] == "RUNNING" for _, rec in nonterminal):
        queue["state"] = "RUNNING"
    elif any(rec["status"] == "WAITING_APPROVAL" for _, rec in nonterminal):
        queue["state"] = "WAITING_APPROVAL"
    elif any(rec["status"] == "BLOCKED" for _, rec in tasks.items()):
        queue["state"] = "BLOCKED"
    else:
        queue["state"] = "PARTIAL"
    active = [rec["definition"]["stage"] for _, rec in nonterminal]
    queue["current_stage"] = min(active, key=STAGES.index) if active else "CLOSEOUT"
    counts = {state: 0 for state in sorted(TASK_STATES)}
    for rec in tasks.values():
        counts[rec["status"]] += 1
    queue["counts"] = counts


def validate_queue_data(queue: Any, *, path: Path | None = None, verify_catalog: bool = True) -> dict[str, Any]:
    if not isinstance(queue, dict) or queue.get("schema_version") != QUEUE_SCHEMA:
        raise QueueError("queue schema_version mismatch")
    _string(queue.get("queue_id"), "queue_id", pattern=SLUG)
    _string(queue.get("run_id"), "run_id", pattern=SLUG)
    if queue.get("target_mode") not in TARGETS or queue.get("current_stage") not in STAGES or queue.get("state") not in QUEUE_STATES:
        raise QueueError("queue target, stage, or state is invalid")
    _int(queue.get("revision"), "revision", 0, 2**63 - 1)
    project = Path(_string(queue.get("project_root"), "project_root", limit=4096))
    catalog_path = Path(_string(queue.get("catalog_path"), "catalog_path", limit=4096))
    if not project.is_absolute() or not catalog_path.is_absolute() or not SHA256.fullmatch(str(queue.get("catalog_sha256", ""))):
        raise QueueError("queue authority paths or catalog hash are invalid")
    if verify_catalog:
        catalog, digest, summary = load_catalog(catalog_path)
        if digest != queue["catalog_sha256"]:
            raise QueueError("catalog hash drift")
    else:
        catalog = None
        summary = None
    if queue["target_mode"] in {"AUDIT", "REMEDIATE"}:
        audit = Path(_string(queue.get("audit_directory"), "audit_directory", limit=4096))
        if not audit.is_absolute() or not AUDIT_DIR.fullmatch(audit.name):
            raise QueueError("bound audit directory is invalid")
    post_audit_value = queue.get("post_audit_directory")
    if queue["target_mode"] == "REMEDIATE":
        post_audit = Path(_string(post_audit_value, "post_audit_directory", limit=4096))
        if not post_audit.is_absolute() or not AUDIT_DIR.fullmatch(post_audit.name) or post_audit == Path(queue["audit_directory"]):
            raise QueueError("bound post-remediation audit directory is invalid or not distinct")
    elif post_audit_value is not None:
        raise QueueError("post_audit_directory is REMEDIATE-only")
    tasks = queue.get("tasks")
    if not isinstance(tasks, dict) or not tasks:
        raise QueueError("queue tasks must be a non-empty object")
    dynamic_ids: set[str] = set()
    graph: dict[str, list[str]] = {}
    for task_id, record in tasks.items():
        _string(task_id, "task id", pattern=SLUG)
        if not isinstance(record, dict) or record.get("status") not in TASK_STATES or not isinstance(record.get("definition"), dict):
            raise QueueError(f"invalid task record: {task_id}")
        definition = record["definition"]
        if definition.get("id") != task_id or definition.get("stage") not in STAGES:
            raise QueueError(f"invalid immutable definition: {task_id}")
        _int(record.get("attempts"), f"{task_id}.attempts", 0, definition.get("max_attempts", 0))
        dynamic_dependencies = _str_list(record.get("dynamic_depends_on", []), f"{task_id}.dynamic_depends_on")
        dependencies = definition.get("depends_on", []) + dynamic_dependencies
        graph[task_id] = dependencies
        for dependency in dependencies:
            if dependency not in tasks:
                raise QueueError(f"queue task {task_id} has missing dependency {dependency}")
        if verify_catalog and not definition.get("dynamic"):
            expected = effective_task(summary["tasks"][task_id], catalog["default_task_policy"])
            if definition != expected:
                raise QueueError(f"fixed task definition drift: {task_id}")
        elif definition.get("dynamic"):
            dynamic_ids.add(task_id)
            binding = definition.get("finding_binding")
            if not isinstance(binding, dict) or task_id != f"REMEDIATE-FINDING-{binding.get('finding_id')}":
                raise QueueError(f"invalid dynamic Finding definition: {task_id}")
            if definition.get("kind") != "finding-remediation" or definition.get("handler") is not None or definition.get("stage") != "REMEDIATE" or definition.get("applies_to") != ["REMEDIATE"]:
                raise QueueError(f"unsafe dynamic Finding task: {task_id}")
            action = binding.get("finding_action")
            expected_action = "A2" if action in {"auto_fix_safe", "manual_only"} else "A3"
            if action not in FINDING_ACTIONS or definition.get("action_class") != expected_action or definition.get("depends_on") != ["REMEDIATE-PREHASH-CHECK"]:
                raise QueueError(f"invalid dynamic Finding lifecycle: {task_id}")
            expected_key = sha256_bytes(canonical_json([queue["queue_id"], binding.get("finding_id"), queue["catalog_sha256"], binding.get("finding_snapshot_sha256")]))
            expected_plan = sha256_bytes(canonical_json({
                "recommended_fix": binding.get("recommended_fix"), "verification": binding.get("verification"),
                "target_realpaths": binding.get("target_realpaths"), "compensation_scope": binding.get("compensation_scope"),
            }))
            expected_prehash = sha256_bytes(canonical_json(binding.get("current_pre_hashes")))
            if binding.get("idempotency_key") != expected_key or binding.get("audit_id") != (queue.get("audit_lineage") or {}).get("audit_id") or binding.get("finding_snapshot_sha256") != queue.get("finding_snapshot_sha256") or binding.get("finding_plan_digest") != expected_plan or binding.get("prehash_digest") != expected_prehash:
                raise QueueError(f"dynamic Finding lineage mismatch: {task_id}")
        evidence = record.get("command_evidence")
        if definition.get("kind") == "command" and record["status"] == "SUCCEEDED":
            if not isinstance(evidence, dict) or evidence.get("exit_code") not in definition.get("accepted_exit_codes", [0]) or evidence.get("handler") != definition.get("handler"):
                raise QueueError(f"successful command lacks canonical execution evidence: {task_id}")
            if evidence.get("argv") != handler_argv(queue, task_id):
                raise QueueError(f"successful command argv drift: {task_id}")
            for field in ("stdout_sha256", "stderr_sha256"):
                if not isinstance(evidence.get(field), str) or not SHA256.fullmatch(evidence[field]):
                    raise QueueError(f"invalid command evidence hash: {task_id}.{field}")
            for field in ("stdout_bytes", "stderr_bytes"):
                _int(evidence.get(field), f"{task_id}.{field}", 0, 2**63 - 1)
        stored_result = record.get("result")
        if stored_result is not None:
            if not isinstance(stored_result, dict) or stored_result.get("task_id") != task_id or stored_result.get("schema_version") != RESULT_SCHEMA or stored_result.get("outcome") != record["status"]:
                raise QueueError(f"stored task result mismatch: {task_id}")
            _string(stored_result.get("redacted_summary"), f"{task_id}.redacted_summary")
            if stored_result.get("sensitive_data_included") is not False or stored_result.get("raw_session_content_included") is not False:
                raise QueueError(f"stored task result leaks governed content: {task_id}")
            if definition.get("kind") not in {"command", "approval-gate"} and task_id != "REMEDIATE-INGEST-FINDINGS":
                validate_result(stored_result, task_id, record)
        approval = record.get("approval")
        if approval is not None:
            if not isinstance(approval, dict) or approval.get("schema_version") != APPROVAL_SCHEMA or approval.get("task_id") != task_id or approval.get("sensitive_data_included") is not False or approval.get("raw_session_content_included") is not False:
                raise QueueError(f"stored approval is invalid: {task_id}")
    if queue.get("audit_lineage"):
        validate_current_lineage(queue)
    if queue.get("post_audit_lineage"):
        current_post = _audit_lineage(Path(queue["post_audit_directory"]).resolve())
        if current_post != queue["post_audit_lineage"]:
            raise QueueError("bound post-remediation audit artifacts drifted")
    barrier_dynamic = set(tasks.get("REMEDIATE-APPLY-BARRIER", {}).get("dynamic_depends_on", []))
    if dynamic_ids != barrier_dynamic or any(record.get("dynamic_depends_on") for task_id, record in tasks.items() if task_id != "REMEDIATE-APPLY-BARRIER"):
        raise QueueError("dynamic dependencies must exactly bind Finding tasks to the apply barrier")
    visiting: set[str] = set()
    visited: set[str] = set()
    def visit(task_id: str) -> None:
        if task_id in visiting:
            raise QueueError(f"queue dependency cycle at {task_id}")
        if task_id in visited:
            return
        visiting.add(task_id)
        for dependency in graph[task_id]:
            visit(dependency)
        visiting.remove(task_id)
        visited.add(task_id)
    for task_id in graph:
        visit(task_id)
    events = queue.get("events")
    if not isinstance(events, list) or any(not isinstance(event, dict) or set(event) != {"seq", "timestamp", "event", "task_id", "detail"} or event.get("seq") != index or not isinstance(event.get("event"), str) or not event["event"] or (event.get("task_id") is not None and event["task_id"] not in tasks) or not isinstance(event.get("detail"), str) or len(event["detail"]) > 500 for index, event in enumerate(events, 1)):
        raise QueueError("queue event sequence is invalid")
    for index, event in enumerate(events):
        parse_time(event["timestamp"], f"events[{index}].timestamp")
    history = queue.get("stage_history")
    if not isinstance(history, list) or not history or history[0].get("stage") != "STATUS":
        raise QueueError("queue stage_history must begin with STATUS")
    previous_revision = -1
    for index, entry in enumerate(history):
        if not isinstance(entry, dict) or set(entry) != {"stage", "entered_at", "revision"} or entry.get("stage") not in STAGES:
            raise QueueError(f"invalid stage_history entry {index}")
        parse_time(entry.get("entered_at"), f"stage_history[{index}].entered_at")
        revision = _int(entry.get("revision"), f"stage_history[{index}].revision", 0, queue["revision"])
        if revision <= previous_revision:
            raise QueueError("stage_history revisions must be strictly ordered")
        if index and entry["stage"] == history[index - 1]["stage"]:
            raise QueueError("stage_history cannot contain adjacent duplicates")
        previous_revision = revision
    if path is not None:
        if not path.is_absolute() or path.is_symlink() or not path.is_file() or stat.S_IMODE(path.stat().st_mode) != 0o600:
            raise QueueError("queue must be an absolute mode-0600 regular non-symlink file")
    clone = json.loads(json.dumps(queue))
    refresh(clone)
    for field in ("state", "current_stage", "counts"):
        if clone[field] != queue.get(field):
            raise QueueError(f"queue derived field is stale: {field}")
    return {"ok": True, "task_count": len(tasks), "revision": queue["revision"], "state": queue["state"]}


def atomic_write(path: Path, value: dict[str, Any], *, create: bool = False) -> None:
    if not path.is_absolute():
        raise QueueError("queue path must be absolute")
    if create and path.exists():
        raise QueueError(f"queue output already exists: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        os.fchmod(fd, 0o600)
        payload = canonical_json(value)
        with os.fdopen(fd, "wb", closefd=True) as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        if create:
            # Hard-link creation is an atomic O_EXCL-style publish.  Unlike
            # os.replace it cannot overwrite a writer that won the init race.
            try:
                os.link(name, path, follow_symlinks=False)
            except FileExistsError as exc:
                raise QueueError(f"queue output already exists: {path}") from exc
            os.unlink(name)
        else:
            os.replace(name, path)
        os.chmod(path, 0o600)
        directory_fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(name)


@contextlib.contextmanager
def locked(queue_path: Path) -> Iterator[None]:
    lock_path = queue_path.with_name(queue_path.name + ".lock")
    descriptor = os.open(lock_path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        os.fchmod(descriptor, 0o600)
        fcntl.flock(descriptor, fcntl.LOCK_EX)
        yield
    finally:
        fcntl.flock(descriptor, fcntl.LOCK_UN)
        os.close(descriptor)


def load_queue(path: Path) -> dict[str, Any]:
    value = read_json(path)
    validate_queue_data(value, path=path)
    return value


def mutate(path: Path, expected_revision: int, operation: Callable[[dict[str, Any]], Any]) -> tuple[dict[str, Any], Any]:
    with locked(path):
        queue = load_queue(path)
        if queue["revision"] != expected_revision:
            raise QueueError(f"stale revision: expected {expected_revision}, current {queue['revision']}")
        previous_stage = queue["current_stage"]
        result = operation(queue)
        refresh(queue)
        if queue["current_stage"] != previous_stage:
            queue["stage_history"].append({"stage": queue["current_stage"], "entered_at": now(), "revision": queue["revision"] + 1})
        queue["revision"] += 1
        queue["updated_at"] = now()
        atomic_write(path, queue)
        return queue, result


def mutate_owned_lease(path: Path, task_id: str, token: str, operation: Callable[[dict[str, Any]], Any]) -> tuple[dict[str, Any], Any]:
    """Merge an execute completion after unrelated revisions, bound to its lease."""
    with locked(path):
        queue = load_queue(path)
        record = queue["tasks"].get(task_id)
        if not record or record["status"] != "RUNNING" or (record.get("lease") or {}).get("token") != token:
            raise QueueError("command task lease changed during execution")
        previous_stage = queue["current_stage"]
        result = operation(queue)
        refresh(queue)
        if queue["current_stage"] != previous_stage:
            queue["stage_history"].append({"stage": queue["current_stage"], "entered_at": now(), "revision": queue["revision"] + 1})
        queue["revision"] += 1
        queue["updated_at"] = now()
        atomic_write(path, queue)
        return queue, result


def init_queue(catalog_path: Path, project_root: Path, output: Path, run_id: str, target: str, audit_directory: Path | None, post_audit_directory: Path | None = None) -> dict[str, Any]:
    catalog_path = catalog_path.resolve()
    project_root = project_root.resolve()
    if not project_root.is_dir() or not output.is_absolute() or output.exists() or output.is_symlink():
        raise QueueError("project root must exist and output must be a new absolute path")
    _string(run_id, "run_id", pattern=SLUG)
    if target not in TARGETS:
        raise QueueError("target_mode is invalid")
    if target in {"AUDIT", "REMEDIATE"}:
        if audit_directory is None or not audit_directory.is_absolute() or not AUDIT_DIR.fullmatch(audit_directory.name):
            raise QueueError("AUDIT/REMEDIATE require a new absolute canonical audit directory")
        if audit_directory.exists():
            raise QueueError("audit directory must be new at queue initialization")
    elif audit_directory is not None:
        raise QueueError("STATUS target cannot bind an audit directory")
    if target == "REMEDIATE":
        if post_audit_directory is None or not post_audit_directory.is_absolute() or not AUDIT_DIR.fullmatch(post_audit_directory.name) or post_audit_directory == audit_directory:
            raise QueueError("REMEDIATE requires a distinct new absolute canonical post-audit directory")
        if post_audit_directory.exists():
            raise QueueError("post-audit directory must be new at queue initialization")
    elif post_audit_directory is not None:
        raise QueueError("post-audit directory is REMEDIATE-only")
    catalog, digest, summary = load_catalog(catalog_path)
    tasks: dict[str, Any] = {}
    for raw in catalog["tasks"]:
        if target in raw["applies_to"]:
            definition = effective_task(raw, catalog["default_task_policy"])
            tasks[definition["id"]] = task_record(definition, "SUCCEEDED" if definition["id"] == "QUEUE-INIT" else "PENDING")
    stamp = now()
    queue = {
        "schema_version": QUEUE_SCHEMA,
        "queue_id": f"queue-{secrets.token_hex(12)}",
        "run_id": run_id,
        "target_mode": target,
        "current_stage": "STATUS",
        "state": "RUNNING",
        "revision": 0,
        "catalog_path": str(catalog_path),
        "catalog_sha256": digest,
        "project_root": str(project_root),
        "audit_directory": str(audit_directory) if audit_directory else None,
        "post_audit_directory": str(post_audit_directory) if post_audit_directory else None,
        "audit_lineage": None,
        "post_audit_lineage": None,
        "finding_snapshot_sha256": None,
        "plan_digest": None,
        "target_bindings_digest": None,
        "cancel_requested": False,
        "created_at": stamp,
        "updated_at": stamp,
        "tasks": tasks,
        "events": [],
        "stage_history": [{"stage": "STATUS", "entered_at": stamp, "revision": 0}],
        "counts": {},
    }
    append_event(queue, "QUEUE_CREATED", "QUEUE-INIT", f"target={target}; catalog_tasks={summary['task_count']}")
    refresh(queue)
    atomic_write(output, queue, create=True)
    validate_queue_data(queue, path=output)
    return queue


def next_tasks(queue: dict[str, Any]) -> list[dict[str, Any]]:
    result = []
    for task_id, record in queue["tasks"].items():
        if record["status"] in {"READY", "WAITING_APPROVAL"}:
            result.append({"task_id": task_id, "stage": record["definition"]["stage"], "status": record["status"], "action_class": record["definition"]["action_class"]})
    return result


def claim_task(path: Path, task_id: str, worker: str, lease_seconds: int, revision: int) -> dict[str, Any]:
    _string(worker, "worker", pattern=SLUG)
    _int(lease_seconds, "lease_seconds", 1, 3600)
    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"].get(task_id)
        if not record or record["status"] != "READY":
            raise QueueError(f"task is not READY: {task_id}")
        if record["attempts"] >= record["definition"]["max_attempts"]:
            raise QueueError(f"task retry budget exhausted: {task_id}")
        if record["definition"].get("finding_binding"):
            validate_current_lineage(queue)
            validate_current_prehashes(record["definition"]["finding_binding"])
        if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
            approval = record.get("approval") or {}
            for target, expected in (approval.get("current_pre_hashes") or {}).items():
                if sha256_path(Path(target)) != expected:
                    raise QueueError(f"Current build target drift after approval: {target}")
        record["status"] = "RUNNING"
        record["attempts"] += 1
        record["lease"] = {"worker": worker, "token": secrets.token_hex(16), "claimed_at": now(), "expires_at": (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=lease_seconds)).isoformat(timespec="seconds")}
        append_event(queue, "TASK_CLAIMED", task_id, f"worker={worker}; attempt={record['attempts']}")
    return mutate(path, revision, operation)[0]


def validate_result(value: Any, task_id: str, record: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("schema_version") != RESULT_SCHEMA or value.get("task_id") != task_id:
        raise QueueError("task result schema or task_id mismatch")
    required = {"schema_version", "task_id", "outcome", "redacted_summary", "evidence_refs", "sensitive_data_included", "raw_session_content_included", "runtime_mutation"}
    allowed = required | ({"verification_evidence"} if record["definition"].get("finding_binding") else set())
    if task_id == "REMEDIATE-TARGET-BINDINGS":
        allowed.add("finding_bindings")
    if task_id.endswith("-CLOSEOUT-ITERATION-ROUTE"):
        allowed.add("iteration_route")
    if task_id.endswith("-CLOSEOUT-CANDIDATE-HANDOFF"):
        allowed.add("handoff_mode")
    if not required.issubset(value) or not set(value).issubset(allowed):
        raise QueueError(f"task result fields mismatch: required {sorted(required)}; allowed {sorted(allowed)}")
    outcome = value.get("outcome")
    allowed_outcomes = {"SUCCEEDED", "FAILED", "MANUAL_CHECK"}
    if record["definition"].get("required") is False:
        allowed_outcomes.add("SKIPPED")
    if outcome not in allowed_outcomes:
        raise QueueError("task result outcome is invalid")
    _string(value.get("redacted_summary"), "redacted_summary")
    _str_list(value.get("evidence_refs"), "evidence_refs", nonempty=True)
    if value.get("sensitive_data_included") is not False or value.get("raw_session_content_included") is not False:
        raise QueueError("task result must exclude sensitive and raw session content")
    _bool(value.get("runtime_mutation"), "runtime_mutation")
    if value["runtime_mutation"] and record["definition"]["action_class"] == "A1":
        raise QueueError("A1 task cannot report a Runtime mutation")
    binding = record["definition"].get("finding_binding")
    if binding and outcome == "SUCCEEDED":
        _str_list(value.get("verification_evidence"), "verification_evidence", nonempty=True)
        if value["runtime_mutation"] is not True:
            raise QueueError("successful Finding remediation must report the scoped Runtime mutation")
    if task_id.endswith("-CLOSEOUT-ITERATION-ROUTE") and outcome == "SUCCEEDED":
        if value.get("iteration_route") not in {"extend-existing", "new-skill", "knowledge-only", "automation-only", "evolve-agent", "reject"}:
            raise QueueError("closeout iteration route is invalid")
    if task_id.endswith("-CLOSEOUT-CANDIDATE-HANDOFF") and outcome == "SUCCEEDED":
        if value.get("handoff_mode") not in {"SKILL_FACTORY", "EVOLVE_AGENT"}:
            raise QueueError("qualified candidate handoff must target an independent foreground mode")
    return value


def complete_task(path: Path, task_id: str, result_path: Path, revision: int) -> dict[str, Any]:
    result = read_json(result_path.resolve())
    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"].get(task_id)
        if not record or record["status"] != "RUNNING":
            raise QueueError(f"task is not RUNNING: {task_id}")
        if record["definition"]["kind"] == "command":
            raise QueueError("command tasks can be completed only by execute")
        if task_id == "REMEDIATE-INGEST-FINDINGS":
            raise QueueError("finding ingestion can be completed only by enqueue-findings")
        validated = validate_result(result, task_id, record)
        if task_id == "REMEDIATE-TARGET-BINDINGS" and validated["outcome"] == "SUCCEEDED":
            apply_target_bindings(queue, validated.get("finding_bindings"))
        record["status"] = validated["outcome"]
        record["result"] = validated
        record["lease"] = None
        if task_id == "REMEDIATE-PLAN" and validated["outcome"] == "SUCCEEDED":
            queue["plan_digest"] = sha256_bytes(canonical_json(validated))
        append_event(queue, "TASK_COMPLETED", task_id, f"outcome={validated['outcome']}")
    return mutate(path, revision, operation)[0]


def validate_approval(value: Any, queue: dict[str, Any], task_id: str) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("schema_version") != APPROVAL_SCHEMA or value.get("task_id") != task_id:
        raise QueueError("approval schema or task_id mismatch")
    base_fields = {"schema_version", "task_id", "decision", "approver", "rationale", "queue_id", "catalog_sha256", "target_mode", "binding_revision", "plan_digest", "target_bindings_digest", "issued_at", "sensitive_data_included", "raw_session_content_included"}
    finding_fields = {"audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key", "finding_plan_digest", "prehash_digest"}
    build_fields = {"target_realpaths", "current_pre_hashes"}
    record = queue["tasks"][task_id]
    binding = record["definition"].get("finding_binding")
    expected_fields = base_fields | (finding_fields if binding else set()) | (build_fields if task_id == "VERIFY-BUILD-CURRENT-PACKAGE" else set())
    if set(value) != expected_fields:
        raise QueueError(f"approval fields mismatch: expected {sorted(expected_fields)}")
    if value.get("decision") not in {"approved", "accepted_risk", "not_applicable"}:
        raise QueueError("approval decision is invalid")
    _string(value.get("approver"), "approver", pattern=SLUG)
    _string(value.get("rationale"), "rationale")
    if value.get("queue_id") != queue["queue_id"] or value.get("catalog_sha256") != queue["catalog_sha256"] or value.get("target_mode") != queue["target_mode"]:
        raise QueueError("approval authority binding mismatch")
    if value.get("target_bindings_digest") != queue.get("target_bindings_digest"):
        raise QueueError("approval target binding digest mismatch")
    if value.get("binding_revision") != queue["revision"]:
        raise QueueError("approval revision binding mismatch")
    parse_time(value.get("issued_at"), "approval.issued_at")
    if value.get("sensitive_data_included") is not False or value.get("raw_session_content_included") is not False:
        raise QueueError("approval must exclude sensitive and raw session data")
    if task_id == "REMEDIATE-APPROVAL-GATE":
        validate_current_lineage(queue)
        actionable = [
            item["definition"]["finding_binding"]
            for item in queue["tasks"].values()
            if item["definition"].get("finding_binding", {}).get("finding_action") in {"auto_fix_safe", "approval_required"}
        ]
        if any(item.get("targets_bound") is not True for item in actionable):
            raise QueueError("remediation plan cannot be approved before all actionable targets are frozen")
    if task_id == "VERIFY-BUILD-CURRENT-PACKAGE":
        expected_targets = [str((Path(queue["project_root"]) / relative).resolve()) for relative in CURRENT_PACKAGE_TARGETS]
        if value.get("target_realpaths") != expected_targets:
            raise QueueError("Current build approval must bind exactly the three canonical project targets")
        prehashes = value.get("current_pre_hashes")
        if not isinstance(prehashes, dict) or set(prehashes) != set(expected_targets):
            raise QueueError("Current build approval pre-hashes must cover all exact targets")
        for target in expected_targets:
            if prehashes[target] != sha256_path(Path(target)):
                raise QueueError(f"Current build approval pre-hash drift: {target}")
    if binding:
        validate_current_lineage(queue)
        validate_current_prehashes(binding)
        for field in ("audit_id", "artifact_set_sha256", "finding_snapshot_sha256", "idempotency_key", "finding_plan_digest", "prehash_digest"):
            if value.get(field) != binding.get(field):
                raise QueueError(f"approval finding binding mismatch: {field}")
        if value.get("plan_digest") != queue.get("plan_digest"):
            raise QueueError("Finding approval plan_digest mismatch")
    if task_id == "REMEDIATE-APPROVAL-GATE" and value.get("plan_digest") != queue.get("plan_digest"):
        raise QueueError("approval plan_digest mismatch")
    return value


def approve_task(path: Path, task_id: str, approval_path: Path, revision: int) -> dict[str, Any]:
    approval = read_json(approval_path.resolve())
    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"].get(task_id)
        if not record or record["status"] != "WAITING_APPROVAL" or record["definition"]["action_class"] not in {"A3", "A4"}:
            raise QueueError(f"task is not waiting for approval: {task_id}")
        validated = validate_approval(approval, queue, task_id)
        record["approval"] = validated
        if validated["decision"] == "not_applicable":
            if record["definition"].get("required") is not False:
                raise QueueError("required A3/A4 task cannot be approved as not_applicable")
            record["status"] = "SKIPPED"
        elif record["definition"].get("finding_binding", {}).get("finding_action") == "accepted_risk":
            if validated["decision"] != "accepted_risk":
                raise QueueError("accepted-risk finding requires accepted_risk decision")
            record["status"] = "SKIPPED"
        elif record["definition"]["kind"] == "approval-gate":
            record["status"] = "SUCCEEDED"
            record["result"] = {"schema_version": RESULT_SCHEMA, "task_id": task_id, "outcome": "SUCCEEDED", "redacted_summary": "Bound remediation plan approved.", "evidence_refs": [], "sensitive_data_included": False, "raw_session_content_included": False, "runtime_mutation": False}
        else:
            record["status"] = "READY"
        append_event(queue, "TASK_APPROVED", task_id, f"decision={validated['decision']}")
    return mutate(path, revision, operation)[0]


def handler_argv(queue: dict[str, Any], task_id: str) -> list[str]:
    record = queue["tasks"].get(task_id)
    if not record or record["definition"].get("kind") != "command":
        raise QueueError(f"task is not an allowlisted command: {task_id}")
    handler = record["definition"].get("handler")
    builder = HANDLER_BUILDERS.get(handler)
    if builder is None:
        raise QueueError(f"unknown handler: {handler}")
    argv = builder(Path(queue["project_root"]), queue)
    if not argv or any(not isinstance(item, str) or not item for item in argv):
        raise QueueError("handler produced invalid argv")
    return argv


def execute_task(path: Path, task_id: str, revision: int) -> dict[str, Any]:
    queue = load_queue(path)
    if queue["revision"] != revision:
        raise QueueError(f"stale revision: expected {revision}, current {queue['revision']}")
    record = queue["tasks"].get(task_id)
    if not record or record["status"] != "READY" or record["definition"]["action_class"] in {"A3", "A4"}:
        raise QueueError("execute requires a READY A1/A2 allowlisted command")
    argv = handler_argv(queue, task_id)
    claimed = claim_task(path, task_id, "queue-engine", record["definition"]["timeout_seconds"], revision)
    timeout = claimed["tasks"][task_id]["definition"]["timeout_seconds"]
    try:
        completed = subprocess.run(argv, cwd=claimed["project_root"], shell=False, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, check=False)
        return_code = completed.returncode
        stdout, stderr = completed.stdout, completed.stderr
        outcome = "SUCCEEDED" if return_code in claimed["tasks"][task_id]["definition"].get("accepted_exit_codes", [0]) else "FAILED"
    except subprocess.TimeoutExpired as exc:
        return_code = 124
        stdout = exc.stdout or b""
        stderr = exc.stderr or b""
        outcome = "FAILED"
    lease_token = claimed["tasks"][task_id]["lease"]["token"]
    def finish(current: dict[str, Any]) -> None:
        rec = current["tasks"][task_id]
        rec["status"] = outcome
        rec["lease"] = None
        rec["command_evidence"] = {
            "handler": rec["definition"]["handler"], "argv": argv, "exit_code": return_code,
            "stdout_bytes": len(stdout), "stderr_bytes": len(stderr),
            "stdout_sha256": sha256_bytes(stdout), "stderr_sha256": sha256_bytes(stderr),
        }
        rec["result"] = {"schema_version": RESULT_SCHEMA, "task_id": task_id, "outcome": outcome, "redacted_summary": f"Allowlisted handler exited with code {return_code}.", "evidence_refs": [], "sensitive_data_included": False, "raw_session_content_included": False, "runtime_mutation": task_id == "REMEDIATE-REFRESH-MANIFESTS" and outcome == "SUCCEEDED"}
        if outcome == "SUCCEEDED" and task_id == "AUDIT-VALIDATE-ARTIFACTS":
            lineage = _audit_lineage(Path(current["audit_directory"]).resolve())
            current["audit_lineage"] = lineage
            current["finding_snapshot_sha256"] = lineage["artifact_hashes"]["FINDINGS.jsonl"]
        if outcome == "SUCCEEDED" and rec["definition"].get("handler") == "validate-post-audit-artifacts":
            current["post_audit_lineage"] = _audit_lineage(Path(current["post_audit_directory"]).resolve())
        append_event(current, "COMMAND_COMPLETED", task_id, f"handler={rec['definition']['handler']}; exit_code={return_code}")
    return mutate_owned_lease(path, task_id, lease_token, finish)[0]


def retry_task(path: Path, task_id: str, revision: int) -> dict[str, Any]:
    def operation(queue: dict[str, Any]) -> None:
        record = queue["tasks"].get(task_id)
        if not record or record["status"] not in {"FAILED", "BLOCKED"}:
            raise QueueError("only FAILED/BLOCKED tasks may be retried")
        if record["attempts"] >= record["definition"]["max_attempts"]:
            raise QueueError("task retry budget exhausted")
        record["result"] = None
        record["lease"] = None
        if record["definition"]["action_class"] in {"A3", "A4"}:
            record["approval"] = None
            record["status"] = "WAITING_APPROVAL"
        else:
            record["status"] = "PENDING"
        unblocked = 0
        changed = True
        while changed:
            changed = False
            for candidate in queue["tasks"].values():
                if candidate["status"] != "BLOCKED":
                    continue
                dependencies = candidate["definition"]["depends_on"] + candidate.get(
                    "dynamic_depends_on", []
                )
                dependency_states = [
                    queue["tasks"][dependency]["status"] for dependency in dependencies
                ]
                if any(state in DEPENDENCY_FAILURE for state in dependency_states):
                    continue
                candidate["status"] = "PENDING"
                candidate["result"] = None
                candidate["lease"] = None
                unblocked += 1
                changed = True
        append_event(
            queue,
            "TASK_RETRY_REQUESTED",
            task_id,
            f"explicit retry; unblocked_descendants={unblocked}",
        )
    return mutate(path, revision, operation)[0]


def cancel(path: Path, revision: int, task_id: str | None = None) -> dict[str, Any]:
    def operation(queue: dict[str, Any]) -> None:
        if task_id:
            record = queue["tasks"].get(task_id)
            if not record or record["status"] in TERMINAL:
                raise QueueError("task is missing or already terminal")
            record["status"] = "CANCELLED"
            record["lease"] = None
            append_event(queue, "TASK_CANCELLED", task_id, "explicit cancellation")
        else:
            queue["cancel_requested"] = True
            for item, record in queue["tasks"].items():
                if record["status"] not in TERMINAL:
                    record["status"] = "CANCELLED"
                    record["lease"] = None
            append_event(queue, "QUEUE_CANCELLED", None, "explicit cancellation")
    return mutate(path, revision, operation)[0]


def reconcile(path: Path, revision: int, at: dt.datetime | None = None) -> dict[str, Any]:
    at = at or dt.datetime.now(dt.timezone.utc)
    def operation(queue: dict[str, Any]) -> None:
        changed = 0
        for task_id, record in queue["tasks"].items():
            if record["status"] != "RUNNING":
                continue
            lease = record.get("lease") or {}
            if parse_time(lease.get("expires_at"), f"{task_id}.lease.expires_at") > at:
                continue
            if record["attempts"] >= record["definition"]["max_attempts"]:
                record["status"] = "BLOCKED"
            elif record["definition"]["action_class"] in {"A3", "A4"}:
                record["status"] = "WAITING_APPROVAL"
                record["approval"] = None
            else:
                record["status"] = "PENDING"
            record["lease"] = None
            changed += 1
            append_event(queue, "LEASE_EXPIRED", task_id, f"new_status={record['status']}")
        append_event(queue, "QUEUE_RECONCILED", None, f"expired_leases={changed}")
    return mutate(path, revision, operation)[0]


def _audit_lineage(audit: Path) -> dict[str, Any]:
    hashes: dict[str, str] = {}
    for name in EXPECTED_AUDIT_FILES:
        path = audit / name
        if path.is_symlink() or not path.is_file():
            raise QueueError(f"canonical audit artifact missing: {name}")
        hashes[name] = sha256_file(path)
    status = read_json(audit / "G01-G15-STATUS.json")
    audit_id = _string(status.get("audit_id"), "audit_id", pattern=SLUG)
    return {"audit_id": audit_id, "artifact_hashes": hashes, "artifact_set_sha256": sha256_bytes(canonical_json(hashes))}


def _read_findings(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = strict_json_text(line, f"{path}:{number}")
        if not isinstance(row, dict):
            raise QueueError(f"finding row {number} must be an object")
        finding_id = _string(row.get("id"), f"finding[{number}].id", pattern=FINDING_ID)
        domain = row.get("domain")
        if domain not in DOMAINS or not finding_id.startswith(domain + "-"):
            raise QueueError(f"finding[{number}] domain mismatch")
        if row.get("severity") not in SEVERITIES or row.get("status") not in FINDING_STATUSES or row.get("action_class") not in FINDING_ACTIONS:
            raise QueueError(f"finding[{number}] lifecycle fields are invalid")
        for field in ("root_cause", "owner", "recommended_fix", "verification", "scope"):
            _string(row.get(field), f"finding[{number}].{field}")
        rows.append(row)
    if len({row["id"] for row in rows}) != len(rows):
        raise QueueError("duplicate Finding ID")
    return rows


def validate_current_lineage(queue: dict[str, Any]) -> None:
    expected = queue.get("audit_lineage")
    if not expected:
        raise QueueError("remediation has no bound audit lineage")
    current = _audit_lineage(Path(queue["audit_directory"]).resolve())
    if current != expected or sha256_file(Path(queue["audit_directory"]) / "FINDINGS.jsonl") != queue.get("finding_snapshot_sha256"):
        raise QueueError("bound audit artifacts or finding snapshot drifted")


def validate_current_prehashes(binding: dict[str, Any]) -> None:
    if binding.get("finding_action") in {"auto_fix_safe", "approval_required"} and binding.get("targets_bound") is not True:
        raise QueueError(f"Finding targets were not frozen by REMEDIATE-TARGET-BINDINGS: {binding.get('finding_id')}")
    for target, expected in binding.get("current_pre_hashes", {}).items():
        path = Path(target)
        actual = "missing" if not path.exists() else sha256_file(path)
        if actual != expected:
            raise QueueError(f"current target pre-hash drift: {target}")


def apply_target_bindings(queue: dict[str, Any], value: Any) -> None:
    """Freeze exact mutation targets after planning, never during audit intake."""
    if not isinstance(value, list):
        raise QueueError("finding_bindings must be an array")
    rows: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(value):
        if not isinstance(row, dict) or set(row) != {"finding_id", "target_realpaths", "current_pre_hashes", "compensation_scope"}:
            raise QueueError(f"finding_bindings[{index}] fields mismatch")
        finding_id = _string(row.get("finding_id"), f"finding_bindings[{index}].finding_id", pattern=FINDING_ID)
        if finding_id in rows:
            raise QueueError(f"duplicate target binding: {finding_id}")
        targets = _str_list(row.get("target_realpaths"), f"finding_bindings[{index}].target_realpaths", nonempty=True)
        for target in targets:
            if not Path(target).is_absolute() or os.path.realpath(target) != target:
                raise QueueError(f"target binding must be an absolute resolved realpath: {target}")
        hashes = row.get("current_pre_hashes")
        if not isinstance(hashes, dict) or set(hashes) != set(targets) or any(item != "missing" and not (isinstance(item, str) and SHA256.fullmatch(item)) for item in hashes.values()):
            raise QueueError(f"target binding pre-hashes are invalid: {finding_id}")
        _string(row.get("compensation_scope"), f"finding_bindings[{index}].compensation_scope")
        rows[finding_id] = row
    actionable: dict[str, dict[str, Any]] = {}
    for record in queue["tasks"].values():
        binding = record["definition"].get("finding_binding")
        if binding and binding.get("finding_action") in {"auto_fix_safe", "approval_required"}:
            actionable[binding["finding_id"]] = binding
    if set(rows) != set(actionable):
        raise QueueError("target bindings must cover every actionable Finding exactly")
    for finding_id, binding in actionable.items():
        row = rows[finding_id]
        binding["target_realpaths"] = row["target_realpaths"]
        binding["current_pre_hashes"] = row["current_pre_hashes"]
        binding["compensation_scope"] = row["compensation_scope"]
        binding["targets_bound"] = True
        binding["finding_plan_digest"] = sha256_bytes(canonical_json({
            "recommended_fix": binding["recommended_fix"], "verification": binding["verification"],
            "target_realpaths": binding["target_realpaths"], "compensation_scope": binding["compensation_scope"],
        }))
        binding["prehash_digest"] = sha256_bytes(canonical_json(binding["current_pre_hashes"]))
        validate_current_prehashes(binding)
    queue["target_bindings_digest"] = sha256_bytes(canonical_json(value))


def enqueue_findings(path: Path, findings_path: Path, revision: int) -> dict[str, Any]:
    findings_path = findings_path.resolve()
    def operation(queue: dict[str, Any]) -> None:
        if queue["target_mode"] != "REMEDIATE" or queue["tasks"]["AUDIT-VALIDATE-ARTIFACTS"]["status"] != "SUCCEEDED":
            raise QueueError("findings require a REMEDIATE queue and successful canonical audit validation")
        audit = Path(queue["audit_directory"]).resolve()
        if findings_path != audit / "FINDINGS.jsonl" or findings_path.is_symlink():
            raise QueueError("findings must be canonical FINDINGS.jsonl in the bound audit directory")
        lineage = _audit_lineage(audit)
        rows = _read_findings(findings_path)
        snapshot = sha256_file(findings_path)
        prior = queue.get("finding_snapshot_sha256")
        if prior is not None and prior != snapshot:
            raise QueueError("finding snapshot drift after first ingestion")
        active = [row for row in rows if row["status"] != "fixed"]
        created: list[str] = []
        for row in active:
            task_id = f"REMEDIATE-FINDING-{row['id']}"
            if task_id in queue["tasks"]:
                continue
            action = row["action_class"]
            action_class = "A2" if action in {"auto_fix_safe", "manual_only"} else "A3"
            binding = {
                "audit_id": lineage["audit_id"], "artifact_set_sha256": lineage["artifact_set_sha256"],
                "finding_snapshot_sha256": snapshot, "finding_id": row["id"], "domain": row["domain"],
                "severity": row["severity"], "owner": row["owner"], "root_cause": row["root_cause"],
                "recommended_fix": row["recommended_fix"],
                "finding_action": action, "verification": row["verification"],
                "target_realpaths": [], "current_pre_hashes": {},
                "compensation_scope": row["scope"], "targets_bound": False,
            }
            binding["finding_plan_digest"] = sha256_bytes(canonical_json({
                "recommended_fix": row["recommended_fix"], "verification": row["verification"],
                "target_realpaths": binding["target_realpaths"], "compensation_scope": binding["compensation_scope"],
            }))
            binding["prehash_digest"] = sha256_bytes(canonical_json(binding["current_pre_hashes"]))
            binding["idempotency_key"] = sha256_bytes(canonical_json([queue["queue_id"], row["id"], queue["catalog_sha256"], snapshot]))
            definition = {
                "id": task_id, "title": f"Remediate {row['id']}", "stage": "REMEDIATE", "applies_to": ["REMEDIATE"],
                "kind": "finding-remediation", "owner": row["owner"], "action_class": action_class,
                "depends_on": ["REMEDIATE-PREHASH-CHECK"], "domains": [row["domain"]], "handler": None,
                "required": True, "timeout_seconds": 180, "max_attempts": 2,
                "failure_policy": "block_dependents", "output_contract": "redacted-evidence-v1",
                "dynamic": True, "finding_binding": binding,
            }
            status = "MANUAL_CHECK" if action == "manual_only" else "PENDING"
            queue["tasks"][task_id] = task_record(definition, status)
            created.append(task_id)
        barrier = queue["tasks"]["REMEDIATE-APPLY-BARRIER"]["dynamic_depends_on"]
        for task_id in created:
            if task_id not in barrier:
                barrier.append(task_id)
        queue["audit_lineage"] = lineage
        queue["finding_snapshot_sha256"] = snapshot
        ingest = queue["tasks"]["REMEDIATE-INGEST-FINDINGS"]
        ingest["status"] = "SUCCEEDED"
        ingest["result"] = {"schema_version": RESULT_SCHEMA, "task_id": "REMEDIATE-INGEST-FINDINGS", "outcome": "SUCCEEDED", "redacted_summary": f"Ingested {len(active)} active findings.", "evidence_refs": [f"audit:{lineage['audit_id']}", f"findings-sha256:{snapshot}"], "sensitive_data_included": False, "raw_session_content_included": False, "runtime_mutation": False}
        # Backward-compatible fail-closed bridge for catalogs predating the
        # explicit target-binding task.  New catalogs always bind from the
        # REMEDIATE-TARGET-BINDINGS result, not from audit-schema requirements.
        if "REMEDIATE-TARGET-BINDINGS" not in queue["tasks"]:
            legacy_bindings = [
                {"finding_id": row["id"], "target_realpaths": row.get("target_realpaths"), "current_pre_hashes": row.get("current_pre_hashes"), "compensation_scope": row.get("compensation_scope")}
                for row in active if row["action_class"] in {"auto_fix_safe", "approval_required"}
            ]
            if legacy_bindings and all(item["target_realpaths"] is not None and item["current_pre_hashes"] is not None and item["compensation_scope"] is not None for item in legacy_bindings):
                apply_target_bindings(queue, legacy_bindings)
        if not active:
            for task_id in (
                "REMEDIATE-PLAN", "REMEDIATE-TARGET-BINDINGS", "REMEDIATE-APPROVAL-GATE",
                "REMEDIATE-PREHASH-CHECK", "REMEDIATE-APPLY-BARRIER", "REMEDIATE-PROJECT-RECORD",
                "REMEDIATE-RUNTIME-MEMORY-SYNC", "REMEDIATE-REFRESH-MANIFESTS",
                "REMEDIATE-SYNC-LIVE", "REMEDIATE-SAFE-CLEANUP", "VERIFY-BUILD-CURRENT-PACKAGE",
            ):
                if task_id in queue["tasks"]:
                    queue["tasks"][task_id]["status"] = "SKIPPED"
        append_event(queue, "FINDINGS_ENQUEUED", "REMEDIATE-INGEST-FINDINGS", f"active={len(active)}; created={len(created)}; audit_id={lineage['audit_id']}")
    return mutate(path, revision, operation)[0]


def output(value: Any) -> None:
    print(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2))


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    sub = root.add_subparsers(dest="command", required=True)
    one = sub.add_parser("validate-catalog"); one.add_argument("--catalog", type=Path, required=True)
    one = sub.add_parser("init"); one.add_argument("--catalog", type=Path, required=True); one.add_argument("--project-root", type=Path, required=True); one.add_argument("--output", type=Path, required=True); one.add_argument("--run-id", required=True); one.add_argument("--target-mode", choices=TARGETS, required=True); one.add_argument("--audit-directory", type=Path); one.add_argument("--post-audit-directory", type=Path)
    for name in ("inspect", "next", "validate-queue"):
        one = sub.add_parser(name); one.add_argument("--queue", type=Path, required=True)
    one = sub.add_parser("claim"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--worker", required=True); one.add_argument("--lease-seconds", type=int, required=True); one.add_argument("--expected-revision", type=int, required=True)
    one = sub.add_parser("complete"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--result", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True)
    one = sub.add_parser("approve"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--approval", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True)
    one = sub.add_parser("execute"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--expected-revision", type=int, required=True)
    one = sub.add_parser("retry"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id", required=True); one.add_argument("--expected-revision", type=int, required=True)
    one = sub.add_parser("cancel"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--task-id"); one.add_argument("--expected-revision", type=int, required=True)
    one = sub.add_parser("reconcile"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True)
    one = sub.add_parser("enqueue-findings"); one.add_argument("--queue", type=Path, required=True); one.add_argument("--findings", type=Path, required=True); one.add_argument("--expected-revision", type=int, required=True)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "validate-catalog":
            catalog, digest, summary = load_catalog(args.catalog); output({"ok": True, "catalog_sha256": digest, "task_count": summary["task_count"], "domain_owner_count": summary["domain_owner_count"]})
        elif args.command == "init":
            output(init_queue(args.catalog, args.project_root, args.output, args.run_id, args.target_mode, args.audit_directory, args.post_audit_directory))
        elif args.command == "inspect":
            output(load_queue(args.queue))
        elif args.command == "next":
            queue = load_queue(args.queue); output({"queue_id": queue["queue_id"], "revision": queue["revision"], "state": queue["state"], "tasks": next_tasks(queue)})
        elif args.command == "validate-queue":
            output(validate_queue_data(load_queue(args.queue), path=args.queue))
        elif args.command == "claim":
            output(claim_task(args.queue, args.task_id, args.worker, args.lease_seconds, args.expected_revision))
        elif args.command == "complete":
            output(complete_task(args.queue, args.task_id, args.result, args.expected_revision))
        elif args.command == "approve":
            output(approve_task(args.queue, args.task_id, args.approval, args.expected_revision))
        elif args.command == "execute":
            output(execute_task(args.queue, args.task_id, args.expected_revision))
        elif args.command == "retry":
            output(retry_task(args.queue, args.task_id, args.expected_revision))
        elif args.command == "cancel":
            output(cancel(args.queue, args.expected_revision, args.task_id))
        elif args.command == "reconcile":
            output(reconcile(args.queue, args.expected_revision))
        elif args.command == "enqueue-findings":
            output(enqueue_findings(args.queue, args.findings, args.expected_revision))
        else:
            raise QueueError("unknown command")
    except (QueueError, OSError, subprocess.SubprocessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

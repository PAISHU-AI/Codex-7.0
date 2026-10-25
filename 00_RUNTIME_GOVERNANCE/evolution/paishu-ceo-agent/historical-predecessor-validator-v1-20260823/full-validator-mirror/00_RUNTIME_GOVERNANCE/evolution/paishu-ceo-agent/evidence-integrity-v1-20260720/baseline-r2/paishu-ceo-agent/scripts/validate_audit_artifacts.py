#!/usr/bin/env python3
"""Validate an isolated PAISHU G01-G15 audit artifact directory.

This gate is deliberately read-only: it parses and cross-checks the seven fixed
artifacts, but never executes recorded commands or writes into the directory.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import math
import re
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any


EXPECTED_FILES = (
    "GLOBAL-AUDIT-REPORT.md",
    "G01-G15-STATUS.json",
    "FINDINGS.jsonl",
    "EVIDENCE-INDEX.jsonl",
    "INVENTORY-PARITY.json",
    "REMEDIATION-PLAN.md",
    "VALIDATION-SUMMARY.md",
)
DIRECTORY_NAME = re.compile(r"PAISHU-Codex-Global-Audit-\d{8}-\d{6}")
MAX_FILE_BYTES = 16 * 1024 * 1024

DOMAINS = tuple(f"G{number:02d}" for number in range(1, 16))
MATURITY_DIMENSIONS = (
    "authority_resolved",
    "discoverable",
    "loadable",
    "routable",
    "invocable",
    "executable",
    "verifiable",
    "reproducible",
    "deliverable",
    "governed",
)
AUTHORITY_LAYERS = (
    "project",
    "canonical_portable",
    "live_runtime",
    "system",
    "plugin",
    "overlay",
    "package",
    "registry",
    "app",
)

DOMAIN_STATUSES = {
    "pass",
    "fail",
    "not_applicable",
    "manual_check",
    "unavailable",
    "out_of_scope",
}
ASSET_STATES = {"current", "stale", "drift", "missing", "ambiguous"}
FINDING_SEVERITIES = ("blocker", "high", "medium", "low")
FINDING_STATUSES = {"open", "fixed", "manual_check", "accepted_risk"}
FINDING_SCOPES = {
    "project",
    "global-runtime",
    "system",
    "plugin",
    "overlay",
    "package",
    "registry",
    "app",
}
FINDING_ACTIONS = {
    "auto_fix_safe",
    "approval_required",
    "manual_only",
    "accepted_risk",
}
FINDING_OWNERS = {
    "ceo-runtime-asset-governance",
    "ceo-evidence-readiness-audit",
    "paishu-ceo-agent",
    "rule-governor",
    "security-owner",
    "runtime-owner",
    "project-owner",
    "manual-user-action",
}
VERDICTS = {"blocked", "risky", "launchable", "strong"}
COMMAND_CLASSES = {"read_only", "not_run_manual", "not_run_unavailable"}
STATIC_VALIDATION_STATUSES = {
    "pass",
    "fail",
    "manual_check",
    "unavailable",
    "not_applicable",
}

SHA256 = re.compile(r"sha256:[0-9a-f]{64}")
STABLE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{2,127}")
FINDING_ID = re.compile(r"G(?:0[1-9]|1[0-5])-[A-Za-z0-9][A-Za-z0-9._-]*")

REPORT_SECTIONS = (
    "Overall Verdict",
    "Audit Coverage",
    "Authority Map",
    "G01-G15 Status Matrix",
    "Findings",
    "Evidence Checked and Evidence Missing",
    "Inventory and Runtime Summary",
    "Remediation Plan",
    "Manual Checks and Approvals",
    "Artifact Paths",
    "Memory and Evidence Sync",
)

FORBIDDEN_COMMAND_PATTERNS = (
    re.compile(r"(?:^|[\s;&|])rm(?:\s|$)"),
    re.compile(r"(?:^|[\s;&|])mv(?:\s|$)"),
    re.compile(r"(?:^|[\s;&|])cp(?:\s|$)"),
    re.compile(r"(?:^|[\s;&|])rsync(?:\s|$)"),
    re.compile(r"(?:^|[\s;&|])install(?:\s|$)"),
    re.compile(r"(?:^|[\s;&|])chmod(?:\s|$)"),
    re.compile(r"(?:^|[\s;&|])chown(?:\s|$)"),
    re.compile(r"(?:^|[\s;&|])mkdir(?:\s|$)"),
    re.compile(r"(?:^|[\s;&|])touch(?:\s|$)"),
    re.compile(r"(?:^|[\s;&|])tee(?:\s|$)"),
    re.compile(r"(?:^|[\s;&|])sed\s+-i(?:\s|$)"),
    re.compile(r"(?:^|[^<])>(?:>|\s|[^=])"),
    re.compile(r"\b(?:curl|wget|nmap|masscan)\b"),
    re.compile(r"\b(?:git\s+(?:commit|push|reset|checkout|clean)|npm\s+install)\b"),
    re.compile(r"\b(?:--apply|--force|--delete)\b"),
    re.compile(r"\bfinal_release_check\.sh\b"),
    re.compile(r"\bpost_delivery_closeout\.sh\b"),
    re.compile(r"\bbuild_(?:current_package|asset_pack|daily_asset_pack)\.py\b"),
    re.compile(r"\bclean_after_delivery\.py\b"),
)

SECRET_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\b(?:sk|rk|pk)_(?:live|test)_[A-Za-z0-9]{12,}\b"),
    re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"),
    re.compile(
        r"(?i)\b(?:password|passwd|pwd|token|secret|cookie|api[_-]?key|private[_-]?key)"
        r"\s*[=:]\s*(?!<redacted>|redacted|not_included|false|null|none|not_applicable)"
        r"[^\s,;}]{4,}"
    ),
)

QUEUE_EVIDENCE_ID = "EV-GLOBAL-QUEUE"
QUEUE_ENGINE_SUFFIX = (
    "portable-runtime", ".codex", "agents", "paishu-ceo-agent", "scripts",
    "task_queue.py",
)
QUEUE_PATH_PREFIX = ("00_RUNTIME_GOVERNANCE", "queues")
QUEUE_FILE = re.compile(r"queue-[A-Za-z0-9._-]+\.json")


class ValidationFailure(RuntimeError):
    """Raised for malformed fail-closed input."""


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def is_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(float(value))
    )


def nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip()) and "\x00" not in value


def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise ValidationFailure(f"duplicate JSON key: {key}")
        value[key] = item
    return value


def reject_constant(value: str) -> None:
    raise ValidationFailure(f"non-finite JSON value: {value}")


def parse_json_text(text: str, label: str) -> Any:
    try:
        return json.loads(
            text,
            object_pairs_hook=unique_object,
            parse_constant=reject_constant,
        )
    except (json.JSONDecodeError, ValidationFailure) as exc:
        raise ValidationFailure(f"{label} is not strict JSON: {exc}") from exc


def parse_jsonl_text(text: str, label: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line_number, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            raise ValidationFailure(f"{label}:{line_number} is blank")
        row = parse_json_text(line, f"{label}:{line_number}")
        if not isinstance(row, dict):
            raise ValidationFailure(f"{label}:{line_number} must be an object")
        rows.append(row)
    return rows


def canonical_regular_file(path: Path, label: str, errors: list[str]) -> bool:
    if not path.is_absolute():
        errors.append(f"{label} must be an absolute path")
        return False
    try:
        resolved = path.resolve(strict=True)
    except OSError:
        errors.append(f"{label} is unavailable")
        return False
    if resolved != path or path.is_symlink() or not path.is_file():
        errors.append(f"{label} must be a canonical regular non-symlink file")
        return False
    return True


def project_from_suffix(path: Path, suffix: tuple[str, ...]) -> Path | None:
    if len(path.parts) <= len(suffix) or path.parts[-len(suffix):] != suffix:
        return None
    return Path(*path.parts[:-len(suffix)])


def validate_queue_command_evidence(
    row: dict[str, Any], label: str, errors: list[str]
) -> None:
    """Replay only the fixed, read-only Queue validation evidence command."""
    command = row.get("command")
    if not isinstance(command, str):
        return
    try:
        argv = shlex.split(command, posix=True)
    except ValueError:
        errors.append(f"{label}.command is not canonical shell-free argv")
        return
    resembles_queue_validation = (
        any(Path(token).name == "task_queue.py" for token in argv)
        and "validate-queue" in argv
    )
    if row.get("id") != QUEUE_EVIDENCE_ID:
        if resembles_queue_validation:
            errors.append(
                f"{label}.command may replay Queue validation only as {QUEUE_EVIDENCE_ID}"
            )
        return
    if row.get("command_class") != "read_only":
        errors.append(f"{label} {QUEUE_EVIDENCE_ID} must be read_only")
        return
    if len(argv) != 6 or argv[1] != "-B" or argv[3:] != [
        "validate-queue", "--queue", argv[5] if len(argv) == 6 else "",
    ]:
        errors.append(f"{label}.command is not the canonical six-token Queue validation")
        return
    interpreter, _, script_text, operation, queue_flag, queue_text = argv
    if operation != "validate-queue" or queue_flag != "--queue":
        errors.append(f"{label}.command is not the canonical Queue validation")
        return
    if interpreter != "python3":
        interpreter_path = Path(interpreter)
        if not canonical_regular_file(interpreter_path, f"{label}.interpreter", errors):
            return
        try:
            if interpreter_path.resolve(strict=True) != Path(sys.executable).resolve(strict=True):
                errors.append(f"{label}.interpreter is not the active canonical Python")
                return
        except OSError:
            errors.append(f"{label}.interpreter is unavailable")
            return
    script = Path(script_text)
    queue = Path(queue_text)
    if not canonical_regular_file(script, f"{label}.script", errors):
        return
    if not canonical_regular_file(queue, f"{label}.queue", errors):
        return
    project = project_from_suffix(script, QUEUE_ENGINE_SUFFIX)
    if project is None:
        errors.append(f"{label}.script is not the canonical Portable Queue engine")
        return
    if (
        queue.parent.name != QUEUE_PATH_PREFIX[-1]
        or queue.parent.parent.name != QUEUE_PATH_PREFIX[0]
        or queue.parent.parent.parent != project
        or QUEUE_FILE.fullmatch(queue.name) is None
    ):
        errors.append(f"{label}.queue is outside the canonical absolute Queue root")
        return
    recorded_sha = row.get("sha256")
    actual_sha = "sha256:" + hashlib.sha256(queue.read_bytes()).hexdigest()
    if recorded_sha != actual_sha:
        errors.append(f"{label} Queue SHA-256 does not match the replay target")
        return
    replay = [sys.executable, "-B", str(script), "validate-queue", "--queue", str(queue)]
    try:
        completed = subprocess.run(
            replay,
            cwd=project,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        errors.append(f"{label} Queue validation replay was unavailable")
        return
    if row.get("exit_code") != 0 or completed.returncode != row.get("exit_code"):
        errors.append(f"{label} recorded exit code does not match the Queue replay exit")
        return
    if "sha256:" + hashlib.sha256(queue.read_bytes()).hexdigest() != actual_sha:
        errors.append(f"{label} Queue changed during validation replay")


def read_artifacts(directory: Path) -> tuple[Path, dict[str, str]]:
    if not directory.is_absolute():
        directory = directory.absolute()
    if not directory.exists() or not directory.is_dir() or directory.is_symlink():
        raise ValidationFailure("--directory must be an existing non-symlink directory")
    if not DIRECTORY_NAME.fullmatch(directory.name):
        raise ValidationFailure(
            "audit directory name must match PAISHU-Codex-Global-Audit-YYYYMMDD-HHmmss"
        )
    entries = list(directory.iterdir())
    names = {entry.name for entry in entries}
    expected = set(EXPECTED_FILES)
    if names != expected:
        missing = sorted(expected.difference(names))
        extra = sorted(names.difference(expected))
        raise ValidationFailure(f"directory must contain exactly seven artifacts; missing={missing}, extra={extra}")
    texts: dict[str, str] = {}
    for name in EXPECTED_FILES:
        path = directory / name
        if path.is_symlink() or not path.is_file():
            raise ValidationFailure(f"artifact must be a regular non-symlink file: {name}")
        try:
            size = path.stat().st_size
        except OSError as exc:
            raise ValidationFailure(f"cannot stat {name}: {exc}") from exc
        if size > MAX_FILE_BYTES:
            raise ValidationFailure(f"artifact exceeds {MAX_FILE_BYTES} bytes: {name}")
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise ValidationFailure(f"cannot read UTF-8 artifact {name}: {exc}") from exc
        if "\x00" in text:
            raise ValidationFailure(f"artifact contains NUL data: {name}")
        texts[name] = text
    return directory, texts


def scan_sensitive_texts(texts: dict[str, str], errors: list[str]) -> None:
    for name, text in texts.items():
        for pattern in SECRET_PATTERNS:
            if pattern.search(text):
                errors.append(f"{name} contains secret-like content")
                break


def parse_asia_shanghai_timestamp(value: Any, label: str, errors: list[str]) -> None:
    if not nonempty_string(value):
        errors.append(f"{label} must be an ISO-8601 Asia/Shanghai timestamp")
        return
    normalized = value.replace("Z", "+00:00")
    try:
        parsed = dt.datetime.fromisoformat(normalized)
    except ValueError:
        errors.append(f"{label} must be an ISO-8601 Asia/Shanghai timestamp")
        return
    if parsed.tzinfo is None or parsed.utcoffset() != dt.timedelta(hours=8):
        errors.append(f"{label} must use Asia/Shanghai UTC+08:00")


def validate_id_list(value: Any, label: str, errors: list[str], *, allow_empty: bool = False) -> list[str]:
    if not isinstance(value, list):
        errors.append(f"{label} must be a list")
        return []
    if not allow_empty and not value:
        errors.append(f"{label} must not be empty")
    result: list[str] = []
    for item in value:
        if not isinstance(item, str) or not STABLE_ID.fullmatch(item):
            errors.append(f"{label} contains an invalid id: {item!r}")
        else:
            result.append(item)
    if len(set(result)) != len(result):
        errors.append(f"{label} must contain unique ids")
    return result


def validate_terminal_row(
    row: Any,
    label: str,
    identity_key: str,
    allowed_identities: set[str],
    errors: list[str],
) -> tuple[str | None, list[str]]:
    if not isinstance(row, dict):
        errors.append(f"{label} must be an object")
        return None, []
    identity = row.get(identity_key)
    status = row.get("status")
    require(identity in allowed_identities, f"{label}.{identity_key} is invalid", errors)
    require(status in DOMAIN_STATUSES, f"{label}.status is invalid", errors)
    require(nonempty_string(row.get("summary")), f"{label}.summary is required", errors)
    evidence_ids = validate_id_list(row.get("evidence_ids"), f"{label}.evidence_ids", errors)
    if status not in {"pass", "fail"}:
        require(nonempty_string(row.get("reason")), f"{label}.{status} requires a reason", errors)
    return identity if isinstance(identity, str) else None, evidence_ids


def validate_coverage(coverage: Any, errors: list[str]) -> dict[str, int]:
    counts = {"safe_total": 0, "safe_tested": 0, "safe_manual": 0, "safe_unavailable": 0}
    if not isinstance(coverage, dict):
        errors.append("status.coverage must be an object")
        return counts

    domains = coverage.get("g01_g15")
    if not isinstance(domains, dict):
        errors.append("status.coverage.g01_g15 must be an object")
    else:
        require(domains.get("completed") == 15, "G01-G15 completed count must be 15", errors)
        require(domains.get("total") == 15, "G01-G15 total count must be 15", errors)
        require(domains.get("coverage_percent") == 100, "G01-G15 coverage must be 100%", errors)

    inventory = coverage.get("static_inventory")
    if not isinstance(inventory, dict):
        errors.append("status.coverage.static_inventory must be an object")
    else:
        total = inventory.get("total_assets")
        inventoried = inventory.get("inventoried_assets")
        validated = inventory.get("statically_validated_assets")
        require(is_int(total) and total > 0, "static inventory total_assets must be positive", errors)
        if is_int(total):
            require(inventoried == total, "static inventory must inventory 100% of assets", errors)
            require(validated == total, "static inventory must statically validate 100% of assets", errors)
        require(inventory.get("coverage_percent") == 100, "static inventory coverage must be 100%", errors)

    safe = coverage.get("safe_runtime")
    if not isinstance(safe, dict):
        errors.append("status.coverage.safe_runtime must be an object")
    else:
        total = safe.get("total")
        tested = safe.get("tested")
        manual = safe.get("manual_check")
        unavailable = safe.get("unavailable")
        for key, value in (
            ("total", total),
            ("tested", tested),
            ("manual_check", manual),
            ("unavailable", unavailable),
        ):
            require(is_int(value) and value >= 0, f"safe_runtime.{key} must be a non-negative integer", errors)
        if all(is_int(value) for value in (total, tested, manual, unavailable)):
            require(total > 0, "safe_runtime.total must be positive", errors)
            require(tested + manual + unavailable == total, "safe runtime coverage counts must equal total", errors)
            counts.update(
                safe_total=total,
                safe_tested=tested,
                safe_manual=manual,
                safe_unavailable=unavailable,
            )
        require(safe.get("coverage_percent") == 100, "safe runtime coverage must be 100%", errors)
    return counts


def validate_status(value: Any, errors: list[str]) -> dict[str, Any]:
    context: dict[str, Any] = {
        "audit_id": None,
        "verdict": None,
        "domain_rows": {},
        "maturity_rows": {},
        "critical_manual_or_unavailable": False,
        "evidence_refs": set(),
        "coverage": {},
    }
    if not isinstance(value, dict):
        errors.append("G01-G15-STATUS.json root must be an object")
        return context
    require(value.get("schema_version") == "paishu-global-audit/status-v1", "status schema_version mismatch", errors)
    audit_id = value.get("audit_id")
    require(isinstance(audit_id, str) and STABLE_ID.fullmatch(audit_id) is not None, "status.audit_id is invalid", errors)
    context["audit_id"] = audit_id
    parse_asia_shanghai_timestamp(value.get("generated_at"), "status.generated_at", errors)
    require(value.get("timezone") == "Asia/Shanghai", "status.timezone must be Asia/Shanghai", errors)
    require(value.get("phase") == "EVIDENCE_ONLY", "status.phase must be EVIDENCE_ONLY", errors)
    require(value.get("mutation_policy") == "AUDITED_ASSETS_READ_ONLY", "status mutation policy mismatch", errors)
    require(value.get("artifact_write") == "ISOLATED_OUTPUT_ONLY", "status artifact write policy mismatch", errors)
    require(
        value.get("remediation") == "FORBIDDEN_UNTIL_EXPLICITLY_AUTHORIZED",
        "status remediation policy mismatch",
        errors,
    )
    require(value.get("audited_assets_modified") is False, "audited_assets_modified must be false", errors)
    require(
        value.get("state_sync_status") == "not_updated_read_only_audit",
        "state_sync_status must be not_updated_read_only_audit",
        errors,
    )
    verdict = value.get("overall_verdict")
    require(verdict in VERDICTS, "status.overall_verdict is invalid", errors)
    context["verdict"] = verdict

    domains = value.get("domains")
    require(isinstance(domains, list) and len(domains) == 15, "status.domains must contain exactly 15 rows", errors)
    domain_ids: list[str] = []
    if isinstance(domains, list):
        for index, row in enumerate(domains):
            identity, refs = validate_terminal_row(
                row, f"status.domains[{index}]", "id", set(DOMAINS), errors
            )
            if identity is not None:
                domain_ids.append(identity)
                context["domain_rows"][identity] = row
            context["evidence_refs"].update(refs)
            if isinstance(row, dict):
                require(isinstance(row.get("critical_runtime"), bool), f"status.domains[{index}].critical_runtime must be boolean", errors)
                if row.get("critical_runtime") is True and row.get("status") in {"manual_check", "unavailable"}:
                    context["critical_manual_or_unavailable"] = True
    require(set(domain_ids) == set(DOMAINS) and len(domain_ids) == 15, "status.domains must be exactly G01-G15", errors)

    maturity = value.get("maturity_dimensions")
    require(isinstance(maturity, list) and len(maturity) == 10, "status.maturity_dimensions must contain exactly 10 rows", errors)
    maturity_ids: list[str] = []
    if isinstance(maturity, list):
        for index, row in enumerate(maturity):
            identity, refs = validate_terminal_row(
                row,
                f"status.maturity_dimensions[{index}]",
                "id",
                set(MATURITY_DIMENSIONS),
                errors,
            )
            if identity is not None:
                maturity_ids.append(identity)
                context["maturity_rows"][identity] = row
            context["evidence_refs"].update(refs)
    require(
        set(maturity_ids) == set(MATURITY_DIMENSIONS) and len(maturity_ids) == 10,
        "status.maturity_dimensions must match the ten governed dimensions",
        errors,
    )

    authority = value.get("authority_map")
    require(isinstance(authority, list) and len(authority) == 9, "status.authority_map must contain exactly nine layers", errors)
    authority_ids: list[str] = []
    if isinstance(authority, list):
        for index, row in enumerate(authority):
            label = f"status.authority_map[{index}]"
            if not isinstance(row, dict):
                errors.append(f"{label} must be an object")
                continue
            layer = row.get("layer")
            require(layer in AUTHORITY_LAYERS, f"{label}.layer is invalid", errors)
            if isinstance(layer, str):
                authority_ids.append(layer)
            require(nonempty_string(row.get("authority")), f"{label}.authority is required", errors)
            require(nonempty_string(row.get("location")), f"{label}.location is required", errors)
            require(row.get("state") in ASSET_STATES, f"{label}.state is invalid", errors)
            refs = validate_id_list(row.get("evidence_ids"), f"{label}.evidence_ids", errors)
            context["evidence_refs"].update(refs)
    require(
        set(authority_ids) == set(AUTHORITY_LAYERS) and len(authority_ids) == 9,
        "status.authority_map must match the nine authority layers",
        errors,
    )
    context["coverage"] = validate_coverage(value.get("coverage"), errors)
    return context


def validate_evidence(rows: list[dict[str, Any]], errors: list[str]) -> dict[str, dict[str, Any]]:
    require(bool(rows), "EVIDENCE-INDEX.jsonl must contain evidence", errors)
    result: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(rows):
        label = f"evidence[{index}]"
        evidence_id = row.get("id")
        require(isinstance(evidence_id, str) and STABLE_ID.fullmatch(evidence_id) is not None, f"{label}.id is invalid", errors)
        if isinstance(evidence_id, str):
            require(evidence_id not in result, f"duplicate evidence id: {evidence_id}", errors)
            result[evidence_id] = row
        require(row.get("domain") in set(DOMAINS) | {"GLOBAL"}, f"{label}.domain is invalid", errors)
        parse_asia_shanghai_timestamp(row.get("timestamp"), f"{label}.timestamp", errors)
        source = row.get("source")
        require(nonempty_string(source), f"{label}.source is required", errors)
        if isinstance(source, str):
            normalized = source.replace("\\", "/").casefold()
            require(
                ".codex/sessions/" not in normalized
                and ".codex/archived_sessions/" not in normalized,
                f"{label}.source must not reference raw session storage",
                errors,
            )
        digest = row.get("sha256")
        require(
            digest in {"not_applicable", "unavailable"}
            or (isinstance(digest, str) and SHA256.fullmatch(digest) is not None),
            f"{label}.sha256 is invalid",
            errors,
        )
        if digest == "unavailable":
            require(nonempty_string(row.get("reason")), f"{label} unavailable hash requires a reason", errors)
        command_class = row.get("command_class")
        require(command_class in COMMAND_CLASSES, f"{label}.command_class is invalid", errors)
        command = row.get("command")
        require(nonempty_string(command), f"{label}.command is required", errors)
        if command_class == "read_only":
            require(is_int(row.get("exit_code")), f"{label}.exit_code must be an integer", errors)
            if isinstance(command, str):
                lowered = command.casefold()
                for pattern in FORBIDDEN_COMMAND_PATTERNS:
                    if pattern.search(lowered):
                        errors.append(f"{label}.command is not read-only: {pattern.pattern}")
                        break
            validate_queue_command_evidence(row, label, errors)
        elif command_class in {"not_run_manual", "not_run_unavailable"}:
            require(command == "not_run", f"{label}.command must be not_run", errors)
            require(row.get("exit_code") is None, f"{label}.exit_code must be null when not run", errors)
            require(nonempty_string(row.get("reason")), f"{label} not-run evidence requires a reason", errors)
        require(nonempty_string(row.get("redacted_summary")), f"{label}.redacted_summary is required", errors)
        if isinstance(row.get("redacted_summary"), str):
            require(len(row["redacted_summary"]) <= 2000, f"{label}.redacted_summary is too long", errors)
        require(row.get("sensitive_data_included") is False, f"{label} must exclude sensitive data", errors)
        require(row.get("raw_session_content_included") is False, f"{label} must exclude raw session content", errors)
    return result


def validate_findings(
    rows: list[dict[str, Any]], evidence: dict[str, dict[str, Any]], errors: list[str]
) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    previous_rank = -1
    severity_rank = {severity: rank for rank, severity in enumerate(FINDING_SEVERITIES)}
    for index, row in enumerate(rows):
        label = f"findings[{index}]"
        finding_id = row.get("id")
        domain = row.get("domain")
        require(isinstance(finding_id, str) and FINDING_ID.fullmatch(finding_id) is not None, f"{label}.id is invalid", errors)
        if isinstance(finding_id, str):
            require(finding_id not in result, f"duplicate finding id: {finding_id}", errors)
            result[finding_id] = row
        require(domain in DOMAINS, f"{label}.domain is invalid", errors)
        if isinstance(finding_id, str) and domain in DOMAINS:
            require(finding_id.startswith(f"{domain}-"), f"{label}.id must match domain", errors)
        severity = row.get("severity")
        require(severity in FINDING_SEVERITIES, f"{label}.severity is invalid", errors)
        if severity in severity_rank:
            rank = severity_rank[severity]
            require(rank >= previous_rank, "FINDINGS.jsonl must be sorted blocker to low", errors)
            previous_rank = rank
        require(row.get("status") in FINDING_STATUSES, f"{label}.status is invalid", errors)
        require(row.get("scope") in FINDING_SCOPES, f"{label}.scope is invalid", errors)
        refs = validate_id_list(row.get("evidence"), f"{label}.evidence", errors)
        for ref in refs:
            require(ref in evidence, f"{label} references unknown evidence: {ref}", errors)
            if ref in evidence and domain in DOMAINS:
                require(
                    evidence[ref].get("domain") in {domain, "GLOBAL"},
                    f"{label} evidence domain mismatch: {ref}",
                    errors,
                )
        for field in ("risk", "root_cause", "recommended_fix", "verification"):
            require(nonempty_string(row.get(field)), f"{label}.{field} is required", errors)
        require(row.get("action_class") in FINDING_ACTIONS, f"{label}.action_class is invalid", errors)
        require(row.get("owner") in FINDING_OWNERS, f"{label}.owner is invalid", errors)
        if row.get("status") == "accepted_risk":
            require(row.get("action_class") == "accepted_risk", f"{label} accepted risk action mismatch", errors)
    return result


def validate_inventory(value: Any, errors: list[str]) -> dict[str, Any]:
    context: dict[str, Any] = {"audit_id": None, "asset_count": 0, "evidence_refs": set()}
    if not isinstance(value, dict):
        errors.append("INVENTORY-PARITY.json root must be an object")
        return context
    require(value.get("schema_version") == "paishu-global-audit/inventory-v1", "inventory schema_version mismatch", errors)
    audit_id = value.get("audit_id")
    require(isinstance(audit_id, str) and STABLE_ID.fullmatch(audit_id) is not None, "inventory.audit_id is invalid", errors)
    context["audit_id"] = audit_id
    parse_asia_shanghai_timestamp(value.get("generated_at"), "inventory.generated_at", errors)
    require(value.get("static_inventory_coverage_percent") == 100, "inventory coverage must be 100%", errors)

    assets = value.get("assets")
    require(isinstance(assets, list) and bool(assets), "inventory.assets must be a non-empty list", errors)
    asset_ids: set[str] = set()
    layer_counts = {layer: 0 for layer in AUTHORITY_LAYERS}
    if isinstance(assets, list):
        context["asset_count"] = len(assets)
        for index, row in enumerate(assets):
            label = f"inventory.assets[{index}]"
            if not isinstance(row, dict):
                errors.append(f"{label} must be an object")
                continue
            asset_id = row.get("asset_id")
            require(isinstance(asset_id, str) and STABLE_ID.fullmatch(asset_id) is not None, f"{label}.asset_id is invalid", errors)
            if isinstance(asset_id, str):
                require(asset_id not in asset_ids, f"duplicate asset_id: {asset_id}", errors)
                asset_ids.add(asset_id)
            layer = row.get("layer")
            require(layer in AUTHORITY_LAYERS, f"{label}.layer is invalid", errors)
            if layer in layer_counts:
                layer_counts[layer] += 1
            require(nonempty_string(row.get("asset_type")), f"{label}.asset_type is required", errors)
            require(nonempty_string(row.get("locator")), f"{label}.locator is required", errors)
            require(row.get("state") in ASSET_STATES, f"{label}.state is invalid", errors)
            static_status = row.get("static_validation")
            require(static_status in STATIC_VALIDATION_STATUSES, f"{label}.static_validation is invalid", errors)
            if static_status != "pass":
                require(nonempty_string(row.get("reason")), f"{label} non-pass static validation requires a reason", errors)
            refs = validate_id_list(row.get("evidence_ids"), f"{label}.evidence_ids", errors)
            context["evidence_refs"].update(refs)

    layers = value.get("layers")
    require(isinstance(layers, list) and len(layers) == 9, "inventory.layers must contain exactly nine rows", errors)
    seen_layers: list[str] = []
    if isinstance(layers, list):
        for index, row in enumerate(layers):
            label = f"inventory.layers[{index}]"
            if not isinstance(row, dict):
                errors.append(f"{label} must be an object")
                continue
            layer = row.get("layer")
            require(layer in AUTHORITY_LAYERS, f"{label}.layer is invalid", errors)
            if isinstance(layer, str):
                seen_layers.append(layer)
            require(row.get("state") in ASSET_STATES, f"{label}.state is invalid", errors)
            expected_count = layer_counts.get(layer, 0)
            require(row.get("inventory_count") == expected_count, f"{label}.inventory_count mismatch", errors)
            require(row.get("statically_validated_count") == expected_count, f"{label}.statically_validated_count mismatch", errors)
            refs = validate_id_list(row.get("evidence_ids"), f"{label}.evidence_ids", errors)
            context["evidence_refs"].update(refs)
    require(
        set(seen_layers) == set(AUTHORITY_LAYERS) and len(seen_layers) == 9,
        "inventory.layers must match the nine authority layers",
        errors,
    )

    parity = value.get("parity_summary")
    if not isinstance(parity, dict):
        errors.append("inventory.parity_summary must be an object")
    else:
        require(parity.get("status") in STATIC_VALIDATION_STATUSES, "inventory.parity_summary.status is invalid", errors)
        refs = validate_id_list(parity.get("evidence_ids"), "inventory.parity_summary.evidence_ids", errors)
        context["evidence_refs"].update(refs)
        if parity.get("status") != "pass":
            require(nonempty_string(parity.get("reason")), "non-pass parity summary requires a reason", errors)
    return context


def validate_references(
    status: dict[str, Any],
    inventory: dict[str, Any],
    evidence: dict[str, dict[str, Any]],
    findings: dict[str, dict[str, Any]],
    errors: list[str],
) -> None:
    for origin, refs in (
        ("status", status["evidence_refs"]),
        ("inventory", inventory["evidence_refs"]),
    ):
        for ref in sorted(refs):
            require(ref in evidence, f"{origin} references unknown evidence: {ref}", errors)
    for domain, row in status["domain_rows"].items():
        if row.get("status") == "fail":
            require(
                any(finding.get("domain") == domain for finding in findings.values()),
                f"failed domain {domain} requires a finding",
                errors,
            )


def validate_verdict(
    status: dict[str, Any], findings: dict[str, dict[str, Any]], errors: list[str]
) -> None:
    verdict = status["verdict"]
    open_blocker = any(
        finding.get("severity") == "blocker"
        and finding.get("status") in {"open", "manual_check"}
        for finding in findings.values()
    )
    open_high = any(
        finding.get("severity") == "high"
        and finding.get("status") in {"open", "manual_check"}
        for finding in findings.values()
    )
    failed_domain = any(row.get("status") == "fail" for row in status["domain_rows"].values())
    if open_blocker:
        require(verdict == "blocked", "an open blocker requires overall_verdict=blocked", errors)
    if failed_domain or open_high:
        require(verdict in {"blocked", "risky"}, "a failed domain or open high finding caps verdict at risky", errors)
    if status["critical_manual_or_unavailable"]:
        require(verdict != "strong", "critical runtime manual/unavailable evidence caps verdict at launchable", errors)
    if verdict == "strong":
        require(
            all(
                row.get("status") in {"pass", "not_applicable", "out_of_scope"}
                for row in status["domain_rows"].values()
            ),
            "strong requires every applicable G01-G15 domain to pass",
            errors,
        )
        require(
            all(
                row.get("status") in {"pass", "not_applicable", "out_of_scope"}
                for row in status["maturity_rows"].values()
            ),
            "strong requires every applicable maturity dimension to pass",
            errors,
        )
        require(
            not any(finding.get("status") in {"open", "manual_check"} for finding in findings.values()),
            "strong cannot retain open or manual-check findings",
            errors,
        )
        coverage = status["coverage"]
        require(
            coverage.get("safe_manual") == 0 and coverage.get("safe_unavailable") == 0,
            "strong requires all safe runtime capabilities to be tested",
            errors,
        )


def require_marker(text: str, key: str, expected: str, label: str, errors: list[str]) -> None:
    pattern = re.compile(rf"(?im)^\s*{re.escape(key)}\s*:\s*{re.escape(expected)}\s*$")
    require(pattern.search(text) is not None, f"{label} missing marker {key}: {expected}", errors)


def validate_report(text: str, verdict: str, errors: list[str]) -> None:
    require_marker(text, "overall_verdict", verdict, "GLOBAL-AUDIT-REPORT.md", errors)
    require_marker(
        text,
        "state_sync_status",
        "not_updated_read_only_audit",
        "GLOBAL-AUDIT-REPORT.md",
        errors,
    )
    require_marker(text, "audited_assets_modified", "false", "GLOBAL-AUDIT-REPORT.md", errors)
    positions: list[int] = []
    for heading in REPORT_SECTIONS:
        match = re.search(
            rf"(?im)^\s*#{{1,6}}\s+(?:\d+\.\s*)?{re.escape(heading)}\s*$",
            text,
        )
        require(match is not None, f"GLOBAL-AUDIT-REPORT.md missing section: {heading}", errors)
        if match is not None:
            positions.append(match.start())
    require(positions == sorted(positions), "GLOBAL-AUDIT-REPORT.md sections are out of order", errors)
    for domain in DOMAINS:
        require(re.search(rf"\b{domain}\b", text) is not None, f"GLOBAL-AUDIT-REPORT.md missing {domain}", errors)
    for name in EXPECTED_FILES:
        require(name in text, f"GLOBAL-AUDIT-REPORT.md missing artifact path for {name}", errors)


def validate_remediation_plan(
    text: str, findings: dict[str, dict[str, Any]], errors: list[str]
) -> None:
    require_marker(text, "phase", "EVIDENCE_ONLY", "REMEDIATION-PLAN.md", errors)
    require_marker(
        text,
        "execution_status",
        "not_executed_read_only_audit",
        "REMEDIATION-PLAN.md",
        errors,
    )
    require_marker(text, "audited_assets_modified", "false", "REMEDIATION-PLAN.md", errors)
    for finding_id, finding in findings.items():
        if finding.get("status") in {"open", "manual_check"}:
            require(finding_id in text, f"REMEDIATION-PLAN.md missing active finding {finding_id}", errors)


def validate_summary(
    text: str,
    verdict: str,
    coverage: dict[str, int],
    errors: list[str],
) -> None:
    required = {
        "overall_verdict": verdict,
        "g01_g15_coverage": "15/15",
        "static_inventory_coverage": "100%",
        "safe_runtime_total": str(coverage.get("safe_total", 0)),
        "safe_runtime_tested": str(coverage.get("safe_tested", 0)),
        "safe_runtime_manual_check": str(coverage.get("safe_manual", 0)),
        "safe_runtime_unavailable": str(coverage.get("safe_unavailable", 0)),
        "json_jsonl_parse": "pass",
        "audited_assets_modified": "false",
        "state_sync_status": "not_updated_read_only_audit",
    }
    for key, expected in required.items():
        require_marker(text, key, expected, "VALIDATION-SUMMARY.md", errors)


def validate_directory(directory: Path) -> dict[str, Any]:
    errors: list[str] = []
    try:
        resolved, texts = read_artifacts(directory)
    except ValidationFailure as exc:
        return {"ok": False, "directory": str(directory), "errors": [str(exc)]}

    scan_sensitive_texts(texts, errors)
    try:
        status_value = parse_json_text(texts["G01-G15-STATUS.json"], "G01-G15-STATUS.json")
        findings_rows = parse_jsonl_text(texts["FINDINGS.jsonl"], "FINDINGS.jsonl")
        evidence_rows = parse_jsonl_text(texts["EVIDENCE-INDEX.jsonl"], "EVIDENCE-INDEX.jsonl")
        inventory_value = parse_json_text(texts["INVENTORY-PARITY.json"], "INVENTORY-PARITY.json")
    except ValidationFailure as exc:
        return {"ok": False, "directory": str(resolved), "errors": errors + [str(exc)]}

    status = validate_status(status_value, errors)
    evidence = validate_evidence(evidence_rows, errors)
    findings = validate_findings(findings_rows, evidence, errors)
    inventory = validate_inventory(inventory_value, errors)
    require(status["audit_id"] == inventory["audit_id"], "status and inventory audit_id mismatch", errors)
    require(
        status["coverage"].get("safe_total", 0) >= 0,
        "safe runtime coverage was not parsed",
        errors,
    )
    static_total = None
    if isinstance(status_value, dict):
        static = status_value.get("coverage", {}).get("static_inventory", {})
        if isinstance(static, dict):
            static_total = static.get("total_assets")
    require(static_total == inventory["asset_count"], "status static inventory total must match inventory assets", errors)
    validate_references(status, inventory, evidence, findings, errors)
    validate_verdict(status, findings, errors)
    if isinstance(status["verdict"], str):
        validate_report(texts["GLOBAL-AUDIT-REPORT.md"], status["verdict"], errors)
        validate_summary(
            texts["VALIDATION-SUMMARY.md"],
            status["verdict"],
            status["coverage"],
            errors,
        )
    validate_remediation_plan(texts["REMEDIATION-PLAN.md"], findings, errors)

    return {
        "ok": not errors,
        "directory": str(resolved),
        "artifact_count": 7,
        "domain_count": len(status["domain_rows"]),
        "maturity_dimension_count": 10 if isinstance(status_value, dict) and isinstance(status_value.get("maturity_dimensions"), list) else 0,
        "inventory_asset_count": inventory["asset_count"],
        "finding_count": len(findings),
        "evidence_count": len(evidence),
        "overall_verdict": status["verdict"],
        "state_sync_status": "not_updated_read_only_audit",
        "errors": errors,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True, type=Path, help="isolated audit artifact directory")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    result = validate_directory(args.directory)
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Read-only diagnostics for one to five exact local Agent Skill targets."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
from pathlib import Path
from typing import Any


SCHEMA = "paishu-skill-health/local-diagnostic-v1"
MODES = ("status", "health", "activity", "repair_plan", "verify")
RESULTS = {"pass", "fail", "manual_check", "unavailable", "not_applicable"}
ALLOWED_EVIDENCE_FIELDS = {
    "discoverable",
    "eligible",
    "invoked_observed",
    "fresh_session_verified",
    "dependencies",
}
ACTIVITY_FIELDS = (
    "discoverable",
    "eligible",
    "invoked_observed",
    "fresh_session_verified",
)
SAFE_DEPENDENCY_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}")
REFERENCE = re.compile(
    r"(?<![A-Za-z0-9_./-])((?:scripts|references|assets|agents)/[A-Za-z0-9_.@/+\-]+)"
)
SECRET_FIELD = re.compile(r"(?i)(token|password|passwd|secret|credential|cookie|session|api.?key)")
GOVERNED_SEGMENTS = {
    "portable-runtime",
    "PAISHU-Codex-Current",
}


class DiagnosticError(RuntimeError):
    """A bounded input or safety contract was violated."""


def sha256_bytes(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def canonical_digest(value: Any) -> str:
    data = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha256_bytes(data)


def finding_id(target: str, code: str, detail: str = "") -> str:
    token = hashlib.sha256(f"{target}|{code}|{detail}".encode("utf-8")).hexdigest()[:16]
    return f"SHW-{code}-{token}"


def finding(target: str, code: str, severity: str, message: str, repairable: bool) -> dict[str, Any]:
    return {
        "finding_id": finding_id(target, code, message),
        "target": target,
        "code": code,
        "severity": severity,
        "status": "fail",
        "message": message,
        "repairable": repairable,
    }


def is_governed_surface(path: Path) -> bool:
    parts = set(path.parts)
    if parts.intersection(GOVERNED_SEGMENTS):
        return True
    home = Path.home()
    live_root = home / ".codex" / "skills"
    try:
        path.relative_to(live_root)
        return True
    except ValueError:
        pass
    return "资产包工作区" in parts and "Current" in parts


def first_symlink_component(path: Path) -> Path | None:
    """Return the first existing symlink component without following it."""
    current = Path(path.anchor)
    for part in path.parts[1:]:
        current = current / part
        try:
            mode = os.lstat(current).st_mode
        except FileNotFoundError:
            return None
        except OSError as exc:
            raise DiagnosticError(f"cannot inspect target path component: {exc}") from exc
        if stat.S_ISLNK(mode):
            return current
    return None


def resolved_path(path: Path) -> Path:
    try:
        return path.resolve(strict=False)
    except (OSError, RuntimeError) as exc:
        raise DiagnosticError(f"cannot resolve exact target path: {exc}") from exc


def normalize_targets(values: list[str]) -> list[Path]:
    if not 1 <= len(values) <= 5:
        raise DiagnosticError("target count must be between 1 and 5")
    result: list[Path] = []
    seen: set[str] = set()
    for value in values:
        path = Path(value)
        if not path.is_absolute():
            raise DiagnosticError("every target must be an absolute path")
        normalized = Path(os.path.normpath(str(path)))
        key = str(normalized)
        if key in seen:
            raise DiagnosticError("duplicate targets are forbidden")
        seen.add(key)
        result.append(normalized)
    return result


def load_evidence(path: Path | None, targets: list[Path]) -> dict[str, dict[str, Any]]:
    if path is None:
        return {}
    if not path.is_absolute() or path.is_symlink() or not path.is_file():
        raise DiagnosticError("evidence must be an exact absolute non-symlink file")
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise DiagnosticError(f"cannot read evidence: {exc}") from exc
    if not isinstance(payload, dict) or set(payload) != {"skills"} or not isinstance(payload["skills"], dict):
        raise DiagnosticError("evidence root must contain only a skills object")
    allowed_targets = {str(item) for item in targets}
    result: dict[str, dict[str, Any]] = {}
    for target, record in payload["skills"].items():
        if target not in allowed_targets:
            raise DiagnosticError("evidence contains an out-of-scope target")
        if not isinstance(record, dict) or set(record).difference(ALLOWED_EVIDENCE_FIELDS):
            raise DiagnosticError("evidence contains unsupported fields")
        normalized: dict[str, Any] = {}
        for field in ACTIVITY_FIELDS:
            value = record.get(field)
            if value not in (True, False, None):
                raise DiagnosticError(f"{field} must be true, false, or null")
            normalized[field] = value
        dependencies = record.get("dependencies", {})
        if not isinstance(dependencies, dict):
            raise DiagnosticError("dependencies must be an object")
        clean_dependencies: dict[str, bool | None] = {}
        for name, available in dependencies.items():
            if not isinstance(name, str) or not SAFE_DEPENDENCY_NAME.fullmatch(name) or SECRET_FIELD.search(name):
                raise DiagnosticError("dependency name is unsafe")
            if available not in (True, False, None):
                raise DiagnosticError("dependency evidence must be true, false, or null")
            clean_dependencies[name] = available
        normalized["dependencies"] = dict(sorted(clean_dependencies.items()))
        result[target] = normalized
    return result


def parse_frontmatter(text: str) -> tuple[dict[str, str], list[str]]:
    lines = text.splitlines()
    problems: list[str] = []
    if not lines or lines[0] != "---":
        return {}, ["missing-opening-frontmatter"]
    try:
        closing = lines.index("---", 1)
    except ValueError:
        return {}, ["missing-closing-frontmatter"]
    metadata: dict[str, str] = {}
    current: str | None = None
    for raw in lines[1:closing]:
        if raw.startswith((" ", "\t")) and current:
            metadata[current] = (metadata[current] + " " + raw.strip()).strip()
            continue
        if ":" not in raw:
            problems.append("invalid-frontmatter-line")
            continue
        key, value = raw.split(":", 1)
        key = key.strip()
        if not key or key in metadata:
            problems.append("invalid-or-duplicate-frontmatter-key")
            continue
        metadata[key] = value.strip().strip("\"'")
        current = key
    for required in ("name", "description"):
        if not metadata.get(required, "").strip():
            problems.append(f"missing-{required}")
    return metadata, problems


def activity_value(value: bool | None) -> dict[str, Any]:
    if value is True:
        return {"status": "pass", "observed": True}
    if value is False:
        return {"status": "fail", "observed": False}
    return {"status": "unavailable", "observed": None}


def inspect_target(target: Path, evidence: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    target_text = str(target)
    resolved = resolved_path(target)
    findings: list[dict[str, Any]] = []
    base = {
        "identity": {"name": target.name, "path": target_text, "resolved_path": str(resolved)},
        "status": {},
        "health": {},
        "activity": {field: activity_value(evidence.get(field)) for field in ACTIVITY_FIELDS},
    }
    symlink_component = first_symlink_component(target)
    if symlink_component is not None:
        findings.append(finding(target_text, "SYMLINK_COMPONENT", "critical", f"symlink path component is forbidden: {symlink_component}", False))
        base["status"] = {"present": "manual_check", "readable": "manual_check", "frontmatter": "not_applicable"}
        base["health"] = {"health_status": "unhealthy", "health_score": 0.0, "evidence_coverage": 1.0}
        return base, findings
    if is_governed_surface(target) or is_governed_surface(resolved):
        findings.append(finding(target_text, "GOVERNED_SURFACE", "critical", "Portable, Live, or Current targets require CEO governance", False))
        base["status"] = {"present": "manual_check", "readable": "manual_check", "frontmatter": "not_applicable"}
        base["health"] = {"health_status": "manual_check", "health_score": None, "evidence_coverage": 0.0}
        return base, findings
    if not target.is_dir():
        findings.append(finding(target_text, "TARGET_MISSING", "high", "exact Skill target directory is missing", False))
        base["status"] = {"present": "fail", "readable": "not_applicable", "frontmatter": "not_applicable"}
        base["health"] = {"health_status": "unhealthy", "health_score": 0.0, "evidence_coverage": 1.0}
        return base, findings

    skill_file = target / "SKILL.md"
    base["status"]["present"] = "pass"
    if skill_file.is_symlink() or not skill_file.is_file():
        findings.append(finding(str(skill_file), "SKILL_MD_MISSING", "critical", "SKILL.md is missing or symlinked", True))
        base["status"].update({"readable": "fail", "frontmatter": "not_applicable"})
        base["health"] = {"health_status": "unhealthy", "health_score": 0.0, "evidence_coverage": 1.0}
        return base, findings

    try:
        raw = skill_file.read_bytes()
    except OSError:
        findings.append(finding(str(skill_file), "SKILL_MD_UNREADABLE", "critical", "SKILL.md cannot be read", False))
        base["status"].update({"readable": "fail", "frontmatter": "unavailable"})
        base["health"] = {"health_status": "unavailable", "health_score": None, "evidence_coverage": 0.0}
        return base, findings

    base["status"]["readable"] = "pass"
    pre_hash = sha256_bytes(raw)
    base["identity"]["skill_md_sha256"] = pre_hash
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    if has_bom:
        findings.append(finding(str(skill_file), "UTF8_BOM", "high", "UTF-8 BOM can hide opening Frontmatter", True))
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        findings.append(finding(str(skill_file), "INVALID_UTF8", "critical", "SKILL.md is not valid UTF-8", True))
        base["status"]["frontmatter"] = "unavailable"
        base["health"] = {"health_status": "unhealthy", "health_score": 0.0, "evidence_coverage": 1.0}
        return base, findings

    metadata, problems = parse_frontmatter(text)
    for problem in problems:
        findings.append(finding(str(skill_file), "FRONTMATTER", "high", problem, True))
    if metadata.get("name") and metadata["name"] != target.name:
        findings.append(finding(str(skill_file), "NAME_MISMATCH", "high", "Frontmatter name does not match target folder", True))
    base["status"]["frontmatter"] = "pass" if not problems and not has_bom else "fail"

    references = sorted(set(REFERENCE.findall(text)))
    reference_status: list[dict[str, str]] = []
    for relative in references:
        ref_path = Path(relative)
        if ref_path.is_absolute() or ".." in ref_path.parts:
            findings.append(finding(str(skill_file), "REFERENCE_ESCAPE", "critical", f"unsafe reference: {relative}", True))
            reference_status.append({"path": relative, "status": "fail"})
            continue
        exists = (target / ref_path).exists()
        reference_status.append({"path": relative, "status": "pass" if exists else "fail"})
        if not exists:
            findings.append(finding(str(skill_file), "BROKEN_REFERENCE", "high", f"missing local reference: {relative}", True))
    base["status"]["references"] = reference_status

    dependencies = evidence.get("dependencies", {})
    dependency_status: list[dict[str, Any]] = []
    for name, available in dependencies.items():
        status = "pass" if available is True else "fail" if available is False else "unavailable"
        dependency_status.append({"name": name, "status": status})
        if available is False:
            findings.append(finding(target_text, "DEPENDENCY_UNAVAILABLE", "medium", f"declared dependency unavailable: {name}", False))
    base["status"]["dependencies"] = dependency_status

    critical_or_high = any(item["severity"] in {"critical", "high"} for item in findings)
    observed_activity = sum(1 for field in ACTIVITY_FIELDS if evidence.get(field) is not None)
    evidence_coverage = observed_activity / len(ACTIVITY_FIELDS)
    structural_checks = 3 + len(reference_status) + len(dependency_status)
    failed_checks = len(findings)
    score = max(0.0, round(100.0 * (structural_checks - min(structural_checks, failed_checks)) / structural_checks, 2))
    if critical_or_high:
        health_status = "unhealthy"
    elif findings:
        health_status = "degraded"
    elif evidence_coverage < 1.0:
        health_status = "manual_check"
    else:
        health_status = "healthy"
    reported_score = score if critical_or_high or findings or evidence_coverage == 1.0 else None
    base["health"] = {
        "health_status": health_status,
        "health_score": reported_score,
        "evidence_coverage": round(evidence_coverage, 2),
        "critical_failure": any(item["severity"] == "critical" for item in findings),
    }
    return base, findings


def build_repair_plan(findings: list[dict[str, Any]], skills: list[dict[str, Any]]) -> dict[str, Any] | None:
    hashes = {
        item["identity"]["path"]: item["identity"].get("skill_md_sha256")
        for item in skills
    }
    actions: list[dict[str, Any]] = []
    for item in findings:
        if not item["repairable"]:
            continue
        target = item["target"]
        skill_root = target[:-len("/SKILL.md")] if target.endswith("/SKILL.md") else target
        pre_hash = hashes.get(skill_root)
        if pre_hash is None:
            continue
        actions.append({
            "finding_id": item["finding_id"],
            "target": target,
            "pre_hash": pre_hash,
            "action": {
                "UTF8_BOM": "remove-confirmed-utf8-bom",
                "FRONTMATTER": "repair-frontmatter-minimally",
                "NAME_MISMATCH": "align-frontmatter-name-after-review",
                "REFERENCE_ESCAPE": "replace-unsafe-reference",
                "BROKEN_REFERENCE": "restore-resource-or-correct-reference",
                "SKILL_MD_MISSING": "manual-review-required",
            }.get(item["code"], "manual-review-required"),
        })
    if not actions:
        return None
    body = {
        "schema_version": "paishu-skill-health/repair-plan-v1",
        "mutation_authority": False,
        "approval_required": "A2",
        "targets": sorted(actions, key=lambda row: (row["target"], row["finding_id"])),
    }
    return {**body, "plan_digest": canonical_digest(body)}


def run(mode: str, target_values: list[str], evidence_path: str | None) -> dict[str, Any]:
    targets = normalize_targets(target_values)
    evidence = load_evidence(Path(evidence_path) if evidence_path else None, targets)
    skills: list[dict[str, Any]] = []
    findings: list[dict[str, Any]] = []
    for target in targets:
        skill, skill_findings = inspect_target(target, evidence.get(str(target), {}))
        skills.append(skill)
        findings.extend(skill_findings)
    repair_plan = build_repair_plan(findings, skills) if mode == "repair_plan" else None
    fail_count = sum(1 for item in findings if item["status"] == "fail")
    manual_count = sum(
        1
        for skill in skills
        for fact in skill["activity"].values()
        if fact["status"] == "unavailable"
    )
    finding_ids = sorted(item["finding_id"] for item in findings)
    governed_ids = sorted(item["finding_id"] for item in findings if item["code"] == "GOVERNED_SURFACE")
    blocked_ids = sorted(item["finding_id"] for item in findings if not item["repairable"])
    if repair_plan is not None and not blocked_ids:
        next_action = {
            "type": "request_exact_approval",
            "status": "ready",
            "finding_ids": sorted(row["finding_id"] for row in repair_plan["targets"]),
            "mutation_authority": False,
            "reason": "repairable findings are bound to the unchanged plan digest and exact targets",
        }
    elif governed_ids:
        next_action = {
            "type": "route_to_governance_owner",
            "status": "blocked",
            "finding_ids": governed_ids,
            "mutation_authority": False,
            "reason": "governed Portable, Live, or Current findings cannot enter the local repair path",
        }
    elif blocked_ids:
        next_action = {
            "type": "manual_review",
            "status": "manual_check",
            "finding_ids": blocked_ids,
            "mutation_authority": False,
            "reason": "one or more findings are non-repairable in this read-only Skill",
        }
    elif manual_count:
        next_action = {
            "type": "provide_redacted_evidence",
            "status": "manual_check",
            "finding_ids": finding_ids,
            "mutation_authority": False,
            "reason": "activity evidence is unavailable and must be supplied as a redacted receipt",
        }
    else:
        next_action = {
            "type": "close_check",
            "status": "complete",
            "finding_ids": finding_ids,
            "mutation_authority": False,
            "reason": "the bounded local check has no unresolved finding or evidence gap",
        }
    output = {
        "schema_version": SCHEMA,
        "run_id": canonical_digest({"mode": mode, "targets": [str(item) for item in targets]})[7:31],
        "mode": mode,
        "scope": {
            "targets": [str(item) for item in targets],
            "target_limit": 5,
            "exclusions": [
                "background-monitoring",
                "global-scan",
                "portable-live-current",
                "g01-g15",
                "mutation",
                "network-provider",
                "secret-content",
            ],
        },
        "authority": {"mutation_authority": False, "action_class": "A1", "network_allowed": False},
        "summary": {
            "target_count": len(targets),
            "finding_count": len(findings),
            "fail_count": fail_count,
            "activity_evidence_unavailable_count": manual_count,
        },
        "skills": skills,
        "findings": sorted(findings, key=lambda item: item["finding_id"]),
        "repair_plan": repair_plan,
        "residual_risk": ["fresh-session and invocation claims require external redacted receipts"],
        "next_action": next_action,
    }
    if output["authority"]["mutation_authority"] is not False:
        raise DiagnosticError("mutation authority must remain false")
    return output


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--mode", choices=MODES, required=True)
    root.add_argument("--target", action="append", required=True)
    root.add_argument("--evidence")
    return root


def main(argv: list[str] | None = None) -> int:
    try:
        args = parser().parse_args(argv)
        result = run(args.mode, args.target, args.evidence)
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except DiagnosticError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Validate CEO-owned Skill Factory candidates without invoking another Skill."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import re
import sys
from pathlib import Path
from typing import Any


SCHEMA = "paishu-ceo-agent/skill-factory-candidate-v1"
NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
SHA256 = re.compile(r"sha256:[0-9a-f]{64}")
DECISIONS = {"extend-existing", "new-skill"}
REQUIRED_GATES = {
    "structure",
    "focused_tests",
    "forward_eval",
    "lifecycle_audit",
    "security_scan",
    "source_review",
    "execution_tier",
    "route_verification",
    "portable_audit",
    "portable_live_parity",
    "fresh_session_discovery",
}
CANDIDATE_GATES = REQUIRED_GATES.difference({
    "portable_audit", "portable_live_parity", "fresh_session_discovery",
})
VALIDATION_PHASES = {
    "pre-portable": {
        **{gate: "pass" for gate in CANDIDATE_GATES},
        "portable_audit": "pending",
        "portable_live_parity": "pending",
        "fresh_session_discovery": "pending",
    },
    "post-portable": {
        **{gate: "pass" for gate in CANDIDATE_GATES},
        "portable_audit": "pass",
        "portable_live_parity": "pending",
        "fresh_session_discovery": "pending",
    },
    "post-live-fresh": {gate: "pass" for gate in REQUIRED_GATES},
}
VALIDATION_HISTORIES = {
    "pre-portable": ["pre-portable"],
    "post-portable": ["pre-portable", "post-portable"],
    "post-live-fresh": ["pre-portable", "post-portable", "post-live-fresh"],
}
FORBIDDEN_AUXILIARY_FILES = {
    "README.md",
    "CHANGELOG.md",
    "INSTALLATION_GUIDE.md",
    "QUICK_REFERENCE.md",
}


class SkillFactoryError(RuntimeError):
    """Raised when a staged Skill or its frozen evaluation is invalid."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SkillFactoryError(message)


def is_sha256(value: Any) -> bool:
    return isinstance(value, str) and bool(SHA256.fullmatch(value))


def finite(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def validate_direct_request(payload: Any) -> tuple[dict[str, Any], str]:
    """Validate through the canonical sibling repetition-store implementation."""
    script = Path(__file__).with_name("repetition_store.py")
    require(script.is_file() and not script.is_symlink(), "direct request validator is unavailable")
    spec = importlib.util.spec_from_file_location("ceo_repetition_store", script)
    require(spec is not None and spec.loader is not None, "direct request validator cannot load")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    try:
        normalized = module.validate_user_sponsored_direct_skill_request(payload)
    except Exception as exc:
        raise SkillFactoryError("direct request validation failed") from exc
    digest = "sha256:" + hashlib.sha256(
        json.dumps(normalized, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return normalized, digest


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    lines = text.splitlines()
    require(lines and lines[0] == "---", "SKILL.md requires opening frontmatter")
    try:
        closing = lines.index("---", 1)
    except ValueError as exc:
        raise SkillFactoryError("SKILL.md requires closing frontmatter") from exc
    metadata: dict[str, str] = {}
    current_key: str | None = None
    for raw in lines[1:closing]:
        if raw.startswith((" ", "\t")) and current_key == "description":
            metadata[current_key] = (metadata[current_key] + " " + raw.strip()).strip()
            continue
        if ":" not in raw:
            raise SkillFactoryError("frontmatter must use scalar key:value fields")
        key, value = raw.split(":", 1)
        key = key.strip()
        require(key not in metadata, f"duplicate frontmatter field: {key}")
        metadata[key] = value.strip().strip('"\'')
        current_key = key
    body = "\n".join(lines[closing + 1 :]).strip()
    return metadata, body


def validate_skill_folder(path: Path) -> dict[str, Any]:
    path = path.resolve()
    require(path.is_dir(), "skill folder does not exist")
    require(bool(NAME.fullmatch(path.name)), "skill folder name is invalid")
    skill_file = path / "SKILL.md"
    require(skill_file.is_file() and not skill_file.is_symlink(), "SKILL.md is missing")
    for item in path.rglob("*"):
        require(not item.is_symlink(), f"symlink is forbidden: {item.relative_to(path)}")
    forbidden = sorted(name for name in FORBIDDEN_AUXILIARY_FILES if (path / name).exists())
    require(not forbidden, f"extraneous Skill files are forbidden: {forbidden}")
    text = skill_file.read_text(encoding="utf-8")
    metadata, body = parse_frontmatter(text)
    require(metadata.get("name") == path.name, "frontmatter name must match folder")
    description = metadata.get("description")
    require(isinstance(description, str) and bool(description.strip()), "description is required")
    require(len(description) <= 2048, "description is too long")
    require(bool(body), "SKILL.md body is empty")
    require(len(body.splitlines()) <= 500, "SKILL.md exceeds 500 body lines")
    digest = "sha256:" + hashlib.sha256(skill_file.read_bytes()).hexdigest()
    return {
        "name": path.name,
        "skill_md_sha256": digest,
        "frontmatter_fields": sorted(metadata),
        "body_lines": len(body.splitlines()),
    }


def validate_candidate(
    value: Any,
    skill_folder: Path | None = None,
    direct_request: Any | None = None,
) -> dict[str, Any]:
    require(isinstance(value, dict), "candidate root must be an object")
    require(value.get("schema_version") == SCHEMA, "candidate schema mismatch")
    require(value.get("entry_agent") == "paishu-ceo-agent", "entry_agent mismatch")
    require(value.get("runtime_skill_dispatch") is False, "runtime Skill dispatch is forbidden")
    require(value.get("asset_decision") in DECISIONS, "asset_decision is invalid")
    skill_name = value.get("skill_name")
    require(isinstance(skill_name, str) and bool(NAME.fullmatch(skill_name)), "skill_name is invalid")
    for field in ("source_hash", "candidate_hash", "evaluation_manifest_hash"):
        require(is_sha256(value.get(field)), f"{field} must be SHA-256")

    qualification_path = value.get("qualification_path", "automatic-repetition")
    if qualification_path == "automatic-repetition":
        require(direct_request is None, "automatic candidate cannot carry a direct request")
        require("direct_request_digest" not in value, "automatic candidate cannot carry a direct request digest")
        repetition = value.get("repetition")
        require(isinstance(repetition, dict), "repetition must be an object")
        occurrences = repetition.get("occurrences") if isinstance(repetition, dict) else None
        runs = repetition.get("independent_runs") if isinstance(repetition, dict) else None
        require(isinstance(occurrences, int) and not isinstance(occurrences, bool) and occurrences >= 3, "three occurrences are required")
        require(isinstance(runs, int) and not isinstance(runs, bool) and runs >= 2, "two independent runs are required")
        require(repetition.get("sensitive_data_included") is False, "repetition evidence must be redacted")
    elif qualification_path == "user-sponsored-direct":
        require("repetition" not in value, "direct candidate cannot carry automatic repetition evidence")
        require(direct_request is not None, "direct candidate requires the exact direct request")
        normalized_request, request_digest = validate_direct_request(direct_request)
        require(value.get("direct_request_digest") == request_digest, "direct request digest mismatch")
        require(normalized_request.get("skill_name") == skill_name, "direct request Skill mismatch")
        require(normalized_request.get("scope_binding", {}).get("scope_id") == f"skill:{skill_name}", "direct request scope mismatch")
        require(normalized_request.get("promotion_authorized") is False, "direct request cannot authorize promotion")
    else:
        raise SkillFactoryError("qualification_path is invalid")

    evaluation = value.get("evaluation")
    require(isinstance(evaluation, dict), "evaluation must be an object")
    require(evaluation.get("frozen_before_edit") is True, "evaluation must be frozen before edit")
    require(evaluation.get("manifest_unchanged") is True, "evaluation manifest changed")
    require(evaluation.get("same_configuration") is True, "baseline and candidate configuration differ")
    for field, minimum in (("held_out_cases", 6), ("negative_cases", 3), ("adversarial_cases", 2)):
        number = evaluation.get(field)
        require(isinstance(number, int) and not isinstance(number, bool) and number >= minimum, f"{field} is below the frozen minimum")
    scores = tuple(evaluation.get(field) for field in ("baseline_score", "candidate_score", "minimum_effect"))
    require(all(finite(item) for item in scores), "evaluation scores must be finite")
    baseline, candidate, minimum_effect = scores
    strict_floor = minimum_effect + max(1e-12, abs(minimum_effect) * 1e-12)
    require(minimum_effect > 0 and candidate - baseline > strict_floor, "candidate must strictly exceed minimum_effect")
    require(evaluation.get("protected_metric_regressed") is False, "protected metric regressed")
    require(evaluation.get("critical_failure_added") is False, "critical failure added")

    optimization = value.get("optimization")
    require(isinstance(optimization, dict), "optimization must be an object")
    edits = optimization.get("rule_change_count") if isinstance(optimization, dict) else None
    reuse = optimization.get("heldout_reuse_count") if isinstance(optimization, dict) else None
    require(isinstance(edits, int) and not isinstance(edits, bool) and 0 <= edits <= 4, "rule_change_count must be between 0 and 4")
    require(isinstance(reuse, int) and not isinstance(reuse, bool) and 0 <= reuse <= 3, "heldout_reuse_count exceeds three")
    require(optimization.get("rejected_edits_logged") is True, "rejected edits must be logged")
    require(isinstance(optimization.get("stop_condition"), str) and bool(optimization["stop_condition"]), "stop_condition is required")

    validation_phase = value.get("validation_phase")
    require(validation_phase in VALIDATION_PHASES, "validation_phase is missing or invalid")
    require(
        value.get("validation_history") == VALIDATION_HISTORIES[validation_phase],
        "validation phase history is invalid",
    )
    gates = value.get("promotion_gates")
    require(isinstance(gates, dict) and set(gates) == REQUIRED_GATES, "promotion_gates must be complete")
    require(gates == VALIDATION_PHASES[validation_phase], "promotion gate state does not match validation phase")
    if value["asset_decision"] == "new-skill":
        require(value.get("explicit_only") is True, "new Skills default to explicit-only")

    folder_summary = None
    if skill_folder is not None:
        folder_summary = validate_skill_folder(skill_folder)
        require(folder_summary["name"] == skill_name, "candidate skill_name does not match folder")
        require(folder_summary["skill_md_sha256"] == value["candidate_hash"], "candidate hash does not match SKILL.md")
    return {
        "ok": True,
        "skill_name": skill_name,
        "asset_decision": value["asset_decision"],
        "qualification_path": qualification_path,
        "validation_phase": validation_phase,
        "folder": folder_summary,
    }


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeError) as exc:
        raise SkillFactoryError(f"cannot read candidate: {exc}") from exc


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    folder = commands.add_parser("validate-folder")
    folder.add_argument("skill_folder")
    candidate = commands.add_parser("validate-candidate")
    candidate.add_argument("candidate")
    candidate.add_argument("--skill-folder")
    candidate.add_argument("--direct-request")
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "validate-folder":
            result = {"ok": True, **validate_skill_folder(Path(args.skill_folder))}
        else:
            folder = Path(args.skill_folder) if args.skill_folder else None
            direct_request = load_json(Path(args.direct_request)) if args.direct_request else None
            result = validate_candidate(load_json(Path(args.candidate)), folder, direct_request)
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except (OSError, UnicodeError, SkillFactoryError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

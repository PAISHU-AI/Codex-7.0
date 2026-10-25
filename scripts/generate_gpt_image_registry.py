#!/usr/bin/env python3
"""Generate the PAISHU image-generation registry from vertical manifests.

This script intentionally uses only the Python standard library. The generated
registry contains no wall-clock timestamp, so identical manifests always produce
identical bytes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Iterable


SCHEMA_VERSION = "paishu-image-vertical-manifest/v1"
REGISTRY_VERSION = "image-generation-registry/v1"
ENGINE_NAME = "gpt-image-visual-engine"
ACTIVE_ROUTE = "PAISHU Source Route"
JOB_CONTRACT = "paishu-image-job/v1"
RESULT_CONTRACT = "paishu-image-result/v1"
EXECUTION_PATH = "system-built-in-gpt-image-surface"
SOFTWARE_AGENT = {"name": "ChatGPT", "version": "gpt-image"}
MANIFEST_RELATIVE_PATH = Path("references/image-generation-manifest.json")


class RegistryError(ValueError):
    """Raised when a vertical manifest violates the registry contract."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RegistryError(message)


def _require_exact_keys(value: dict[str, Any], expected: set[str], label: str) -> None:
    actual = set(value)
    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    _require(not missing, f"{label}: missing keys: {', '.join(missing)}")
    _require(not extra, f"{label}: unexpected keys: {', '.join(extra)}")


def _require_string_list(value: Any, label: str) -> list[str]:
    _require(isinstance(value, list) and bool(value), f"{label}: expected non-empty list")
    _require(all(isinstance(item, str) and item for item in value), f"{label}: expected non-empty strings")
    _require(len(value) == len(set(value)), f"{label}: duplicate values are not allowed")
    return list(value)


def validate_vertical_manifest(data: Any, manifest_path: Path, skill_dir_name: str) -> dict[str, Any]:
    label = str(manifest_path)
    _require(isinstance(data, dict), f"{label}: root must be an object")
    _require_exact_keys(
        data,
        {
            "schema_version",
            "skill_name",
            "owner",
            "role",
            "active_route",
            "invocation_policy",
            "demand_classes",
            "operations",
            "model_policy",
            "engine_dependency",
            "contracts",
            "exclusions",
            "qa_profile",
        },
        label,
    )
    _require(data["schema_version"] == SCHEMA_VERSION, f"{label}: invalid schema_version")
    _require(data["skill_name"] == skill_dir_name, f"{label}: skill_name must match its folder")
    _require(data["owner"] == data["skill_name"], f"{label}: every vertical must have exactly one self owner")
    _require(data["role"] == "vertical-job-compiler", f"{label}: invalid role")
    _require(data["active_route"] == ACTIVE_ROUTE, f"{label}: invalid active_route")
    _require(data["invocation_policy"] in {"intent-routed", "explicit-only"}, f"{label}: invalid invocation_policy")

    demand_classes = _require_string_list(data["demand_classes"], f"{label}: demand_classes")
    operations = _require_string_list(data["operations"], f"{label}: operations")
    _require(set(operations) <= {"generate", "edit"}, f"{label}: unsupported operation")
    _require_string_list(data["exclusions"], f"{label}: exclusions")

    model_policy = data["model_policy"]
    _require(isinstance(model_policy, dict), f"{label}: model_policy must be an object")
    _require_exact_keys(
        model_policy,
        {
            "execution_path",
            "softwareAgent",
            "direct_builtin_invocation_allowed",
            "external_execution_allowed",
            "fallback_allowed",
            "unavailability_status",
        },
        f"{label}: model_policy",
    )
    _require(model_policy["execution_path"] == EXECUTION_PATH, f"{label}: invalid execution_path")
    _require(model_policy["softwareAgent"] == SOFTWARE_AGENT, f"{label}: invalid softwareAgent")
    _require(model_policy["direct_builtin_invocation_allowed"] is False, f"{label}: vertical cannot invoke the built-in surface")
    _require(model_policy["external_execution_allowed"] is False, f"{label}: external execution is forbidden")
    _require(model_policy["fallback_allowed"] is False, f"{label}: fallback is forbidden")
    _require(model_policy["unavailability_status"] == ["unavailable", "manual_check"], f"{label}: invalid unavailability_status")

    engine = data["engine_dependency"]
    _require(engine == {"skill_name": ENGINE_NAME, "required": True}, f"{label}: invalid engine dependency")
    contracts = data["contracts"]
    _require(contracts == {"job": JOB_CONTRACT, "result": RESULT_CONTRACT}, f"{label}: invalid contracts")

    qa = data["qa_profile"]
    _require(isinstance(qa, dict), f"{label}: qa_profile must be an object")
    _require_exact_keys(qa, {"profile_id", "required_checks", "exact_glyph_qa"}, f"{label}: qa_profile")
    _require(isinstance(qa["profile_id"], str) and bool(qa["profile_id"]), f"{label}: invalid profile_id")
    _require_string_list(qa["required_checks"], f"{label}: required_checks")
    _require(qa["exact_glyph_qa"] is True, f"{label}: exact glyph QA is required")

    normalized = dict(data)
    normalized["demand_classes"] = sorted(demand_classes)
    normalized["operations"] = sorted(operations)
    return normalized


def discover_vertical_manifests(skills_root: Path) -> list[tuple[Path, dict[str, Any], bytes]]:
    _require(skills_root.is_dir(), f"skills root does not exist: {skills_root}")
    discovered: list[tuple[Path, dict[str, Any], bytes]] = []
    for skill_dir in sorted((path for path in skills_root.iterdir() if path.is_dir()), key=lambda path: path.name):
        manifest_path = skill_dir / MANIFEST_RELATIVE_PATH
        if not manifest_path.is_file():
            continue
        raw = manifest_path.read_bytes()
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise RegistryError(f"{manifest_path}: invalid JSON: {exc}") from exc
        normalized = validate_vertical_manifest(parsed, manifest_path, skill_dir.name)
        discovered.append((manifest_path, normalized, raw))
    _require(bool(discovered), f"no vertical manifests found under {skills_root}")
    return discovered


def build_registry(skills_root: Path) -> dict[str, Any]:
    verticals: list[dict[str, Any]] = []
    owners: set[str] = set()
    demand_owners: dict[str, str] = {}

    for manifest_path, manifest, raw in discover_vertical_manifests(skills_root):
        skill_name = manifest["skill_name"]
        _require(skill_name not in owners, f"duplicate vertical owner: {skill_name}")
        owners.add(skill_name)
        for demand_class in manifest["demand_classes"]:
            prior = demand_owners.get(demand_class)
            _require(prior is None, f"demand class {demand_class!r} has multiple owners: {prior}, {skill_name}")
            demand_owners[demand_class] = skill_name
        verticals.append(
            {
                "skill_name": skill_name,
                "owner": manifest["owner"],
                "manifest_path": manifest_path.relative_to(skills_root).as_posix(),
                "manifest_sha256": f"sha256:{hashlib.sha256(raw).hexdigest()}",
                "invocation_policy": manifest["invocation_policy"],
                "demand_classes": manifest["demand_classes"],
                "operations": manifest["operations"],
                "qa_profile": manifest["qa_profile"]["profile_id"],
            }
        )

    verticals.sort(key=lambda item: item["skill_name"])
    return {
        "schema_version": REGISTRY_VERSION,
        "engine": ENGINE_NAME,
        "job_contract": JOB_CONTRACT,
        "result_contract": RESULT_CONTRACT,
        "generated_from": "per-vertical-manifests",
        "vertical_count": len(verticals),
        "verticals": verticals,
    }


def registry_bytes(registry: dict[str, Any]) -> bytes:
    return (json.dumps(registry, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def default_skills_root(project_root: Path) -> Path:
    return project_root / "portable-runtime/.codex/skills"


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--skills-root", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--check", action="store_true", help="fail unless the existing registry is current")
    parser.add_argument("--stdout", action="store_true", help="print the generated registry")
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> int:
    args = parse_args(argv)
    skills_root = (args.skills_root or default_skills_root(args.project_root)).resolve()
    output = (args.output or skills_root / ENGINE_NAME / "registry/image-generation-registry.json").resolve()
    try:
        payload = registry_bytes(build_registry(skills_root))
        if args.check:
            if not output.is_file():
                raise RegistryError(f"registry is missing: {output}")
            if output.read_bytes() != payload:
                raise RegistryError(f"registry is stale: {output}")
        else:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(payload)
        if args.stdout:
            sys.stdout.buffer.write(payload)
        print(
            json.dumps(
                {
                    "status": "pass",
                    "skills_root": str(skills_root),
                    "output": str(output),
                    "vertical_count": json.loads(payload)["vertical_count"],
                    "check_only": args.check,
                },
                sort_keys=True,
            ),
            file=sys.stderr if args.stdout else sys.stdout,
        )
        return 0
    except (OSError, RegistryError) as exc:
        print(json.dumps({"status": "fail", "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

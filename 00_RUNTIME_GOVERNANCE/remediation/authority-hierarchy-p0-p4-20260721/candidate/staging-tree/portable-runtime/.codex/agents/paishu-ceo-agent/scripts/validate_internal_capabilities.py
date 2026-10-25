#!/usr/bin/env python3
"""Fail closed unless paishu-ceo-agent is the sole CEO-scope capability gateway."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any


AGENT_ROOT = Path(__file__).resolve().parents[1]
REGISTRY = AGENT_ROOT / "contracts/internal-capability-registry.json"
CATALOG = AGENT_ROOT / "contracts/executable-task-catalog.json"
SCHEMA = "paishu-ceo-agent/internal-capability-registry-v1"
EXPECTED_CAPABILITIES = {
    "ceo-runtime-asset-governance",
    "ceo-evidence-readiness-audit",
    "ceo-skill-factory",
    "ceo-agent-evolution",
    "ceo-governance-master",
}
GOVERNANCE_MASTER_CAPABILITY = "ceo-governance-master"
EXPECTED_SOURCES = {
    "codex-asset-pack-operator",
    "production-audit",
    "skill-creator",
    "skill-optimizer-loop",
    "agent-product-delivery-lead",
}
RETAINED_SKILLS = {
    "production-audit",
    "skill-optimizer-loop",
    "agent-product-delivery-lead",
}
RETIRED_SKILLS = {
    "codex-asset-pack-operator",
    "codex-asset-pack-manager",
}
SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
PORTABLE_AGENT_SUFFIX = (
    "portable-runtime", ".codex", "agents", "paishu-ceo-agent",
)


class CapabilityError(RuntimeError):
    """The single-entry or internal-capability contract is invalid."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise CapabilityError(message)


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeError) as exc:
        raise CapabilityError(f"cannot read {path}: {exc}") from exc


def digest(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def validate_registry_data(registry: Any, catalog: Any) -> dict[str, Any]:
    require(isinstance(registry, dict), "registry root must be an object")
    require(registry.get("schema_version") == SCHEMA, "registry schema mismatch")
    require(registry.get("registry_version") == "1.1.0", "registry version mismatch")
    require(registry.get("agent") == "paishu-ceo-agent", "registry agent mismatch")
    require(registry.get("route_contract") == "CEO_SCOPE_V1", "route contract mismatch")
    entry = registry.get("entry_policy")
    require(isinstance(entry, dict), "entry_policy must be an object")
    require(entry.get("same_class_entrypoints") == ["paishu-ceo-agent"], "CEO scope must have one entrypoint")
    require(entry.get("external_skill_dispatch") == "forbidden", "external Skill dispatch must be forbidden")
    require(
        entry.get("delegated_route_contracts") == [
            "CEO_SCOPE_V1",
            "GOVERNANCE_MASTER_SCOPE_V1",
        ],
        "delegated route contract set is invalid",
    )
    require(registry.get("retired_skill_aliases") == ["codex-asset-pack-manager"], "retired Skill alias set is invalid")

    capabilities = registry.get("capabilities")
    require(isinstance(capabilities, list), "capabilities must be a list")
    by_id: dict[str, dict[str, Any]] = {}
    sources: set[str] = set()
    bound_tasks: set[str] = set()
    for index, capability in enumerate(capabilities):
        require(isinstance(capability, dict), f"capability[{index}] must be an object")
        capability_id = capability.get("id")
        require(isinstance(capability_id, str) and bool(SLUG.fullmatch(capability_id)), f"capability[{index}] id is invalid")
        require(capability_id not in by_id, f"duplicate capability id: {capability_id}")
        by_id[capability_id] = capability
        require(bool(capability.get("modes")), f"{capability_id} requires modes")
        require(bool(capability.get("outcome_scopes")), f"{capability_id} requires outcome scopes")
        require(bool(capability.get("mechanisms")), f"{capability_id} requires mechanisms")
        for relative in capability.get("internal_contracts", []) + capability.get("internal_scripts", []):
            require(isinstance(relative, str) and not relative.startswith("/") and ".." not in Path(relative).parts, f"{capability_id} has unsafe internal path")
            require((AGENT_ROOT / relative).is_file(), f"{capability_id} internal asset is missing: {relative}")
            require(Path(relative).name != "SKILL.md", f"{capability_id} may not depend on SKILL.md")
        source_rows = capability.get("source_skills")
        if capability_id == GOVERNANCE_MASTER_CAPABILITY:
            require(source_rows == [], f"{capability_id} must not claim source Skill provenance")
        else:
            require(isinstance(source_rows, list) and bool(source_rows), f"{capability_id} requires source provenance")
        if not isinstance(source_rows, list):
            continue
        for row in source_rows:
            require(isinstance(row, dict), f"{capability_id} source row must be an object")
            name = row.get("name")
            require(isinstance(name, str) and bool(name), f"{capability_id} source name is invalid")
            require(name not in sources, f"source Skill is assigned twice: {name}")
            sources.add(name)
            require(row.get("disposition") in {"retired-after-absorption", "retained-non-ceo", "managed-system-non-ceo"}, f"{name} disposition is invalid")
            require(row.get("provenance_only") is True, f"{name} must be provenance-only")
            require(row.get("runtime_dependency") is False, f"{name} must not be a runtime dependency")
            require(row.get("dispatch_allowed_in_ceo_scope") is False, f"{name} dispatch must be forbidden")
            require(isinstance(row.get("residual_scope"), str) and bool(row["residual_scope"]), f"{name} requires a residual or retirement boundary")
        task_ids = capability.get("task_ids")
        require(isinstance(task_ids, list) and len(task_ids) == len(set(task_ids)), f"{capability_id} task_ids are invalid")
        for task_id in task_ids:
            require(task_id not in bound_tasks, f"task is bound to multiple capabilities: {task_id}")
            bound_tasks.add(task_id)

    require(set(by_id) == EXPECTED_CAPABILITIES, "registry must contain exactly five capability families")
    require(sources == EXPECTED_SOURCES, "registry source Skill set is incomplete")
    require(isinstance(catalog, dict), "catalog root must be an object")
    tasks = catalog.get("tasks")
    require(isinstance(tasks, list), "catalog tasks must be a list")
    task_map = {task.get("id"): task for task in tasks if isinstance(task, dict)}
    require(len(task_map) == len(tasks), "catalog task IDs must be unique")
    for capability_id, capability in by_id.items():
        for task_id in capability["task_ids"]:
            task = task_map.get(task_id)
            require(isinstance(task, dict), f"registry references missing task: {task_id}")
            require(task.get("owner") == capability_id, f"{task_id} owner must be {capability_id}")
            require(task.get("capability_id") == capability_id, f"{task_id} capability_id mismatch")
    bad_owners = sorted(
        (task.get("id"), task.get("owner"))
        for task in tasks
        if isinstance(task, dict) and task.get("owner") in EXPECTED_SOURCES
    )
    require(not bad_owners, f"absorbed Skill remains a catalog owner: {bad_owners}")
    return {
        "capability_count": len(by_id),
        "source_count": len(sources),
        "task_binding_count": len(bound_tasks),
    }


def is_project_root(path: Path) -> bool:
    agent = path / "portable-runtime/.codex/agents/paishu-ceo-agent"
    skills = path / "portable-runtime/.codex/skills"
    contract = path / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"
    return (
        path.is_absolute()
        and path.is_dir()
        and not path.is_symlink()
        and agent.is_dir()
        and not agent.is_symlink()
        and skills.is_dir()
        and not skills.is_symlink()
        and contract.is_file()
        and not contract.is_symlink()
    )


def resolve_project_root(
    agent_root: Path = AGENT_ROOT,
    explicit_project_root: Path | None = None,
    cwd: Path | None = None,
) -> Path:
    if explicit_project_root is not None:
        if not explicit_project_root.is_absolute():
            raise CapabilityError("project root must be absolute")
        try:
            candidate = explicit_project_root.resolve(strict=True)
        except OSError as exc:
            raise CapabilityError("project root cannot be resolved") from exc
        require(candidate == explicit_project_root, "project root must be canonical")
        require(is_project_root(candidate), "project root is not a PAISHU workspace")
        return candidate

    resolved_agent = agent_root.resolve(strict=True)
    if resolved_agent.parts[-len(PORTABLE_AGENT_SUFFIX):] == PORTABLE_AGENT_SUFFIX:
        candidate = Path(*resolved_agent.parts[:-len(PORTABLE_AGENT_SUFFIX)])
        if is_project_root(candidate):
            return candidate

    current = (cwd or Path.cwd()).resolve(strict=True)
    candidates = [path for path in (current, *current.parents) if is_project_root(path)]
    if len(candidates) != 1:
        raise CapabilityError("project root cannot be resolved uniquely")
    return candidates[0]


def validate_retained_skill_boundaries(project_root: Path) -> None:
    portable_skills = project_root / "portable-runtime/.codex/skills"
    for name in RETIRED_SKILLS:
        require(not (portable_skills / name).exists(), f"retired competing Skill remains in Portable: {name}")
    for name in RETAINED_SKILLS:
        path = portable_skills / name / "SKILL.md"
        require(path.is_file(), f"retained residual Skill is missing: {name}")
        text = path.read_text(encoding="utf-8").casefold()
        require("ceo_scope_v1" in text, f"{name} lacks CEO_SCOPE_V1 exclusion")
        require("paishu-ceo-agent" in text, f"{name} lacks CEO Agent handoff boundary")


def validate_files(
    registry_path: Path = REGISTRY,
    catalog_path: Path = CATALOG,
    project_root: Path | None = None,
) -> dict[str, Any]:
    registry = load_json(registry_path)
    catalog = load_json(catalog_path)
    summary = validate_registry_data(registry, catalog)
    binding = catalog.get("capability_registry")
    require(isinstance(binding, dict), "catalog capability_registry binding is missing")
    require(binding.get("path") == "contracts/internal-capability-registry.json", "catalog registry path mismatch")
    require(binding.get("sha256") == digest(registry_path), "catalog registry hash mismatch")
    validate_retained_skill_boundaries(resolve_project_root(AGENT_ROOT, project_root))
    return {"ok": True, "registry_sha256": digest(registry_path), **summary}


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--registry", default=str(REGISTRY))
    root.add_argument("--catalog", default=str(CATALOG))
    root.add_argument("--project-root", type=Path)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        result = validate_files(Path(args.registry), Path(args.catalog), args.project_root)
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except (CapabilityError, OSError, UnicodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

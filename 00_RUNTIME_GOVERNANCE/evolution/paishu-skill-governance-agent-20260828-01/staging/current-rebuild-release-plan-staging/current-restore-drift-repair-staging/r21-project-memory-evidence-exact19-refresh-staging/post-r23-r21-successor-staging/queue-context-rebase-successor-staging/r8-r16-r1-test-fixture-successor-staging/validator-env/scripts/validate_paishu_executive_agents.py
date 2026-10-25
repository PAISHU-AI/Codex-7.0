#!/usr/bin/env python3
"""Validate PAISHU executive Domain Owner Custom Agents.

This validator covers the executive Domain Owner Custom Agents. They are real
Codex Agent definitions under portable-runtime/.codex/agents, not Skills and not
routes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]
PORTABLE_AGENTS = PROJECT / "portable-runtime/.codex/agents"
LIVE_AGENTS = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).expanduser() / "agents"
AUTHORITY_REGISTRY = (
    PORTABLE_AGENTS / "paishu-ceo-agent/contracts/authority-hierarchy-registry.json"
)
EXECUTIVE_SKILL_CAPABILITY_MAP = (
    PORTABLE_AGENTS / "paishu-ceo-agent/contracts/executive-skill-capability-map.json"
)
EXECUTIVE_OWNER_COLLABORATION_RULES = (
    PORTABLE_AGENTS / "paishu-ceo-agent/contracts/executive-owner-collaboration-rules.json"
)
EXECUTIVE_OWNER_HANDOFF_SCHEMA = (
    PORTABLE_AGENTS / "paishu-ceo-agent/contracts/schemas/executive-owner-handoff-v1.schema.json"
)
CEO_GOVERNANCE_DOC = PROJECT / "docs/governance/paishu-ceo-agent.md"

EXECUTIVE_AGENTS: dict[str, dict[str, Any]] = {
    "paishu-cto-agent": {
        "nickname": "PAISHU CTO",
        "display": "CTO",
        "domains": (
            "technology-strategy",
            "engineering-architecture",
            "product-technical-delivery",
            "technical-risk",
        ),
        "markers": (
            "technology",
            "architecture",
            "engineering",
            "technical",
            "Owner -> Skill",
        ),
    },
    "paishu-cfo-agent": {
        "nickname": "PAISHU CFO",
        "display": "CFO",
        "domains": (
            "finance-strategy",
            "budget-cost",
            "capital-planning",
            "financial-risk",
        ),
        "markers": (
            "finance",
            "budget",
            "capital",
            "financial",
            "Owner -> Skill",
        ),
    },
    "paishu-cio-agent": {
        "nickname": "PAISHU CIO",
        "display": "CIO",
        "domains": (
            "information-systems",
            "data-governance",
            "digital-transformation",
            "enterprise-it-security-coordination",
        ),
        "markers": (
            "information",
            "data governance",
            "enterprise IT",
            "security",
            "Owner -> Skill",
        ),
    },
    "paishu-coo-agent": {
        "nickname": "PAISHU COO",
        "display": "COO",
        "domains": (
            "operations-strategy",
            "operating-cadence",
            "process-execution",
            "cross-functional-coordination",
        ),
        "markers": (
            "operations",
            "process",
            "cadence",
            "coordination",
            "Owner -> Skill",
        ),
    },
    "paishu-cro-agent": {
        "nickname": "PAISHU CRO",
        "display": "CRO",
        "domains": (
            "enterprise-risk",
            "market-risk",
            "financial-risk-coordination",
            "operational-risk",
        ),
        "markers": (
            "risk",
            "market",
            "financial",
            "operational",
            "Owner -> Skill",
        ),
    },
    "paishu-cmo-agent": {
        "nickname": "PAISHU CMO",
        "display": "CMO",
        "domains": (
            "marketing-strategy",
            "market-insight",
            "campaign-growth",
            "customer-acquisition",
        ),
        "markers": (
            "marketing",
            "market insight",
            "campaign",
            "customer",
            "Owner -> Skill",
        ),
    },
    "paishu-cdo-agent": {
        "nickname": "PAISHU CDO",
        "display": "CDO",
        "domains": (
            "data-strategy",
            "analytics",
            "metrics-decisioning",
            "data-governance-coordination",
            "data-asset-management",
            "data-value-realization",
            "enterprise-digital-transformation",
            "digital-business-coordination",
            "data-culture",
        ),
        "markers": (
            "data strategy",
            "analytics",
            "metrics",
            "decision",
            "digital transformation",
            "data assets",
            "Owner -> Skill",
        ),
    },
    "paishu-cco-agent": {
        "nickname": "PAISHU CCO",
        "display": "CCO",
        "domains": (
            "compliance-strategy",
            "regulatory-controls",
            "policy-governance",
            "compliance-risk",
        ),
        "markers": (
            "compliance",
            "regulatory",
            "policy",
            "controls",
            "Owner -> Skill",
        ),
    },
    "paishu-cbo-agent": {
        "nickname": "PAISHU CBO",
        "display": "CBO",
        "domains": (
            "brand-strategy",
            "brand-identity",
            "brand-voice",
            "brand-communications",
        ),
        "markers": (
            "brand",
            "identity",
            "voice",
            "communications",
            "Owner -> Skill",
        ),
    },
    "paishu-cno-agent": {
        "nickname": "PAISHU CNO",
        "display": "CNO",
        "domains": (
            "negotiation-strategy",
            "deal-structure",
            "partnership-negotiation",
            "stakeholder-alignment",
        ),
        "markers": (
            "negotiation",
            "deal",
            "partnership",
            "stakeholder",
            "Owner -> Skill",
        ),
    },
    "paishu-cqo-agent": {
        "nickname": "PAISHU CQO",
        "display": "CQO",
        "domains": (
            "quality-strategy",
            "quality-management",
            "standards-assurance",
            "service-quality",
        ),
        "markers": (
            "quality",
            "standards",
            "assurance",
            "service",
            "Owner -> Skill",
        ),
    },
    "paishu-cgo-agent": {
        "nickname": "PAISHU CGO",
        "display": "CGO",
        "domains": (
            "growth-strategy",
            "funnel-optimization",
            "user-growth",
            "revenue-growth",
        ),
        "markers": (
            "growth",
            "funnel",
            "user",
            "revenue",
            "Owner -> Skill",
        ),
    },
}

REQUIRED_RUNTIME_MARKERS = (
    "Custom Agent",
    "not a\nSkill",
    "paishu-ceo-agent ->",
    "Host routing ->",
    "professional Skill",
    "source authority",
    "approval authority",
    "platform permission",
    "Live",
    "Current",
    "same-named Skill",
)

REQUIRED_TOML_MARKERS = (
    "Agent, not a Skill",
    "CEO -> Owner -> Skill",
    "select, read, and invoke",
    "professional Skills",
    "source authority",
    "approval authority",
    "platform permission",
    "Live synchronization",
    "Current rebuild",
)

CAPABILITY_MAP_SCHEMA = "paishu-executive-skill-capability-map/v1"
CAPABILITY_MAP_FORBIDDEN_FIELDS = {
    "skills",
    "mcp_servers",
    "auto_dispatch",
    "default_owner_override",
    "approval",
    "permission",
    "live_sync",
    "current_rebuild",
    "provider_login",
    "install",
}
CAPABILITY_MAP_BOOL_GUARDS = (
    "advisory_only",
    "does_not_modify_skill_files",
    "does_not_modify_skill_frontmatter",
    "does_not_modify_skill_triggers",
    "does_not_modify_skill_runtime_logic",
    "does_not_create_toml_skill_grants",
    "does_not_change_active_route",
)
SPECIAL_HANDOFF_TARGETS = {
    "paishu-content-design-agent",
}
REQUIRED_SHARED_CORE_RESOLUTION_FIELDS = (
    "classification",
    "owner_selection_rule",
    "shared_core_dispatch_rule",
    "handoff_rule",
    "forbidden_authority",
)
REQUIRED_SHARED_CORE_FORBIDDEN_MARKERS = (
    "direct Skill dispatch",
    "A2 approval",
    "host or platform permission",
    "Live sync",
    "Current rebuild",
    "provider action",
    "cleanup",
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        cwd=PROJECT,
        text=True,
        capture_output=True,
        check=False,
        timeout=180,
    )


def load_toml(path: Path, errors: list[str]) -> dict[str, Any]:
    try:
        payload = tomllib.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        errors.append(f"toml-invalid:{path.name}:{exc}")
        return {}
    return payload if isinstance(payload, dict) else {}


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore") if path.is_file() else ""


def contains_marker(text: str, marker: str) -> bool:
    return " ".join(marker.split()).lower() in " ".join(text.split()).lower()


def validate_one(name: str, expected: dict[str, Any], errors: list[str]) -> None:
    toml_path = PORTABLE_AGENTS / f"{name}.toml"
    root = PORTABLE_AGENTS / name
    runtime = root / "AGENT_RUNTIME.md"
    contract = root / "contracts/executive-owner-contract.md"

    if not toml_path.is_file():
        errors.append(f"{name}:portable-toml-missing")
        return
    if not root.is_dir():
        errors.append(f"{name}:portable-root-missing")
        return
    if not runtime.is_file():
        errors.append(f"{name}:runtime-missing")
    if not contract.is_file():
        errors.append(f"{name}:contract-missing")

    data = load_toml(toml_path, errors)
    for field in ("name", "description", "developer_instructions"):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{name}:toml-field-invalid:{field}")
    if data.get("name") != name:
        errors.append(f"{name}:agent-name-mismatch")
    if "not a Skill" not in str(data.get("description", "")):
        errors.append(f"{name}:description-missing-not-a-skill")
    if data.get("sandbox_mode") != "read-only":
        errors.append(f"{name}:sandbox-must-default-read-only")
    if data.get("approval_policy") != "on-request":
        errors.append(f"{name}:approval-policy-must-be-on-request")
    if data.get("approvals_reviewer") != "user":
        errors.append(f"{name}:approvals-reviewer-must-be-user")
    for forbidden in ("model", "model_reasoning_effort", "skills", "mcp_servers"):
        if forbidden in data:
            errors.append(f"{name}:forced-runtime-field-forbidden:{forbidden}")
    nicknames = data.get("nickname_candidates")
    if not isinstance(nicknames, list) or expected["nickname"] not in nicknames:
        errors.append(f"{name}:nickname-candidates-invalid")
    agents = data.get("agents")
    if not isinstance(agents, dict):
        errors.append(f"{name}:agents-table-missing")
    else:
        if not isinstance(agents.get("max_threads"), int) or not 1 <= agents["max_threads"] <= 3:
            errors.append(f"{name}:max-threads-must-be-1-to-3")
        if agents.get("max_depth") != 1:
            errors.append(f"{name}:max-depth-must-equal-one")
        if not isinstance(agents.get("job_max_runtime_seconds"), int) or agents["job_max_runtime_seconds"] > 900:
            errors.append(f"{name}:job-runtime-must-be-bounded")

    if list(root.rglob("SKILL.md")):
        errors.append(f"{name}:custom-agent-resource-must-not-contain-skill")
    if (PROJECT / f"portable-runtime/.codex/skills/{name}").exists():
        errors.append(f"{name}:same-named-codex-skill-forbidden")
    if (PROJECT / f"portable-runtime/.agents/skills/{name}").exists():
        errors.append(f"{name}:same-named-agent-skill-forbidden")

    toml_text = read(toml_path)
    runtime_text = read(runtime)
    contract_text = read(contract)
    combined = "\n".join((toml_text, runtime_text, contract_text))
    for marker in REQUIRED_TOML_MARKERS:
        if not contains_marker(toml_text, marker):
            errors.append(f"{name}:toml-marker-missing:{marker}")
    for marker in REQUIRED_RUNTIME_MARKERS:
        if not contains_marker(runtime_text, marker):
            errors.append(f"{name}:runtime-marker-missing:{marker}")
    for marker in expected["markers"]:
        if not contains_marker(combined, marker):
            errors.append(f"{name}:domain-marker-missing:{marker}")
    for forbidden in (
        "source_authority = true",
        "approval_authority = true",
        "platform_authority = true",
        "global_router = true",
        "Live synchronization authority",
        "Current rebuild authority",
    ):
        if forbidden in combined:
            errors.append(f"{name}:forbidden-authority-marker:{forbidden}")


def validate_authority_registry(errors: list[str]) -> None:
    try:
        registry = json.loads(AUTHORITY_REGISTRY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"authority-registry-invalid:{exc}")
        return

    rows = registry.get("executive_domain_agents")
    if not isinstance(rows, list):
        errors.append("executive-domain-agents-missing")
        return
    by_name = {
        row.get("agent_name"): row
        for row in rows
        if isinstance(row, dict) and isinstance(row.get("agent_name"), str)
    }
    if set(by_name) != set(EXECUTIVE_AGENTS):
        errors.append("executive-domain-agents-name-set-invalid")
    for name, expected in EXECUTIVE_AGENTS.items():
        row = by_name.get(name)
        if not isinstance(row, dict):
            continue
        if row.get("domain_owner") is not True:
            errors.append(f"{name}:registry-domain-owner-not-true")
        if row.get("reports_to") != "paishu-ceo-agent":
            errors.append(f"{name}:registry-reports-to-invalid")
        if row.get("display") != expected["display"]:
            errors.append(f"{name}:registry-display-invalid")
        if tuple(row.get("owned_domains", ())) != expected["domains"]:
            errors.append(f"{name}:registry-domains-invalid")
        if row.get("can_dispatch_skills") is not True:
            errors.append(f"{name}:registry-can-dispatch-skills-invalid")
        if row.get("dispatch_path") != ["paishu-ceo-agent", name, "skill"]:
            errors.append(f"{name}:registry-dispatch-path-invalid")
        for flag in (
            "source_authority",
            "approval_authority",
            "platform_authority",
            "global_router",
            "live_sync_authority",
            "current_rebuild_authority",
            "same_named_skill_allowed",
        ):
            if row.get(flag) is not False:
                errors.append(f"{name}:registry-boundary-flag-invalid:{flag}")

    governance = read(CEO_GOVERNANCE_DOC)
    for name in EXECUTIVE_AGENTS:
        if name not in governance:
            errors.append(f"ceo-governance-doc-missing:{name}")


def validate_executive_owner_collaboration_contract(errors: list[str]) -> None:
    try:
        rules = json.loads(EXECUTIVE_OWNER_COLLABORATION_RULES.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"executive-owner-collaboration-rules-invalid:{exc}")
        return
    try:
        schema = json.loads(EXECUTIVE_OWNER_HANDOFF_SCHEMA.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"executive-owner-handoff-schema-invalid:{exc}")
        return

    linked_map = rules.get("linked_capability_map")
    if not isinstance(linked_map, dict):
        errors.append("executive-owner-collaboration-linked-capability-map-invalid")
    else:
        if linked_map.get("path") != "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-skill-capability-map.json":
            errors.append("executive-owner-collaboration-linked-capability-map-path-invalid")
        if linked_map.get("sha256") != sha256_file(EXECUTIVE_SKILL_CAPABILITY_MAP):
            errors.append("executive-owner-collaboration-linked-capability-map-hash-stale")

    linked_schema = rules.get("linked_handoff_schema")
    if not isinstance(linked_schema, dict):
        errors.append("executive-owner-collaboration-linked-handoff-schema-invalid")
    else:
        if linked_schema.get("path") != "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/schemas/executive-owner-handoff-v1.schema.json":
            errors.append("executive-owner-collaboration-linked-handoff-schema-path-invalid")
        if linked_schema.get("sha256") != sha256_file(EXECUTIVE_OWNER_HANDOFF_SCHEMA):
            errors.append("executive-owner-collaboration-linked-handoff-schema-hash-stale")

    required = schema.get("required")
    properties = schema.get("properties")
    if not isinstance(required, list) or not isinstance(properties, dict):
        errors.append("executive-owner-handoff-schema-shape-invalid")
        return
    inline = rules.get("support_owner_handoff_packet_schema")
    if not isinstance(inline, dict):
        errors.append("executive-owner-inline-handoff-schema-invalid")
    elif inline.get("required_fields") != required:
        errors.append("executive-owner-inline-handoff-required-fields-drift")
    else:
        schema_return = properties.get("return_contract", {})
        schema_return_required = (
            schema_return.get("required") if isinstance(schema_return, dict) else None
        )
        inline_return = inline.get("return_contract")
        if not isinstance(schema_return_required, list) or not isinstance(inline_return, dict):
            errors.append("executive-owner-inline-handoff-return-contract-invalid")
        elif set(inline_return) != set(schema_return_required):
            errors.append("executive-owner-inline-handoff-return-contract-drift")

    sample = {
        "schema_version": "paishu-executive-owner-handoff/v1",
        "handoff_id": "handoff-smoke-20260811T103000",
        "primary_owner": "paishu-cto-agent",
        "support_owner": "paishu-cio-agent",
        "primary_owner_decision_basis": "final artifact domain is technical architecture",
        "request_reason": "enterprise IT evidence is needed for a technical decision",
        "support_scope": "CIO returns bounded IT evidence only",
        "source_context_summary": "bounded support handoff smoke packet",
        "requested_artifact": "IT support evidence summary",
        "authority_boundary": "support owner has no source, approval, platform, Live, Current, provider, or cleanup authority",
        "action_class": "A1",
        "data_boundary": "use only cited non-secret project evidence",
        "mutation_authority": False,
        "direct_dispatch": False,
        "evidence_refs": ["docs/governance/paishu-executive-agents.md"],
        "forbidden_actions": ["A2 approval manufacture", "Live synchronization"],
        "validation_gates": ["return_contract_complete"],
        "decision_needed": "whether CIO support evidence changes the CTO recommendation",
        "expires_on_scope_or_evidence_drift": True,
        "return_contract": {
            "artifact_summary": "short text",
            "evidence_refs": [],
            "assumptions": [],
            "risks": [],
            "approval_required": False,
            "forbidden_actions_confirmed": True,
            "owner_boundary_confirmed": True,
            "mutation_authority": False,
            "direct_dispatch": False,
            "a2_required": False,
            "residual_manual_check": [],
        },
    }
    if set(sample) != set(required):
        errors.append("executive-owner-handoff-roundtrip-sample-field-set-invalid")
    for field in required:
        if field not in properties:
            errors.append(f"executive-owner-handoff-schema-required-property-missing:{field}")


def skill_name_inventory(errors: list[str]) -> tuple[dict[str, Path], set[str]]:
    """Return portable Skill names keyed by frontmatter name."""

    inventory: dict[str, Path] = {}
    provider_agent_skills: set[str] = set()
    duplicate_names: dict[str, list[str]] = {}
    roots = (
        PROJECT / "portable-runtime/.codex/skills",
        PROJECT / "portable-runtime/.agents/skills",
    )
    for root in roots:
        if not root.is_dir():
            errors.append(f"skill-root-missing:{root.relative_to(PROJECT).as_posix()}")
            continue
        for skill_dir in sorted(path for path in root.iterdir() if path.is_dir()):
            skill_file = skill_dir / "SKILL.md"
            if not skill_file.is_file():
                continue
            text = read(skill_file).lstrip("\ufeff")
            name = skill_dir.name
            if text.startswith("---"):
                end = text.find("\n---", 3)
                header = text[3:end] if end != -1 else text[:1000]
                for line in header.splitlines():
                    if line.startswith("name:"):
                        name = line.split(":", 1)[1].strip().strip("\"'")
                        break
            if name in inventory:
                duplicate_names.setdefault(name, [inventory[name].as_posix()]).append(
                    skill_file.as_posix()
                )
            inventory[name] = skill_file
            if root.name == "skills" and root.parent.name == ".agents":
                provider_agent_skills.add(name)
    for name, paths in duplicate_names.items():
        errors.append(f"skill-name-duplicate:{name}:{','.join(paths)}")
    return inventory, provider_agent_skills


def find_forbidden_capability_fields(payload: Any, path: str = "$") -> list[str]:
    findings: list[str] = []
    if isinstance(payload, dict):
        for key, value in payload.items():
            child = f"{path}.{key}"
            if key in CAPABILITY_MAP_FORBIDDEN_FIELDS:
                findings.append(child)
            findings.extend(find_forbidden_capability_fields(value, child))
    elif isinstance(payload, list):
        for index, value in enumerate(payload):
            findings.extend(find_forbidden_capability_fields(value, f"{path}[{index}]"))
    return findings


def require_string_list(
    owner: str,
    payload: dict[str, Any],
    field: str,
    errors: list[str],
    *,
    non_empty: bool = True,
) -> list[str]:
    value = payload.get(field)
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        errors.append(f"{owner}:capability-map-field-invalid:{field}")
        return []
    if non_empty and not value:
        errors.append(f"{owner}:capability-map-field-empty:{field}")
    if len(value) != len(set(value)):
        errors.append(f"{owner}:capability-map-field-duplicates:{field}")
    return value


def validate_executive_skill_capability_map(errors: list[str]) -> list[str]:
    warnings: list[str] = []
    try:
        capability_map = json.loads(EXECUTIVE_SKILL_CAPABILITY_MAP.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"executive-skill-capability-map-invalid:{exc}")
        return warnings

    if capability_map.get("schema_version") != CAPABILITY_MAP_SCHEMA:
        errors.append("executive-skill-capability-map-schema-invalid")
    if capability_map.get("map_version") != "1.0.0":
        errors.append("executive-skill-capability-map-version-invalid")

    forbidden_fields = find_forbidden_capability_fields(capability_map)
    for field in forbidden_fields:
        errors.append(f"executive-skill-capability-map-forbidden-field:{field}")

    authority_model = capability_map.get("authority_model")
    if not isinstance(authority_model, dict):
        errors.append("executive-skill-capability-map-authority-model-invalid")
    else:
        for field in CAPABILITY_MAP_BOOL_GUARDS:
            if authority_model.get(field) is not True:
                errors.append(f"executive-skill-capability-map-authority-guard-invalid:{field}")
        if authority_model.get("active_route") != "PAISHU Source Route":
            errors.append("executive-skill-capability-map-active-route-invalid")

    global_forbidden = capability_map.get("global_forbidden_capabilities")
    if not isinstance(global_forbidden, list) or not global_forbidden or any(
        not isinstance(item, str) or not item.strip() for item in global_forbidden
    ):
        errors.append("executive-skill-capability-map-global-forbidden-invalid")

    shared_resolution = capability_map.get("shared_core_resolution_rules")
    if not isinstance(shared_resolution, dict):
        errors.append("executive-skill-capability-map-shared-core-resolution-invalid")
    else:
        for field in REQUIRED_SHARED_CORE_RESOLUTION_FIELDS:
            value = shared_resolution.get(field)
            if field == "forbidden_authority":
                if not isinstance(value, list) or not value:
                    errors.append("executive-skill-capability-map-shared-core-forbidden-authority-invalid")
                    continue
                text = "\n".join(item for item in value if isinstance(item, str))
                for marker in REQUIRED_SHARED_CORE_FORBIDDEN_MARKERS:
                    if marker not in text:
                        errors.append(
                            "executive-skill-capability-map-shared-core-forbidden-marker-missing:"
                            f"{marker}"
                        )
            elif not isinstance(value, str) or not value.strip():
                errors.append(f"executive-skill-capability-map-shared-core-resolution-field-invalid:{field}")

    declared_shared = capability_map.get("intentional_shared_core_skills")
    if not isinstance(declared_shared, dict):
        errors.append("executive-skill-capability-map-shared-core-contract-invalid")
        declared_shared = {}

    skill_inventory, provider_agent_skills = skill_name_inventory(errors)
    owners = capability_map.get("owners")
    if not isinstance(owners, dict):
        errors.append("executive-skill-capability-map-owners-invalid")
        return warnings
    if set(owners) != set(EXECUTIVE_AGENTS):
        errors.append("executive-skill-capability-map-owner-set-invalid")

    core_owners_by_skill: dict[str, list[str]] = {}
    handoff_targets = set(EXECUTIVE_AGENTS) | SPECIAL_HANDOFF_TARGETS
    for owner, expected in EXECUTIVE_AGENTS.items():
        payload = owners.get(owner)
        if not isinstance(payload, dict):
            errors.append(f"{owner}:capability-map-owner-invalid")
            continue
        if payload.get("display") != expected["display"]:
            errors.append(f"{owner}:capability-map-display-invalid")
        if tuple(payload.get("owned_domains", ())) != expected["domains"]:
            errors.append(f"{owner}:capability-map-domains-invalid")

        core = require_string_list(owner, payload, "core_skills", errors)
        support = require_string_list(owner, payload, "support_skills", errors)
        provider = require_string_list(
            owner, payload, "provider_adapter_skills", errors, non_empty=False
        )
        forbidden = require_string_list(owner, payload, "forbidden_capabilities", errors)
        overlap = (set(core) & set(support)) | (set(core) & set(provider)) | (set(support) & set(provider))
        if overlap:
            errors.append(f"{owner}:capability-map-allowed-skill-overlap:{','.join(sorted(overlap))}")
        for field, skill_names in (
            ("core_skills", core),
            ("support_skills", support),
            ("provider_adapter_skills", provider),
        ):
            for skill_name in skill_names:
                if skill_name not in skill_inventory:
                    errors.append(f"{owner}:capability-map-skill-missing:{field}:{skill_name}")
        for skill_name in provider:
            if skill_name not in provider_agent_skills:
                errors.append(f"{owner}:capability-map-provider-skill-not-agent-skill:{skill_name}")
        for skill_name in core:
            core_owners_by_skill.setdefault(skill_name, []).append(owner)
        if any(item in set(core) | set(support) | set(provider) for item in forbidden):
            errors.append(f"{owner}:capability-map-forbidden-overlaps-allowed")

        handoffs = payload.get("handoff_owners")
        if not isinstance(handoffs, list) or not handoffs:
            errors.append(f"{owner}:capability-map-handoffs-invalid")
            continue
        seen_handoffs: set[str] = set()
        for index, handoff in enumerate(handoffs):
            if not isinstance(handoff, dict):
                errors.append(f"{owner}:capability-map-handoff-invalid:{index}")
                continue
            target = handoff.get("agent")
            reason = handoff.get("when")
            if target not in handoff_targets or target == owner:
                errors.append(f"{owner}:capability-map-handoff-target-invalid:{index}:{target}")
            if target in seen_handoffs:
                errors.append(f"{owner}:capability-map-handoff-duplicate:{target}")
            seen_handoffs.add(str(target))
            if not isinstance(reason, str) or not reason.strip():
                errors.append(f"{owner}:capability-map-handoff-reason-invalid:{index}")

    observed_shared = {
        skill_name: sorted(owners_for_skill)
        for skill_name, owners_for_skill in core_owners_by_skill.items()
        if len(owners_for_skill) > 1
    }
    for skill_name, owners_for_skill in sorted(observed_shared.items()):
        declaration = declared_shared.get(skill_name)
        if not isinstance(declaration, dict):
            errors.append(f"shared-core-skill-undocumented:{skill_name}:{','.join(owners_for_skill)}")
            continue
        declared_owners = declaration.get("owners")
        if declared_owners != owners_for_skill:
            errors.append(f"shared-core-skill-owner-set-drift:{skill_name}")
        for field in ("primary_owner_rule", "support_rule"):
            value = declaration.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"shared-core-skill-{field}-invalid:{skill_name}")
    for skill_name in sorted(set(declared_shared).difference(observed_shared)):
        errors.append(f"shared-core-skill-declaration-stale:{skill_name}")
    return warnings


def validate_orphan_executive_dirs(errors: list[str]) -> None:
    """Reject C-level owner-agent resource roots that are not fully registered."""

    registered = set(EXECUTIVE_AGENTS)
    registry_rows: set[str] = set()
    try:
        registry = json.loads(AUTHORITY_REGISTRY.read_text(encoding="utf-8"))
        rows = registry.get("executive_domain_agents", [])
        if isinstance(rows, list):
            registry_rows = {
                row.get("agent_name")
                for row in rows
                if isinstance(row, dict) and isinstance(row.get("agent_name"), str)
            }
    except (OSError, json.JSONDecodeError):
        registry_rows = set()

    for root in sorted(PORTABLE_AGENTS.glob("paishu-c?o-agent")):
        if not root.is_dir() or root.name == "paishu-ceo-agent":
            continue
        if root.name not in registered:
            errors.append(f"{root.name}:orphan-executive-agent-dir-not-in-validator")
        if not (PORTABLE_AGENTS / f"{root.name}.toml").is_file():
            errors.append(f"{root.name}:orphan-executive-agent-dir-missing-toml")
        if root.name not in registry_rows:
            errors.append(f"{root.name}:orphan-executive-agent-dir-missing-registry")


def validate_live_mirror(errors: list[str]) -> str:
    if not LIVE_AGENTS.exists():
        errors.append("live-agents-root-missing")
        return "missing"
    status = "present"
    for name in EXECUTIVE_AGENTS:
        portable_toml = PORTABLE_AGENTS / f"{name}.toml"
        live_toml = LIVE_AGENTS / f"{name}.toml"
        portable_root = PORTABLE_AGENTS / name
        live_root = LIVE_AGENTS / name
        if not live_toml.is_file() or not live_root.is_dir():
            errors.append(f"{name}:live-mirror-missing")
            status = "missing"
            continue
        portable_files = {
            path.relative_to(portable_root).as_posix(): path
            for path in portable_root.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts
        }
        live_files = {
            path.relative_to(live_root).as_posix(): path
            for path in live_root.rglob("*")
            if path.is_file() and "__pycache__" not in path.parts
        }
        if set(portable_files) != set(live_files):
            errors.append(f"{name}:live-resource-inventory-mismatch")
            status = "drift"
            continue
        if portable_toml.read_bytes() != live_toml.read_bytes():
            errors.append(f"{name}:live-toml-drift")
            status = "drift"
        for relative, path in portable_files.items():
            if path.read_bytes() != live_files[relative].read_bytes():
                errors.append(f"{name}:live-resource-drift:{relative}")
                status = "drift"
    return status


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--portable-only", action="store_true", help="Do not require Live mirror parity.")
    args = parser.parse_args(argv)

    errors: list[str] = []
    for name, expected in EXECUTIVE_AGENTS.items():
        validate_one(name, expected, errors)
    validate_authority_registry(errors)
    validate_executive_owner_collaboration_contract(errors)
    validate_orphan_executive_dirs(errors)
    warnings = validate_executive_skill_capability_map(errors)

    authority_audit = run([sys.executable, "-B", "scripts/audit_runtime_version_contract.py"])
    authority_audit_ok = authority_audit.returncode == 0
    if not authority_audit_ok:
        errors.append("runtime-authority-audit-failed")

    live_status = "pending_live_mirror"
    if not args.portable_only:
        live_status = validate_live_mirror(errors)

    output = {
        "ok": not errors,
        "schema": "paishu-executive-agents-validator/v1",
        "agents": sorted(EXECUTIVE_AGENTS),
        "portable_only": args.portable_only,
        "live_status": live_status,
        "authority_audit_ok": authority_audit_ok,
        "capability_map": EXECUTIVE_SKILL_CAPABILITY_MAP.relative_to(PROJECT).as_posix(),
        "capability_map_ok": not any(
            error.startswith("executive-skill-capability-map")
            or ":capability-map-" in error
            for error in errors
        ),
        "errors": errors,
        "warnings": warnings,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

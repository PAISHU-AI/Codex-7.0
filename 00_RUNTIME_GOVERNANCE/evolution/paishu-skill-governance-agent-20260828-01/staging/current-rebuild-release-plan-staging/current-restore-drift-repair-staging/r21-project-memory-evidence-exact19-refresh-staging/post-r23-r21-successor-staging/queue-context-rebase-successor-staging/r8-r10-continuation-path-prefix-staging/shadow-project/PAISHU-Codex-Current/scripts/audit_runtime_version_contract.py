#!/usr/bin/env python3
"""Validate the single current PAISHU runtime version contract."""

from __future__ import annotations

import json
import re
from pathlib import Path


PROJECT = Path(__file__).resolve().parents[1]
CONTRACT = PROJECT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"
PROMPT_DIR = PROJECT / "skill_system/codex-v5"
AUTHORITY_REGISTRY = PROJECT / "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/authority-hierarchy-registry.json"
PORTABLE_MANIFEST = PROJECT / "portable-runtime/MANIFEST.md"
REQUIRED_CONTRACTS = {
    "minimal-role-activation",
    "dialogue-title-display",
    "single-active-route",
    "skill-execution-tiers",
    "portable-live-parity",
    "custom-agent-parity",
    "ceo-scope-auto-delegation",
    "ceo-same-class-single-entry",
    "ceo-control-plane-task-queue",
    "ceo-agent-self-evolution",
    "owner-capsule-completeness",
    "cleaner-scope-auto-delegation",
    "cleaner-two-tier-scan-cost",
    "cleaner-s1-passive-default",
    "cleaner-s2-explicit-zone-batches",
    "cleaner-budget-exhaustion-clears-p0",
    "cleaner-scan-before-approval-verification",
    "cleaner-p0-approval-verification-only",
    "cleaner-p0-zero-mutation",
    "cleaner-p1-preview-only",
    "cleaner-p2-item-review",
    "cleaner-p3-no-action",
    "cleaner-high-risk-review-only",
    "cleaner-high-risk-chinese-copyback",
    "cleaner-high-risk-plan-bound-review-intake",
    "cleaner-high-risk-zero-mutation",
    "governance-master-post-gate-routing",
    "governance-master-upstream-miss-order",
    "governance-master-read-only-route-plan",
    "queue-command-preflight-before-claim-write",
    "stable-redacted-error-class-code",
    "queue-post-claim-exception-clears-lease",
    "candidate-queue-prewrite-validation-atomic-publish",
    "approval-platform-permission-separation",
    "current-build-before-parity-restore-freshness",
    "current-package-freshness",
    "active-dependency-version-parity",
    "runtime-patch-compatibility-surface",
    "user-facing-a1-a2-legacy-phase-map",
    "portable-unique-canonical-source",
    "portable-a3-audited-first-promotion",
    "live-current-a4-derived-surfaces",
    "ceo-owner-skill-one-way-execution",
    "executive-owner-agent-post-gate-dispatch",
    "executive-owner-single-primary",
    "executive-capability-map-advisory-only",
    "no-reverse-privilege-or-cross-owner-interference",
    "no-third-route-or-global-router-expansion",
    "cleaner-p0-p4-priority-schema",
    "project-execution-profile-v1",
    "app-delivery-evidence-v1",
    "protected-assets-manifest-v1",
}
RUNTIME_VERSION_PATTERN = re.compile(r"^\d+\.\d+\.\d+$")
COMPATIBILITY_VERSION_PATTERN = re.compile(r"^\d+\.\d+$")

EXPECTED_DIRECTORS = [
    ("architect", "Architect", "系统架构专家马丁·福勒"),
    ("coder", "Coder", "软件实现专家林纳斯·托瓦兹"),
    ("debugger", "Debugger", "故障诊断专家布兰登·格雷格"),
    ("project-assistant", "Project Assistant", "项目知识与状态专家蒂亚戈·福特"),
    ("rule-governor", "Rule Governor", "运行时治理专家吉恩·金"),
    ("information-expert", "Information Expert", "研究与事实核验专家卡尔·萨根"),
    ("content-expert", "Content Expert", "内容策略与文案专家大卫·奥格威"),
    ("office-expert", "Office Expert", "文档与办公交付专家爱德华·塔夫特"),
    ("product-expert", "Product Expert", "产品与需求专家马蒂·卡根"),
    ("design-expert", "Design Expert", "UI/UX 与视觉设计专家唐·诺曼"),
    ("security-expert", "Security Expert", "安全与权限专家布鲁斯·施奈尔"),
    ("automation-expert", "Automation Expert", "自动化与发布专家杰兹·亨布尔"),
    ("runtime-agent-expert", "Runtime Agent Expert", "Agent 与工具集成专家安德烈·卡帕西"),
    ("multimedia-expert", "Multimedia Expert", "多媒体与生成媒体专家雷菲克·阿纳多尔"),
]


def validate_authority_hierarchy(data: object, role_mesh_text: str) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["authority-hierarchy-unreadable"]
    if data.get("schema_version") != "paishu-ceo-agent/authority-hierarchy-registry-v1":
        errors.append("authority-hierarchy-schema-invalid")
    if data.get("registry_version") != "1.4.0":
        errors.append("authority-hierarchy-version-invalid")
    if data.get("active_routes") != ["PAISHU Source Route"]:
        errors.append("authority-hierarchy-route-invalid")
    if data.get("canonical_source") != {
        "authority_domain": "canonical-portable",
        "authority_identity_and_precedence_invariant": True,
        "id": "canonical-portable",
        "role": "sole-runtime-source-authority",
        "primary_root": "portable-runtime",
        "governed_companion_sources": [
            "00_RUNTIME_GOVERNANCE/state/runtime-version.json",
            "skill_system/codex-v5",
        ],
        "governed_companion_sources_share_authority_domain": True,
        "migration_source_includes_governed_companions": True,
        "governed_contents_evolvable_only_via": "A3",
        "change_action_class": "A3",
        "portable_first": True,
        "required_gates": [
            "current-audit",
            "exact-target-prehashes",
            "frozen-plan-digest",
            "plan-bound-user-approval",
            "host-platform-permission",
            "portable-first-apply",
            "focused-verification",
            "post-audit",
        ],
    }:
        errors.append("authority-hierarchy-canonical-source-invalid")
    if data.get("derived_surfaces") != {
        "live": {
            "role": "execution-mirror",
            "derives_from": "canonical-portable",
            "action_class": "A4",
            "can_override_source": False,
        },
        "current": {
            "role": "delivery-derivative",
            "derives_from": "canonical-portable",
            "action_class": "A4",
            "can_override_source": False,
            "stale_predecessor_blocks_authorized_replacement": False,
        },
    }:
        errors.append("authority-hierarchy-derived-surfaces-invalid")

    hierarchy = data.get("execution_hierarchy", {})
    if hierarchy.get("scope") != "ceo-owned-cross-layer-management":
        errors.append("authority-hierarchy-scope-invalid")
    if hierarchy.get("direction") != ["paishu-ceo-agent", "domain-owner", "skill"]:
        errors.append("authority-hierarchy-direction-invalid")
    nodes = hierarchy.get("nodes", {})
    if nodes.get("paishu-ceo-agent") != {
        "role": "highest-bounded-execution-integrator",
        "source_authority": False,
        "approval_authority": False,
        "platform_authority": False,
        "global_router": False,
        "dispatch_targets": ["domain-owner"],
    }:
        errors.append("authority-hierarchy-ceo-boundary-invalid")
    if nodes.get("domain-owner") != {
        "role": "domain-director",
        "registered_domain_required": True,
        "cross_owner_authority": False,
        "dispatch_targets": ["skill"],
    }:
        errors.append("authority-hierarchy-owner-boundary-invalid")
    if nodes.get("skill") != {
        "role": "subordinate-capability",
        "active_dispatch_owner_cardinality": 1,
        "source_authority": False,
        "approval_authority": False,
        "platform_authority": False,
        "may_escalate_privilege": False,
        "dispatch_targets": [],
    }:
        errors.append("authority-hierarchy-skill-boundary-invalid")
    if hierarchy.get("allowed_edges") != [
        ["paishu-ceo-agent", "domain-owner"],
        ["domain-owner", "skill"],
    ]:
        errors.append("authority-hierarchy-allowed-edges-invalid")
    if hierarchy.get("forbidden_edges") != [
        ["domain-owner", "paishu-ceo-agent"],
        ["skill", "domain-owner"],
        ["skill", "paishu-ceo-agent"],
        ["paishu-ceo-agent", "skill"],
        ["host", "skill"],
        ["domain-owner", "host"],
        ["skill", "host"],
    ]:
        errors.append("authority-hierarchy-forbidden-edges-invalid")

    if data.get("coordination_routing_edges") != [["host", "domain-owner"]]:
        errors.append("authority-hierarchy-coordination-routing-invalid")
    if data.get("entry_conditions") != {
        "host-to-domain-owner": {
            "ceo_scope_outcome": "NARROW_OWNER",
            "remaining_host_gates": "resolved",
            "registered_domain_owner_required": True,
        },
        "paishu-ceo-agent-to-domain-owner": {
            "ceo_scope_outcome": "DELEGATE",
            "bounded_ceo_owned_scope_required": True,
        },
    }:
        errors.append("authority-hierarchy-entry-conditions-invalid")
    if data.get("host_boundary") != {
        "role": "coordination-routing-entry",
        "domain_owner": False,
        "source_authority": False,
        "approval_authority": False,
        "platform_authority": False,
        "direct_skill_dispatch": False,
    }:
        errors.append("authority-hierarchy-host-boundary-invalid")
    if data.get("cleanup_governance_owner") != "paishu-cleaner-agent":
        errors.append("authority-hierarchy-cleanup-owner-invalid")
    if data.get("cleanup_governance_boundary") != {
        "scope": "ordinary-cleanup-triage-and-continuation",
        "priority_labels": ["P0", "P1", "P2", "P3", "P4"],
        "mutation_authority": False,
        "priority_labels_grant_mutation_authority": False,
        "mutation_requires": [
            "applicable-a3-a4",
            "exact-plan",
            "platform-permission",
            "engine-capability",
        ],
        "prohibited_cleanup_executors": [
            "paishu-ceo-agent",
            "domain-owner",
            "skill",
        ],
    }:
        errors.append("authority-hierarchy-cleanup-boundary-invalid")

    directors = data.get("domain_directors")
    expected_directors = [
        {"id": identifier, "role_mesh_role": role, "display": display}
        for identifier, role, display in EXPECTED_DIRECTORS
    ]
    if directors != expected_directors:
        errors.append("authority-hierarchy-directors-invalid")
    else:
        for identifier, role, display in EXPECTED_DIRECTORS:
            if f"| {role} | {display} |" not in role_mesh_text:
                errors.append(f"authority-hierarchy-role-mesh-drift:{identifier}")
    expected_executive_agents = [
        {
            "id": "cto",
            "agent_name": "paishu-cto-agent",
            "display": "CTO",
            "owned_domains": [
                "technology-strategy",
                "engineering-architecture",
                "product-technical-delivery",
                "technical-risk",
            ],
        },
        {
            "id": "cfo",
            "agent_name": "paishu-cfo-agent",
            "display": "CFO",
            "owned_domains": [
                "finance-strategy",
                "budget-cost",
                "capital-planning",
                "financial-risk",
            ],
        },
        {
            "id": "cio",
            "agent_name": "paishu-cio-agent",
            "display": "CIO",
            "owned_domains": [
                "information-systems",
                "data-governance",
                "digital-transformation",
                "enterprise-it-security-coordination",
            ],
        },
        {
            "id": "coo",
            "agent_name": "paishu-coo-agent",
            "display": "COO",
            "owned_domains": [
                "operations-strategy",
                "operating-cadence",
                "process-execution",
                "cross-functional-coordination",
            ],
        },
        {
            "id": "cro",
            "agent_name": "paishu-cro-agent",
            "display": "CRO",
            "owned_domains": [
                "enterprise-risk",
                "market-risk",
                "financial-risk-coordination",
                "operational-risk",
            ],
        },
        {
            "id": "cmo",
            "agent_name": "paishu-cmo-agent",
            "display": "CMO",
            "owned_domains": [
                "marketing-strategy",
                "market-insight",
                "campaign-growth",
                "customer-acquisition",
            ],
        },
        {
            "id": "cdo",
            "agent_name": "paishu-cdo-agent",
            "display": "CDO",
            "owned_domains": [
                "data-strategy",
                "analytics",
                "metrics-decisioning",
                "data-governance-coordination",
                "data-asset-management",
                "data-value-realization",
                "enterprise-digital-transformation",
                "digital-business-coordination",
                "data-culture",
            ],
        },
        {
            "id": "cco",
            "agent_name": "paishu-cco-agent",
            "display": "CCO",
            "owned_domains": [
                "compliance-strategy",
                "regulatory-controls",
                "policy-governance",
                "compliance-risk",
            ],
        },
        {
            "id": "cbo",
            "agent_name": "paishu-cbo-agent",
            "display": "CBO",
            "owned_domains": [
                "brand-strategy",
                "brand-identity",
                "brand-voice",
                "brand-communications",
            ],
        },
        {
            "id": "cno",
            "agent_name": "paishu-cno-agent",
            "display": "CNO",
            "owned_domains": [
                "negotiation-strategy",
                "deal-structure",
                "partnership-negotiation",
                "stakeholder-alignment",
            ],
        },
        {
            "id": "cqo",
            "agent_name": "paishu-cqo-agent",
            "display": "CQO",
            "owned_domains": [
                "quality-strategy",
                "quality-management",
                "standards-assurance",
                "service-quality",
            ],
        },
        {
            "id": "cgo",
            "agent_name": "paishu-cgo-agent",
            "display": "CGO",
            "owned_domains": [
                "growth-strategy",
                "funnel-optimization",
                "user-growth",
                "revenue-growth",
            ],
        },
    ]
    executive_agents = data.get("executive_domain_agents")
    if not isinstance(executive_agents, list) or len(executive_agents) != len(expected_executive_agents):
        errors.append("authority-hierarchy-executive-agents-invalid")
    else:
        by_id = {
            row.get("id"): row
            for row in executive_agents
            if isinstance(row, dict) and isinstance(row.get("id"), str)
        }
        if set(by_id) != {row["id"] for row in expected_executive_agents}:
            errors.append("authority-hierarchy-executive-agents-invalid")
        for expected in expected_executive_agents:
            row = by_id.get(expected["id"])
            if not isinstance(row, dict):
                continue
            if (
                row.get("agent_name") != expected["agent_name"]
                or row.get("display") != expected["display"]
                or row.get("domain_owner") is not True
                or row.get("reports_to") != "paishu-ceo-agent"
                or row.get("owned_domains") != expected["owned_domains"]
                or row.get("can_dispatch_skills") is not True
                or row.get("dispatch_path") != [
                    "paishu-ceo-agent",
                    expected["agent_name"],
                    "skill",
                ]
            ):
                errors.append("authority-hierarchy-executive-agents-invalid")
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
                    errors.append("authority-hierarchy-executive-agent-boundary-invalid")
                    break
    if data.get("coordination_roles_not_domain_directors") != ["Visible Assistant", "Host"]:
        errors.append("authority-hierarchy-coordination-roles-invalid")
    if data.get("enforcement") != {
        "reverse_privilege": "deny",
        "direct_skill_escalation": "deny",
        "unregistered_cross_owner_interference": "deny",
        "canonical_source_override": "deny",
        "approval_manufacture": "deny",
        "platform_permission_manufacture": "deny",
        "third_active_route": "deny",
        "global_router_expansion": "deny",
    }:
        errors.append("authority-hierarchy-enforcement-invalid")
    if data.get("external_constraints") != {
        "system_developer_user_project_precedence": "preserved",
        "host_platform_permission_required": True,
        "approval_does_not_create_platform_permission": True,
        "platform_permission_does_not_create_approval": True,
    }:
        errors.append("authority-hierarchy-external-constraints-invalid")
    return errors


def main() -> None:
    errors: list[str] = []
    try:
        data = json.loads(CONTRACT.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        data = {}
        errors.append(f"contract-unreadable:{exc}")
    try:
        authority = json.loads(AUTHORITY_REGISTRY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        authority = {}
        errors.append("authority-hierarchy-unreadable")

    version = data.get("runtime_version")
    compatibility_version = data.get("compatibility_version")
    active = data.get("active_prompt_files", {})
    expected = {
        "runtime": f"codex-prompt-v{compatibility_version}-runtime.md",
        "full": f"codex-prompt-v{compatibility_version}-full.md",
    } if isinstance(compatibility_version, str) else {}
    if data.get("schema_version") != 3:
        errors.append("schema-version-invalid")
    if not isinstance(version, str) or not RUNTIME_VERSION_PATTERN.fullmatch(version):
        errors.append("runtime-version-invalid")
    if (
        not isinstance(compatibility_version, str)
        or not COMPATIBILITY_VERSION_PATTERN.fullmatch(compatibility_version)
    ):
        errors.append("compatibility-version-invalid")
    if active != expected:
        errors.append("active-prompt-files-invalid")
    manifest_text = PORTABLE_MANIFEST.read_text(encoding="utf-8") if PORTABLE_MANIFEST.is_file() else ""
    expected_manifest_claim = (
        f"schema `3` currently declares Runtime `{version}` with compatibility surface `{compatibility_version}`"
    )
    if expected_manifest_claim not in manifest_text:
        errors.append("portable-manifest-runtime-claim-invalid")
    if data.get("user_facing_action_model") != {
        "labels": ["A1", "A2"],
        "legacy_internal_phase_map": {"A1": "A3", "A2": "A4"},
        "explicit_user_authorization_required_for": ["A2"],
        "host_platform_permission_is_independent": True,
    }:
        errors.append("user-facing-action-model-invalid")
    if data.get("portable_skill_authority") != "portable-runtime/.codex/skills":
        errors.append("portable-authority-invalid")
    if data.get("portable_custom_agent_authority") != "portable-runtime/.codex/agents":
        errors.append("portable-custom-agent-authority-invalid")
    if data.get("portable_runtime_authority") != "portable-runtime":
        errors.append("portable-runtime-authority-invalid")
    if data.get("runtime_authority_domain") != "canonical-portable":
        errors.append("runtime-authority-domain-invalid")
    if data.get("runtime_authority_companion_sources") != [
        "00_RUNTIME_GOVERNANCE/state/runtime-version.json",
        "skill_system/codex-v5",
    ]:
        errors.append("runtime-authority-companion-sources-invalid")
    if set(data.get("release_contracts", [])) != REQUIRED_CONTRACTS:
        errors.append("release-contracts-invalid")
    actual = {path.name for path in PROMPT_DIR.glob("*.md")}
    if actual != set(expected.values()):
        errors.append("prompt-directory-not-current-only")
    for filename in expected.values():
        text = (PROMPT_DIR / filename).read_text(encoding="utf-8") if (PROMPT_DIR / filename).is_file() else ""
        for marker in (
            f"V{compatibility_version}",
            f"(v{compatibility_version})",
            f"Prompt Revision {version}",
            "最小角色激活",
            "dialogue title display",
            "编排专家彼得",
            "架构专家马丁",
            "运行时依赖一致性",
            "CEO_SCOPE_V1",
            "CLEANER_SCOPE_V1",
            "paishu-cleaner-agent",
            "GOVERNANCE_MASTER_SCOPE_V1",
            "GOVERNANCE_MASTER",
            "governance-master/route-plan-v1",
            "direct_dispatch=false",
            "S1_FAST",
            "S2_DEEP",
            "deep_scan_queue",
            "P0",
            "P1",
            "P2",
            "P3",
            "AUDIT_HIGH_RISK",
            "REVIEW_HIGH_RISK_SELECTION",
            "paishu-cleaner/high-risk-audit-report-v1",
            "paishu-cleaner/high-risk-review-intake-v1",
            "【PAISHU 高风险治理资产选择单 v1】",
            "mutation_authority=false",
            "STATUS",
            "AUDIT",
            "REMEDIATE",
            "handler preflight",
            "error_class",
            "error_code",
            "post-claim",
            "lease",
            "prewrite validation",
            "原子 replace",
            "host/platform permission",
            "VERIFY-BUILD-CURRENT-PACKAGE",
            "Current-dependent parity",
            "restore",
            "freshness",
            "Canonical Portable",
            "A3",
            "A4",
            "A1 -> legacy/internal A3",
            "A2 -> legacy/internal A4",
            "CEO -> Owner -> Skill",
            "EXECUTIVE_OWNER_DISPATCH_V1",
            "Host -> Owner Agent -> Skill",
            "executive-skill-capability-map.json",
            "reverse privilege",
            "cross-owner",
            "global router",
            "P4",
            "paishu-cleaner/scan-report-v2",
            "project-execution-profile-v1",
            "app-delivery-evidence-v1",
            "protected-assets-manifest-v1",
            "source-changed invalidation",
            "environment_bindings",
            "no-literal-values",
            "actual profile bytes",
            "actual protected manifest bytes",
            "--current-source-sha256",
        ):
            if marker not in text:
                errors.append(f"prompt-marker-missing:{filename}:{marker}")
        for marker in ("portable-runtime/.codex/agents", "$CODEX_HOME/agents"):
            if marker not in text:
                errors.append(f"custom-agent-marker-missing:{filename}:{marker}")

    dependencies = data.get("runtime_dependency_versions", {})
    if not isinstance(dependencies, dict) or set(dependencies) != {
        "role_mesh",
        "routing_core",
        "skill_router",
        "paishu_ceo_agent",
        "paishu_cleaner_agent",
        "authority_hierarchy",
        "application_delivery",
    }:
        errors.append("runtime-dependency-contract-invalid")
    if isinstance(dependencies, dict):
        for dependency_name, dependency in sorted(dependencies.items()):
            dependency_path = dependency.get("path") if isinstance(dependency, dict) else None
            dependency_markers = dependency.get("required_markers") if isinstance(dependency, dict) else None
            if not isinstance(dependency_path, str) or not isinstance(dependency_markers, list) or not dependency_markers:
                errors.append(f"runtime-dependency-invalid:{dependency_name}")
                continue
            path = PROJECT / dependency_path
            text = path.read_text(encoding="utf-8") if path.is_file() else ""
            for marker in dependency_markers:
                if not isinstance(marker, str) or marker not in text:
                    errors.append(f"runtime-dependency-marker-missing:{dependency_path}:{marker}")

    role_mesh_path = PROJECT / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-mesh-style.md"
    role_mesh_text = role_mesh_path.read_text(encoding="utf-8") if role_mesh_path.is_file() else ""
    errors.extend(validate_authority_hierarchy(authority, role_mesh_text))

    result = {
        "ok": not errors,
        "runtime_version": data.get("runtime_version"),
        "compatibility_version": data.get("compatibility_version"),
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

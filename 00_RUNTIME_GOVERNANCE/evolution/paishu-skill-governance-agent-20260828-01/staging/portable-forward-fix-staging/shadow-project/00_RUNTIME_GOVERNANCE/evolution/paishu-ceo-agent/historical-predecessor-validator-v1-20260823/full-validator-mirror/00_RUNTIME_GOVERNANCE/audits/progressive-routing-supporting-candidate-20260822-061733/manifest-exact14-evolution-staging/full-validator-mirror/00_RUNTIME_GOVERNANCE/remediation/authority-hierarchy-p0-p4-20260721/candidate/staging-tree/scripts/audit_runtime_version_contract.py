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
REQUIRED_CONTRACTS = {
    "minimal-role-activation",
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
    "portable-unique-canonical-source",
    "portable-a3-audited-first-promotion",
    "live-current-a4-derived-surfaces",
    "ceo-owner-skill-one-way-execution",
    "no-reverse-privilege-or-cross-owner-interference",
    "no-third-route-or-global-router-expansion",
    "cleaner-p0-p4-priority-schema",
}
VERSION_PATTERN = re.compile(r"^\d+\.\d+$")

EXPECTED_DIRECTORS = [
    ("architect", "Architect", "范冰冰（架构师）"),
    ("coder", "Coder", "唐嫣（编码师）"),
    ("debugger", "Debugger", "杨幂（调试师）"),
    ("project-assistant", "Project Assistant", "赵丽颖（项目助手）"),
    ("rule-governor", "Rule Governor", "章子怡（规则师）"),
    ("information-expert", "Information Expert", "周迅（信息专家）"),
    ("content-expert", "Content Expert", "高圆圆（文案专家）"),
    ("office-expert", "Office Expert", "林志玲（办公专家）"),
    ("product-expert", "Product Expert", "舒淇（产品专家）"),
    ("design-expert", "Design Expert", "倪妮（设计专家）"),
    ("security-expert", "Security Expert", "俞飞鸿（安全专家）"),
    ("automation-expert", "Automation Expert", "佟丽娅（自动化专家）"),
    ("runtime-agent-expert", "Runtime Agent Expert", "刘诗诗（智体专家）"),
    ("multimedia-expert", "Multimedia Expert", "张雨绮（多媒体专家）"),
]


def validate_authority_hierarchy(data: object, role_mesh_text: str) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["authority-hierarchy-unreadable"]
    if data.get("schema_version") != "paishu-ceo-agent/authority-hierarchy-registry-v1":
        errors.append("authority-hierarchy-schema-invalid")
    if data.get("registry_version") != "1.2.0":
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
    active = data.get("active_prompt_files", {})
    expected = {
        "runtime": f"codex-prompt-v{version}-runtime.md",
        "full": f"codex-prompt-v{version}-full.md",
    } if isinstance(version, str) else {}
    if data.get("schema_version") != 2:
        errors.append("schema-version-invalid")
    if not isinstance(version, str) or not VERSION_PATTERN.fullmatch(version):
        errors.append("runtime-version-invalid")
    if active != expected:
        errors.append("active-prompt-files-invalid")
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
            f"V{version}",
            f"(v{version})",
            "最小角色激活",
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
            "CEO -> Owner -> Skill",
            "reverse privilege",
            "cross-owner",
            "global router",
            "P4",
            "paishu-cleaner/scan-report-v2",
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

    result = {"ok": not errors, "runtime_version": data.get("runtime_version"), "errors": errors}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

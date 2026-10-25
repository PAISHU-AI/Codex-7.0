#!/usr/bin/env python3
"""Validate PAISHU runtime routing controls with positive and negative cases.

This script imports the existing CEO, Cleaner, Governance Master, and Content
Design routing policies, then validates the post-gate Executive Owner dispatch
contract from the registered Agent inventory. It also statically verifies the
non-route Project Control Host discipline. It is read-only and does not spawn
Agents, create queues, sync Live, rebuild Current, or mutate files.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]
AUTHORITY_REGISTRY = Path(
    "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/authority-hierarchy-registry.json"
)
EXECUTIVE_CAPABILITY_MAP = Path(
    "portable-runtime/.codex/agents/paishu-ceo-agent/contracts/executive-skill-capability-map.json"
)
ROUTING_CORE = Path("portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md")
ROLE_HOST_STYLE = Path("portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-host-style.md")
CEO_AGENT_RUNTIME = Path("portable-runtime/.codex/agents/paishu-ceo-agent/AGENT_RUNTIME.md")

SEMANTIC_OWNER_BY_DOMAIN = {
    "technology-strategy": "paishu-cto-agent",
    "engineering-architecture": "paishu-cto-agent",
    "product-technical-delivery": "paishu-cto-agent",
    "technical-risk": "paishu-cto-agent",
    "technical-design": "paishu-cto-agent",
    "code-architecture": "paishu-cto-agent",
    "api": "paishu-cto-agent",
    "backend": "paishu-cto-agent",
    "frontend": "paishu-cto-agent",
    "database": "paishu-cto-agent",
    "finance-strategy": "paishu-cfo-agent",
    "budget-cost": "paishu-cfo-agent",
    "capital-planning": "paishu-cfo-agent",
    "financial-risk": "paishu-cfo-agent",
    "finance-model": "paishu-cfo-agent",
    "budget": "paishu-cfo-agent",
    "forecast": "paishu-cfo-agent",
    "cashflow": "paishu-cfo-agent",
    "information-systems": "paishu-cio-agent",
    "data-governance": "paishu-cio-agent",
    "digital-transformation": "paishu-cio-agent",
    "enterprise-it-security-coordination": "paishu-cio-agent",
    "enterprise-it": "paishu-cio-agent",
    "security-coordination": "paishu-cio-agent",
    "vendor-procurement": "paishu-cio-agent",
    "operations-strategy": "paishu-coo-agent",
    "operating-cadence": "paishu-coo-agent",
    "process-execution": "paishu-coo-agent",
    "cross-functional-coordination": "paishu-coo-agent",
    "sop": "paishu-coo-agent",
    "runbook": "paishu-coo-agent",
    "pmo": "paishu-coo-agent",
    "enterprise-risk": "paishu-cro-agent",
    "market-risk": "paishu-cro-agent",
    "financial-risk-coordination": "paishu-cro-agent",
    "operational-risk": "paishu-cro-agent",
    "risk-register": "paishu-cro-agent",
    "control-matrix": "paishu-cro-agent",
    "marketing-strategy": "paishu-cmo-agent",
    "market-insight": "paishu-cmo-agent",
    "campaign-growth": "paishu-cmo-agent",
    "customer-acquisition": "paishu-cmo-agent",
    "data-strategy": "paishu-cdo-agent",
    "analytics": "paishu-cdo-agent",
    "metrics-decisioning": "paishu-cdo-agent",
    "data-asset-management": "paishu-cdo-agent",
    "kpi": "paishu-cdo-agent",
    "reporting": "paishu-cdo-agent",
    "compliance-strategy": "paishu-cco-agent",
    "regulatory-controls": "paishu-cco-agent",
    "policy-governance": "paishu-cco-agent",
    "compliance-risk": "paishu-cco-agent",
    "privacy-control": "paishu-cco-agent",
    "brand-strategy": "paishu-cbo-agent",
    "brand-identity": "paishu-cbo-agent",
    "brand-voice": "paishu-cbo-agent",
    "brand-communications": "paishu-cbo-agent",
    "negotiation-strategy": "paishu-cno-agent",
    "deal-structure": "paishu-cno-agent",
    "partnership-negotiation": "paishu-cno-agent",
    "stakeholder-alignment": "paishu-cno-agent",
    "deal-room": "paishu-cno-agent",
    "quality-strategy": "paishu-cqo-agent",
    "quality-management": "paishu-cqo-agent",
    "standards-assurance": "paishu-cqo-agent",
    "service-quality": "paishu-cqo-agent",
    "qa": "paishu-cqo-agent",
    "testing": "paishu-cqo-agent",
    "release-acceptance": "paishu-cqo-agent",
    "growth-strategy": "paishu-cgo-agent",
    "funnel-optimization": "paishu-cgo-agent",
    "user-growth": "paishu-cgo-agent",
    "revenue-growth": "paishu-cgo-agent",
}

SEMANTIC_OWNER_FIELDS = (
    "final_artifact_domain",
    "decision_domain",
    "task_domain",
    "artifact_type",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate runtime routing controls.")
    parser.add_argument("--root", type=Path, default=PROJECT)
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    return parser.parse_args()


def load_module(name: str, path: Path) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load module: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def read_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return {}
    return payload if isinstance(payload, dict) else {}


def ceo_cases() -> list[dict[str, Any]]:
    base = {
        "schema_version": "CEO_SCOPE_V1",
        "requested_mode": None,
        "explicit_agent_request": False,
        "complete_owner_environment": False,
        "governed_runtime_asset_package": False,
        "package_profile": None,
        "requested_capability_source": None,
        "asset_layers": [],
        "g_domains": [],
        "cross_layer_governance": False,
        "acceptance_gates": [],
        "repeated_work_review": False,
        "skill_lifecycle_stages": [],
        "agent_evolution_requested": False,
        "separate_evolution_transaction": False,
        "frozen_evaluation_required": False,
        "background_operation_requested": False,
        "credential_export_requested": False,
        "unbounded_router_requested": False,
        "raw_session_access_requested": False,
    }
    return [
        {
            "id": "ceo-global-control-positive",
            "signals": {
                **base,
                "task_kind": "global_control_plane",
                "requested_mode": "AUDIT",
                "asset_layers": ["skills", "custom_agents", "memories", "rules"],
                "g_domains": ["G01", "G02", "G03"],
                "cross_layer_governance": True,
                "acceptance_gates": ["evidence", "portable_live_parity"],
            },
            "expected_delegate": True,
            "expected_scope": "GLOBAL_CONTROL_PLANE",
            "expected_mode": "AUDIT",
        },
        {
            "id": "ceo-narrow-owner-negative",
            "signals": {**base, "task_kind": "narrow_owner"},
            "expected_delegate": False,
            "expected_scope": "NARROW_OWNER",
            "expected_mode": "NONE",
        },
        {
            "id": "ceo-background-negative",
            "signals": {**base, "task_kind": "global_control_plane", "background_operation_requested": True},
            "expected_delegate": False,
            "expected_scope": "BACKGROUND_AUTOMATION",
            "expected_mode": "NONE",
        },
    ]


def cleaner_cases(root: Path) -> list[dict[str, Any]]:
    target = str(root.resolve())
    base = {
        "schema_version": "CLEANER_SCOPE_V1",
        "requested_mode": None,
        "scan_tier": None,
        "deep_scan_requested": False,
        "explicit_agent_request": False,
        "target_roots": [],
        "single_file_operation": False,
        "code_cleanup_or_refactor": False,
        "records_lifecycle": False,
        "ceo_scope_match": False,
        "background_operation_requested": False,
        "scheduled_operation_requested": False,
        "unbounded_scan_requested": False,
    }
    return [
        {
            "id": "cleaner-scan-positive",
            "signals": {**base, "intent": "cleanup_scan", "target_roots": [target]},
            "expected_delegate": True,
            "expected_scope": "CLEANER_SCOPE",
            "expected_mode": "SCAN",
        },
        {
            "id": "cleaner-code-cleanup-negative",
            "signals": {**base, "intent": "code_cleanup", "target_roots": [target], "code_cleanup_or_refactor": True},
            "expected_delegate": False,
            "expected_scope": "NARROW_OWNER",
            "expected_mode": "NONE",
        },
        {
            "id": "cleaner-ceo-precedence-negative",
            "signals": {**base, "intent": "cleanup_scan", "target_roots": [target], "ceo_scope_match": True},
            "expected_delegate": False,
            "expected_scope": "CEO_SCOPE_V1",
            "expected_mode": "NONE",
        },
    ]


def governance_master_cases() -> list[dict[str, Any]]:
    base = {
        "schema_version": "GOVERNANCE_MASTER_SCOPE_V1",
        "ceo_scope": "NARROW_OWNER",
        "ceo_delegate": False,
        "ceo_safety_disposition": "continue",
        "cleaner_scope": "NARROW_OWNER",
        "cleaner_delegate": False,
        "cleaner_safety_disposition": "continue",
        "domains": [],
        "owner_boundaries": [],
        "bounded_scope": True,
        "mutation_requested": False,
        "background_operation_requested": False,
        "unbounded_router_requested": False,
        "secret_or_raw_session_requested": False,
    }
    return [
        {
            "id": "governance-master-positive",
            "signals": {
                **base,
                "intent": "governance_dashboard",
                "domains": ["runtime_state", "memory_governance"],
                "owner_boundaries": ["runtime-agent-expert", "project-assistant"],
            },
            "expected_delegate": True,
            "expected_scope": "GOVERNANCE_MASTER_COORDINATION",
            "expected_mode": "GOVERNANCE_MASTER",
        },
        {
            "id": "governance-master-single-owner-negative",
            "signals": {
                **base,
                "intent": "governance_dashboard",
                "domains": ["runtime_state"],
                "owner_boundaries": ["runtime-agent-expert"],
            },
            "expected_delegate": False,
            "expected_scope": "NARROW_OWNER",
            "expected_mode": "NONE",
        },
        {
            "id": "governance-master-upstream-ceo-negative",
            "signals": {
                **base,
                "intent": "governance_dashboard",
                "ceo_scope": "GLOBAL_CONTROL_PLANE",
                "ceo_delegate": True,
                "domains": ["runtime_state", "memory_governance"],
                "owner_boundaries": ["runtime-agent-expert", "project-assistant"],
            },
            "expected_delegate": False,
            "expected_scope": "CEO_REEVALUATION_REQUIRED",
            "expected_mode": "NONE",
        },
    ]


def content_design_cases() -> list[dict[str, Any]]:
    base = {
        "schema_version": "paishu-content-design-agent/routing-signals-v1",
        "requested_mode": None,
        "content_asset": False,
        "final_or_near_final": False,
        "carriers": [],
        "cross_owner_package": False,
        "includes_still_image": False,
        "includes_office_file": False,
        "source_material_available": False,
        "asks_direct_image_generation": False,
        "asks_runtime_governance": False,
        "asks_cleanup": False,
        "asks_remote_provider": False,
        "asks_code_change": False,
    }
    return [
        {
            "id": "content-design-transform-positive",
            "signals": {
                **base,
                "task_kind": "single_content",
                "requested_mode": "TRANSFORM",
                "content_asset": True,
                "final_or_near_final": True,
                "carriers": ["markdown", "text"],
                "source_material_available": True,
            },
            "expected_accept": True,
            "expected_status": "accepted",
            "expected_mode": "TRANSFORM",
        },
        {
            "id": "content-design-waiting-input-positive",
            "signals": {
                **base,
                "task_kind": "single_content",
                "content_asset": True,
                "final_or_near_final": True,
                "carriers": ["text"],
                "source_material_available": False,
            },
            "expected_accept": True,
            "expected_status": "waiting_input",
            "expected_mode": "PLAN",
        },
        {
            "id": "content-design-runtime-governance-negative",
            "signals": {**base, "task_kind": "runtime_governance", "asks_runtime_governance": True},
            "expected_accept": False,
            "expected_status": "redirect",
            "expected_mode": "NONE",
        },
        {
            "id": "content-design-pure-image-negative",
            "signals": {
                **base,
                "task_kind": "still_image_only",
                "final_or_near_final": True,
                "carriers": ["still_image"],
                "includes_still_image": True,
                "source_material_available": True,
                "asks_direct_image_generation": True,
            },
            "expected_accept": False,
            "expected_status": "redirect",
            "expected_mode": "NONE",
        },
    ]


def executive_owner_cases() -> list[dict[str, Any]]:
    base = {
        "schema_version": "EXECUTIVE_OWNER_DISPATCH_V1",
        "ceo_delegate": False,
        "cleaner_delegate": False,
        "governance_master_delegate": False,
        "content_design_accept": False,
        "primary_owner_candidates": [],
        "agent_discovered": True,
    }
    return [
        {
            "id": "executive-owner-cto-positive",
            "signals": {
                **base,
                "primary_owner_candidates": ["paishu-cto-agent"],
            },
            "expected_delegate": True,
            "expected_scope": "EXECUTIVE_OWNER",
            "expected_mode": "OWNER_DISPATCH",
            "expected_owner": "paishu-cto-agent",
        },
        {
            "id": "executive-owner-finance-semantic-positive",
            "signals": {
                **base,
                "requires_owner_coordination": True,
                "final_artifact_domain": "finance-model",
            },
            "expected_delegate": True,
            "expected_scope": "EXECUTIVE_OWNER",
            "expected_mode": "OWNER_DISPATCH",
            "expected_owner": "paishu-cfo-agent",
        },
        {
            "id": "executive-owner-cio-semantic-positive",
            "signals": {
                **base,
                "requires_owner_coordination": True,
                "final_artifact_domain": "enterprise-it",
            },
            "expected_delegate": True,
            "expected_scope": "EXECUTIVE_OWNER",
            "expected_mode": "OWNER_DISPATCH",
            "expected_owner": "paishu-cio-agent",
        },
        {
            "id": "executive-owner-coo-semantic-positive",
            "signals": {
                **base,
                "requires_owner_coordination": True,
                "final_artifact_domain": "operating-cadence",
            },
            "expected_delegate": True,
            "expected_scope": "EXECUTIVE_OWNER",
            "expected_mode": "OWNER_DISPATCH",
            "expected_owner": "paishu-coo-agent",
        },
        {
            "id": "executive-owner-cmo-semantic-positive",
            "signals": {
                **base,
                "requires_owner_coordination": True,
                "final_artifact_domain": "marketing-strategy",
            },
            "expected_delegate": True,
            "expected_scope": "EXECUTIVE_OWNER",
            "expected_mode": "OWNER_DISPATCH",
            "expected_owner": "paishu-cmo-agent",
        },
        {
            "id": "executive-owner-cdo-semantic-positive",
            "signals": {
                **base,
                "requires_owner_coordination": True,
                "final_artifact_domain": "analytics",
            },
            "expected_delegate": True,
            "expected_scope": "EXECUTIVE_OWNER",
            "expected_mode": "OWNER_DISPATCH",
            "expected_owner": "paishu-cdo-agent",
        },
        {
            "id": "executive-owner-compliance-semantic-positive",
            "signals": {
                **base,
                "requires_owner_coordination": True,
                "decision_domain": "policy-governance",
            },
            "expected_delegate": True,
            "expected_scope": "EXECUTIVE_OWNER",
            "expected_mode": "OWNER_DISPATCH",
            "expected_owner": "paishu-cco-agent",
        },
        {
            "id": "executive-owner-cbo-semantic-positive",
            "signals": {
                **base,
                "requires_owner_coordination": True,
                "final_artifact_domain": "brand-identity",
            },
            "expected_delegate": True,
            "expected_scope": "EXECUTIVE_OWNER",
            "expected_mode": "OWNER_DISPATCH",
            "expected_owner": "paishu-cbo-agent",
        },
        {
            "id": "executive-owner-cno-semantic-positive",
            "signals": {
                **base,
                "requires_owner_coordination": True,
                "final_artifact_domain": "deal-room",
            },
            "expected_delegate": True,
            "expected_scope": "EXECUTIVE_OWNER",
            "expected_mode": "OWNER_DISPATCH",
            "expected_owner": "paishu-cno-agent",
        },
        {
            "id": "executive-owner-cqo-semantic-positive",
            "signals": {
                **base,
                "requires_owner_coordination": True,
                "final_artifact_domain": "quality-management",
            },
            "expected_delegate": True,
            "expected_scope": "EXECUTIVE_OWNER",
            "expected_mode": "OWNER_DISPATCH",
            "expected_owner": "paishu-cqo-agent",
        },
        {
            "id": "executive-owner-cgo-semantic-positive",
            "signals": {
                **base,
                "requires_owner_coordination": True,
                "final_artifact_domain": "revenue-growth",
            },
            "expected_delegate": True,
            "expected_scope": "EXECUTIVE_OWNER",
            "expected_mode": "OWNER_DISPATCH",
            "expected_owner": "paishu-cgo-agent",
        },
        {
            "id": "executive-owner-final-artifact-precedence-positive",
            "signals": {
                **base,
                "requires_owner_coordination": True,
                "final_artifact_domain": "risk-register",
                "decision_domain": "budget-cost",
                "task_domain": "enterprise-it-security-coordination",
            },
            "expected_delegate": True,
            "expected_scope": "EXECUTIVE_OWNER",
            "expected_mode": "OWNER_DISPATCH",
            "expected_owner": "paishu-cro-agent",
        },
        {
            "id": "executive-owner-upstream-ceo-negative",
            "signals": {
                **base,
                "ceo_delegate": True,
                "primary_owner_candidates": ["paishu-cto-agent"],
            },
            "expected_delegate": False,
            "expected_scope": "CEO_SCOPE_V1",
            "expected_mode": "NONE",
        },
        {
            "id": "executive-owner-multiple-primary-negative",
            "signals": {
                **base,
                "primary_owner_candidates": [
                    "paishu-cto-agent",
                    "paishu-cio-agent",
                ],
            },
            "expected_delegate": False,
            "expected_scope": "MANUAL_CHECK",
            "expected_mode": "NONE",
        },
        {
            "id": "executive-owner-semantic-ambiguous-negative",
            "signals": {
                **base,
                "requires_owner_coordination": True,
                "final_artifact_domain": ["finance-model", "risk-register"],
            },
            "expected_delegate": False,
            "expected_scope": "MANUAL_CHECK",
            "expected_mode": "NONE",
        },
        {
            "id": "executive-owner-no-coordination-negative",
            "signals": {
                **base,
                "requires_owner_coordination": False,
                "task_domain": "general-question",
            },
            "expected_delegate": False,
            "expected_scope": "NARROW_OWNER",
            "expected_mode": "NONE",
        },
        {
            "id": "executive-owner-undiscovered-negative",
            "signals": {
                **base,
                "primary_owner_candidates": ["paishu-cfo-agent"],
                "agent_discovered": False,
            },
            "expected_delegate": False,
            "expected_scope": "MANUAL_CHECK",
            "expected_mode": "NONE",
        },
    ]


def host_project_control_cases() -> list[dict[str, Any]]:
    """Return static contract cases; this is not an executable Host router."""
    base = {
        "higher_precedence_controls_resolved": True,
        "higher_precedence_gate_retains_task": False,
        "multiple_independent_tasks_with_dependencies": False,
        "multiple_executors_owners_or_agents": False,
        "long_running_or_resumable": False,
        "materially_high_risk": False,
        "compatible_current_record": False,
        "durable_task": False,
        "independent_review_required": False,
        "distinct_reviewer_evidence": False,
    }
    return [
        {
            "id": "host-project-control-dependent-work-positive",
            "signals": {
                **base,
                "multiple_independent_tasks_with_dependencies": True,
                "durable_task": True,
            },
            "expected": {
                "applies": True,
                "next_pre_dispatch_step": "create_concise_brief_before_new_dispatch",
                "reuse_status": "no_compatible_record",
                "ledger_status": "durable_record_required",
                "independent_review_status": "not_required",
                "final_acceptance_status": "not_performed",
                "new_dispatch_authority": False,
            },
        },
        {
            "id": "host-project-control-reuse-before-dispatch-positive",
            "signals": {
                **base,
                "multiple_executors_owners_or_agents": True,
                "compatible_current_record": True,
                "durable_task": True,
            },
            "expected": {
                "applies": True,
                "next_pre_dispatch_step": "reuse_compatible_record",
                "reuse_status": "reused_before_new_dispatch",
                "ledger_status": "existing_durable_record_reused",
                "new_dispatch_authority": False,
            },
        },
        {
            "id": "host-project-control-retained-agent-reuse-positive",
            "signals": {
                **base,
                "higher_precedence_gate_retains_task": True,
                "compatible_current_record": True,
            },
            "expected": {
                "applies": False,
                "next_pre_dispatch_step": "reuse_compatible_record",
                "reuse_status": "reused_before_new_dispatch",
                "new_dispatch_authority": False,
            },
        },
        {
            "id": "host-project-control-simple-single-owner-negative",
            "signals": base,
            "expected": {
                "applies": False,
                "next_pre_dispatch_step": "normal_single_owner_path",
                "reuse_status": "not_required",
                "brief_status": "not_required",
                "ledger_status": "none",
                "independent_review_status": "not_required",
                "new_dispatch_authority": False,
            },
        },
        {
            "id": "host-project-control-honest-independent-review-negative",
            "signals": {
                **base,
                "materially_high_risk": True,
                "independent_review_required": True,
                "distinct_reviewer_evidence": False,
            },
            "expected": {
                "applies": True,
                "independent_review_status": "not_performed",
                "final_acceptance_status": "not_performed",
                "new_dispatch_authority": False,
            },
        },
    ]


def evaluate_host_project_control_discipline(signals: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a static contract fixture without routing or dispatching work."""
    base = {
        "kind": "static_host_coordination_discipline",
        "is_active_route": False,
        "new_dispatch_authority": False,
        "final_acceptance_status": "not_performed",
    }
    if signals.get("higher_precedence_controls_resolved") is not True:
        return {
            **base,
            "applies": False,
            "next_pre_dispatch_step": "wait_for_higher_precedence_controls",
            "reuse_status": "not_checked",
            "brief_status": "not_required",
            "ledger_status": "none",
            "independent_review_status": "not_required",
        }

    if signals.get("higher_precedence_gate_retains_task") is True:
        if signals.get("compatible_current_record") is True:
            return {
                **base,
                "applies": False,
                "next_pre_dispatch_step": "reuse_compatible_record",
                "reuse_status": "reused_before_new_dispatch",
                "brief_status": "existing_record_reused",
                "ledger_status": "existing_durable_record_reused",
                "independent_review_status": "not_required",
            }
        return {
            **base,
            "applies": False,
            "next_pre_dispatch_step": "complete_reuse_check_before_retained_handoff",
            "reuse_status": "no_compatible_record",
            "brief_status": "owned_by_retained_control_plane",
            "ledger_status": "owned_by_retained_control_plane",
            "independent_review_status": "not_required",
        }

    qualifiers = [
        name
        for name in (
            "multiple_independent_tasks_with_dependencies",
            "multiple_executors_owners_or_agents",
            "long_running_or_resumable",
            "materially_high_risk",
        )
        if signals.get(name) is True
    ]
    if not qualifiers:
        return {
            **base,
            "applies": False,
            "qualifying_evidence": [],
            "next_pre_dispatch_step": "normal_single_owner_path",
            "reuse_status": "not_required",
            "brief_status": "not_required",
            "ledger_status": "none",
            "independent_review_status": "not_required",
        }

    review_status = "not_required"
    if signals.get("independent_review_required") is True:
        review_status = (
            "performed"
            if signals.get("distinct_reviewer_evidence") is True
            else "not_performed"
        )
    if signals.get("compatible_current_record") is True:
        return {
            **base,
            "applies": True,
            "qualifying_evidence": qualifiers,
            "next_pre_dispatch_step": "reuse_compatible_record",
            "reuse_status": "reused_before_new_dispatch",
            "brief_status": "existing_record_reused",
            "ledger_status": (
                "existing_durable_record_reused"
                if signals.get("durable_task") is True
                else "no_new_ledger"
            ),
            "independent_review_status": review_status,
        }
    return {
        **base,
        "applies": True,
        "qualifying_evidence": qualifiers,
        "next_pre_dispatch_step": "create_concise_brief_before_new_dispatch",
        "reuse_status": "no_compatible_record",
        "brief_status": "required",
        "ledger_status": (
            "durable_record_required"
            if signals.get("durable_task") is True
            else "not_required"
        ),
        "independent_review_status": review_status,
    }


def run_host_project_control_cases(
    cases: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[str]]:
    results: list[dict[str, Any]] = []
    failures: list[str] = []
    for case in cases:
        result = {
            "id": case["id"],
            **evaluate_host_project_control_discipline(case["signals"]),
        }
        results.append(result)
        for field, expected in case["expected"].items():
            if result.get(field) != expected:
                failures.append(
                    f"{case['id']}: {field}={result.get(field)!r} expected={expected!r}"
                )
    return results, failures


def validate_host_project_control_static_contract(root: Path) -> list[str]:
    """Check the canonical Host and CEO wording without adding a new route."""
    texts = {
        "routing-core": (root / ROUTING_CORE).read_text(encoding="utf-8"),
        "role-host": (root / ROLE_HOST_STYLE).read_text(encoding="utf-8"),
        "ceo-runtime": (root / CEO_AGENT_RUNTIME).read_text(encoding="utf-8"),
    }
    required = {
        "routing-core": [
            "## Scoped Project Control Mode Host Discipline",
            "not another control-plane",
            "before materializing any new retained Agent handoff or new Owner/Agent task",
            "Simple single-owner work remains on the normal direct path",
            "Host -> Owner -> Skill",
            "not_performed",
            "## Five-Slot Multi-Agent Budget Pre-Spawn Hook",
            "Before every new subagent spawn",
            "minimum of Host free slots, Agent-local limits, and the active task contract",
            "AgentLimitReached",
            "detailed slot roles, single-Primary/no-competition invariant",
            "current Primary Agent + subordinate child Agents",
            "Root remains final authority and is not a second operational Primary",
            "Every multi-Agent phase has Root / Host plus exactly one current operational",
            "routine child-task derivation and assignment flow through",
            "Child Agents may not self-assign, claim unowned work, steal or race sibling",
            "Free slots may remain idle; utilization is not a routing",
            "and new Primaries cannot overlap as decision owners",
        ],
        "role-host": [
            "## Scoped Project Control Mode Discipline",
            "Before materializing any new retained Agent handoff or Owner/Agent task",
            "Simple work remains on the normal direct path",
            "not_performed",
            "## Five-Slot Multi-Agent Budget V1",
            "current global profile permits one Root/Host",
            "minimum of the current Host free slots, the selected Agent's local limits",
            "Bind at most one active writer",
            "When all slots are occupied, queue the next bounded work item inside the same",
            "foreground task. Do not create a parallel task",
            "A completed, failed, or interrupted Agent must stop occupying its slot",
            "Root / Host authority thread",
            "### Single-Primary And No-Competition Invariant",
            "Every multi-Agent phase uses one hierarchy: Root / Host plus exactly one current",
            "Root is the final",
            "Root establishes, replaces, or steers the Primary",
            "the current Primary alone owns routine",
            "remain idle whenever no bounded child task",
            "self-assign or claim unowned work",
            "Primary replacement is a sequential state transition",
        ],
        "ceo-runtime": [
            "bounded CEO specialization",
            "qualifying non-CEO `Host -> Owner -> Skill` coordination",
            "Host performs the pre-dispatch duplicate/reuse check",
        ],
    }
    failures: list[str] = []
    for label, markers in required.items():
        for marker in markers:
            if marker not in texts[label]:
                failures.append(f"host-project-control static marker missing: {label}: {marker}")
    routing_core = texts["routing-core"]
    content_index = routing_core.find("## CONTENT_DESIGN_SCOPE_V1 Automatic Custom-Agent Gate")
    project_control_index = routing_core.find("## Scoped Project Control Mode Host Discipline")
    executive_index = routing_core.find("## EXECUTIVE_OWNER_DISPATCH_V1 Post-Gate Owner Dispatch")
    if not (content_index < project_control_index < executive_index):
        failures.append("host-project-control discipline must remain after Content Design and before Executive Owner dispatch")
    return failures


def normalize_owner_domain(value: Any) -> str | None:
    if not isinstance(value, str) or not value.strip():
        return None
    translated = value.strip().casefold().translate(str.maketrans({"_": "-", " ": "-"}))
    return "-".join(part for part in translated.split("-") if part)


def semantic_owner_candidates(signals: dict[str, Any]) -> tuple[list[str], str | None]:
    for field in SEMANTIC_OWNER_FIELDS:
        raw = signals.get(field)
        values = raw if isinstance(raw, list) else [raw]
        owners: list[str] = []
        for value in values:
            normalized = normalize_owner_domain(value)
            if normalized is None:
                continue
            owner = SEMANTIC_OWNER_BY_DOMAIN.get(normalized)
            if owner:
                owners.append(owner)
        if owners:
            return sorted(set(owners)), field
    return [], None


def decide_executive_owner_dispatch(
    signals: dict[str, Any], registered_agents: set[str]
) -> dict[str, Any]:
    upstream = [
        ("ceo_delegate", "CEO_SCOPE_V1"),
        ("cleaner_delegate", "CLEANER_SCOPE_V1"),
        ("governance_master_delegate", "GOVERNANCE_MASTER_SCOPE_V1"),
        ("content_design_accept", "CONTENT_DESIGN_SCOPE_V1"),
    ]
    for signal, scope in upstream:
        if signals.get(signal) is True:
            return {
                "delegate": False,
                "scope": scope,
                "mode": "NONE",
                "reason": "upstream_control_plane_retains_task",
            }

    candidates = signals.get("primary_owner_candidates")
    source = "primary_owner_candidates"
    if not isinstance(candidates, list) or not candidates:
        candidates, source = semantic_owner_candidates(signals)
        if not candidates:
            if signals.get("requires_owner_coordination") is True:
                return {
                    "delegate": False,
                    "scope": "MANUAL_CHECK",
                    "mode": "NONE",
                    "reason": "semantic_owner_ambiguous_or_missing",
                }
            return {
                "delegate": False,
                "scope": "NARROW_OWNER",
                "mode": "NONE",
                "reason": "executive_owner_semantic_match_not_required",
            }
    if not isinstance(candidates, list) or len(candidates) != 1:
        return {
            "delegate": False,
            "scope": "MANUAL_CHECK",
            "mode": "NONE",
            "reason": (
                "exactly_one_primary_owner_required"
                if source == "primary_owner_candidates"
                else "semantic_owner_ambiguous_or_missing"
            ),
        }
    owner = candidates[0]
    if owner not in registered_agents or signals.get("agent_discovered") is not True:
        return {
            "delegate": False,
            "scope": "MANUAL_CHECK",
            "mode": "NONE",
            "reason": "registered_discovered_owner_required",
        }
    return {
        "delegate": True,
        "scope": "EXECUTIVE_OWNER",
        "mode": "OWNER_DISPATCH",
        "reason": (
            "registered_single_primary_owner_selected"
            if source == "primary_owner_candidates"
            else f"semantic_primary_owner_selected:{source}"
        ),
        "owner": owner,
    }


def run_cases(module: Any, cases: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[str]]:
    results: list[dict[str, Any]] = []
    failures: list[str] = []
    for case in cases:
        decision = module.decide_route(case["signals"]).to_dict()
        result = {
            "id": case["id"],
            "delegate": decision.get("delegate"),
            "scope": decision.get("scope"),
            "mode": decision.get("mode"),
            "reason": decision.get("reason"),
        }
        results.append(result)
        if result["delegate"] != case["expected_delegate"]:
            failures.append(f"{case['id']}: delegate={result['delegate']} expected={case['expected_delegate']}")
        if result["scope"] != case["expected_scope"]:
            failures.append(f"{case['id']}: scope={result['scope']} expected={case['expected_scope']}")
        if result["mode"] != case["expected_mode"]:
            failures.append(f"{case['id']}: mode={result['mode']} expected={case['expected_mode']}")
        if "expected_owner" in case and result["owner"] != case["expected_owner"]:
            failures.append(f"{case['id']}: owner={result['owner']} expected={case['expected_owner']}")
    return results, failures


def run_content_design_cases(module: Any, cases: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[str]]:
    results: list[dict[str, Any]] = []
    failures: list[str] = []
    for case in cases:
        decision = module.decide(case["signals"]).to_dict()
        result = {
            "id": case["id"],
            "accept": decision.get("accept"),
            "status": decision.get("status"),
            "mode": decision.get("mode"),
            "reason": decision.get("reason"),
        }
        results.append(result)
        if result["accept"] != case["expected_accept"]:
            failures.append(f"{case['id']}: accept={result['accept']} expected={case['expected_accept']}")
        if result["status"] != case["expected_status"]:
            failures.append(f"{case['id']}: status={result['status']} expected={case['expected_status']}")
        if result["mode"] != case["expected_mode"]:
            failures.append(f"{case['id']}: mode={result['mode']} expected={case['expected_mode']}")
    return results, failures


def run_executive_owner_cases(
    cases: list[dict[str, Any]], registered_agents: set[str]
) -> tuple[list[dict[str, Any]], list[str]]:
    results: list[dict[str, Any]] = []
    failures: list[str] = []
    for case in cases:
        decision = decide_executive_owner_dispatch(case["signals"], registered_agents)
        result = {
            "id": case["id"],
            "delegate": decision.get("delegate"),
            "scope": decision.get("scope"),
            "mode": decision.get("mode"),
            "reason": decision.get("reason"),
            "owner": decision.get("owner"),
        }
        results.append(result)
        if result["delegate"] != case["expected_delegate"]:
            failures.append(f"{case['id']}: delegate={result['delegate']} expected={case['expected_delegate']}")
        if result["scope"] != case["expected_scope"]:
            failures.append(f"{case['id']}: scope={result['scope']} expected={case['expected_scope']}")
        if result["mode"] != case["expected_mode"]:
            failures.append(f"{case['id']}: mode={result['mode']} expected={case['expected_mode']}")
    return results, failures


def build_report(root: Path) -> dict[str, Any]:
    root = root.resolve()
    ceo = load_module("paishu_ceo_routing_policy", root / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/routing_policy.py")
    cleaner = load_module("paishu_cleaner_routing_policy", root / "portable-runtime/.codex/agents/paishu-cleaner-agent/scripts/routing_policy.py")
    gm = load_module("paishu_governance_master_policy", root / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/governance_master_policy.py")
    content_design = load_module("paishu_content_design_routing_policy", root / "portable-runtime/.codex/agents/paishu-content-design-agent/scripts/routing_policy.py")
    authority = read_json(root / AUTHORITY_REGISTRY)
    capability_map = read_json(root / EXECUTIVE_CAPABILITY_MAP)
    registry_agents = {
        row.get("agent_name")
        for row in authority.get("executive_domain_agents", [])
        if isinstance(row, dict) and isinstance(row.get("agent_name"), str)
    }
    matrix_owners = set(capability_map.get("owners", {})) if isinstance(capability_map.get("owners"), dict) else set()
    sections = []
    failures: list[str] = []
    if len(registry_agents) != 12 or matrix_owners != registry_agents:
        failures.append("executive-owner registry and advisory capability map must contain the same 12 Agents")
    for name, module, cases in [
        ("CEO_SCOPE_V1", ceo, ceo_cases()),
        ("CLEANER_SCOPE_V1", cleaner, cleaner_cases(root)),
        ("GOVERNANCE_MASTER_SCOPE_V1", gm, governance_master_cases()),
    ]:
        results, section_failures = run_cases(module, cases)
        positives = sum(1 for case in cases if case["expected_delegate"])
        negatives = len(cases) - positives
        sections.append({
            "route_contract": name,
            "case_count": len(cases),
            "positive_count": positives,
            "negative_count": negatives,
            "results": results,
        })
        failures.extend(section_failures)
    content_cases = content_design_cases()
    content_results, content_failures = run_content_design_cases(content_design, content_cases)
    content_positives = sum(1 for case in content_cases if case["expected_accept"])
    sections.append({
        "route_contract": "CONTENT_DESIGN_SCOPE_V1",
        "case_count": len(content_cases),
        "positive_count": content_positives,
        "negative_count": len(content_cases) - content_positives,
        "results": content_results,
    })
    failures.extend(content_failures)
    executive_cases = executive_owner_cases()
    executive_results, executive_failures = run_executive_owner_cases(
        executive_cases, registry_agents
    )
    executive_positives = sum(1 for case in executive_cases if case["expected_delegate"])
    sections.append({
        "route_contract": "EXECUTIVE_OWNER_DISPATCH_V1",
        "case_count": len(executive_cases),
        "positive_count": executive_positives,
        "negative_count": len(executive_cases) - executive_positives,
        "results": executive_results,
    })
    failures.extend(executive_failures)
    host_project_control_caseset = host_project_control_cases()
    host_project_control_results, host_project_control_failures = run_host_project_control_cases(
        host_project_control_caseset
    )
    host_project_control_static_failures = validate_host_project_control_static_contract(root)
    failures.extend(host_project_control_failures)
    failures.extend(host_project_control_static_failures)
    return {
        "schema": "paishu-runtime-routing-controls/v1",
        "mutation_authority": False,
        "direct_dispatch": False,
        "ok": not failures,
        "sections": sections,
        "host_project_control_discipline": {
            "kind": "static_host_coordination_discipline",
            "is_active_route": False,
            "new_dispatch_authority": False,
            "case_count": len(host_project_control_caseset),
            "positive_count": sum(
                1
                for case in host_project_control_caseset
                if case["expected"].get("applies") is True
            ),
            "negative_count": sum(
                1
                for case in host_project_control_caseset
                if case["expected"].get("applies") is False
            ),
            "results": host_project_control_results,
            "static_failures": host_project_control_static_failures,
        },
        "failures": failures,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# PAISHU Runtime Routing Controls",
        "",
        f"Status: {'PASS' if report['ok'] else 'FAIL'}",
        "",
        "| Route Contract | Cases | Positive | Negative |",
        "|---|---:|---:|---:|",
    ]
    for section in report["sections"]:
        lines.append(
            f"| {section['route_contract']} | {section['case_count']} | {section['positive_count']} | {section['negative_count']} |"
        )
    lines.append("")
    host_discipline = report["host_project_control_discipline"]
    lines.extend([
        "## Host Project Control Discipline (static, non-route)",
        "",
        f"- Cases: {host_discipline['case_count']} (positive {host_discipline['positive_count']}, negative {host_discipline['negative_count']})",
        f"- Active route: {host_discipline['is_active_route']}",
        f"- New dispatch authority: {host_discipline['new_dispatch_authority']}",
        "",
    ])
    lines.append("## Failures")
    if report["failures"]:
        lines.extend(f"- {failure}" for failure in report["failures"])
    else:
        lines.append("- None")
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    report = build_report(args.root)
    if args.format == "json":
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

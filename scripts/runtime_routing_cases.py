#!/usr/bin/env python3
"""Static positive and negative cases for runtime routing validation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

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

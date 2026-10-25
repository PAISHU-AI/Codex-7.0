from __future__ import annotations

import importlib.util
import math
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/validate_ceo_run.py"
SPEC = importlib.util.spec_from_file_location("validate_ceo_run", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)
HASH_A = "sha256:" + "a" * 64
HASH_B = "sha256:" + "b" * 64
HASH_C = "sha256:" + "c" * 64


def task_queue(mode: str, *, state: str = "RUNNING", current_stage: str | None = None) -> dict:
    paths = MODULE.QUEUE_TARGET_PATHS
    if current_stage is None:
        current_stage = "STATUS" if mode == "STATUS" else "AUDIT"
    target_path = paths[mode]
    history = target_path[: target_path.index(current_stage) + 1]
    counts = {task_state: 0 for task_state in MODULE.TASK_STATES}
    counts["SUCCEEDED"] = 1
    counts["READY"] = 1 if state in {"RUNNING", "WAITING_APPROVAL"} else 0
    if state == "WAITING_APPROVAL":
        counts["READY"] = 0
        counts["WAITING_APPROVAL"] = 1
    return {
        "schema_version": MODULE.QUEUE_SUMMARY_SCHEMA,
        "queue_id": "queue-20260718-001",
        "run_id": "run-20260718-001",
        "target_mode": mode,
        "stage_order": MODULE.QUEUE_STAGE_ORDER,
        "stage_history": history,
        "current_stage": current_stage,
        "state": state,
        "revision": 2,
        "catalog_path": "/portable/contracts/executable-task-catalog.json",
        "catalog_hash": HASH_A,
        "queue_state_hash": HASH_B,
        "status_counts": counts,
        "next_tasks": [] if state == "COMPLETE" else ["NEXT-TASK"],
        "audit_lineage": None,
        "finding_authorizations": [],
        "post_remediation_gates": {},
    }


def audit_lineage(*finding_ids: str, origin: str = "validated-source") -> dict:
    return {
        "audit_id": "audit-20260718-001",
        "origin": origin,
        "catalog_hash": HASH_A,
        "artifact_set_hash": HASH_B,
        "artifact_hashes": {name: HASH_C for name in MODULE.AUDIT_ARTIFACTS},
        "finding_snapshot_hash": HASH_C,
        "finding_ids": list(finding_ids),
    }


def finding_authorization(finding_id: str, action_class: str, decision: str, approval_class: str) -> dict:
    return {
        "finding_id": finding_id,
        "action_class": action_class,
        "decision": decision,
        "approval_action_class": approval_class,
        "plan_digest": HASH_A,
        "pre_hash": HASH_B,
        "target_realpaths": ["/approved/finding-target"],
    }


def passing_post_gates() -> dict:
    return {
        name: {"status": "pass", "evidence": f"current {name} evidence"}
        for name in MODULE.POST_REMEDIATION_GATES
    }


def authorization(action_class: str = "A1", approved: bool = True) -> dict:
    bound = action_class in {"A3", "A4"} and approved
    return {
        "action_class": action_class,
        "approved": approved,
        "plan_digest": HASH_A if bound else "",
        "pre_hash": HASH_B if bound else "",
        "target_realpaths": ["/approved/target"] if bound else [],
        "external_side_effect": False,
        "data_leaves_device": False,
    }


def base_packet(mode: str = "STATUS", phase: str = "PLAN") -> dict:
    histories = {
        "EVIDENCE_ONLY": ["EVIDENCE_ONLY"],
        "PLAN": ["EVIDENCE_ONLY", "PLAN"],
        "AUTHORIZED_APPLY": ["EVIDENCE_ONLY", "PLAN", "AUTHORIZED_APPLY"],
        "VERIFY": ["EVIDENCE_ONLY", "PLAN", "VERIFY"],
        "CLOSEOUT": ["EVIDENCE_ONLY", "PLAN", "VERIFY", "CLOSEOUT"],
    }
    packet = {
        "schema_version": MODULE.SCHEMA_VERSION,
        "agent_name": MODULE.AGENT_NAME,
        "run_id": "run-20260718-001",
        "mode": mode,
        "phase": phase,
        "phase_history": histories[phase],
        "status": "partial",
        "active_route": "PAISHU Source Route",
        "read_only_default": True,
        "background_execution": False,
        "runtime_mutation_performed": False,
        "authority_map": {},
        "trigger": {
            "route_contract": "CEO_SCOPE_V1",
            "source": "host-semantic-gate",
            "match_reason": "structured CEO scope matched",
            "scope": "bounded-test-scope",
            "auto_triggered": True,
        },
        "authorization": authorization(),
        "domain_matrix": {},
        "findings": [],
        "capsule": {},
        "skill_candidates": [],
        "validation_results": [],
        "outputs": [],
        "residual_risks": [],
    }
    if mode in MODULE.CONTROL_MODES:
        packet["task_queue"] = task_queue(mode)
        if mode == "REMEDIATE":
            packet["task_queue"]["audit_lineage"] = audit_lineage()
    return packet


def domain_matrix() -> dict:
    return {
        f"G{number:02d}": {"status": "pass", "reason": "", "evidence": "current check"}
        for number in range(1, 16)
    }


def finding() -> dict:
    return {
        "id": "G13-SECRET-BOUNDARY",
        "domain": "G13",
        "severity": "high",
        "status": "open",
        "scope": "global-runtime",
        "evidence": "redacted secret scan summary",
        "root_cause": "capsule boundary omitted a protected source",
        "risk": "sensitive values could leave the device",
        "recommended_fix": "exclude secret values",
        "action_class": "approval_required",
        "owner": "ceo-runtime-asset-governance",
        "verification": "rerun redacted scan",
    }


def capsule(archive: bool = False) -> dict:
    inventory = {
        category: {
            "status": "present",
            "item_count": 1,
            "evidence_hash": HASH_A,
            "reason": "",
        }
        for category in MODULE.CAPSULE_CATEGORIES
    }
    result = {
        "profile": "personal",
        "runtime_payload_contains_sessions": False,
        "secret_values_included": False,
        "hidden_prompt_included": False,
        "login_state_included": False,
        "raw_session_access": False,
        "inventory": inventory,
        "manifest_hash": HASH_A,
        "hashes_verified": True,
        "freshness_verified": True,
        "restore_dry_run": "not_run",
        "conversation_archive_mode": "none",
    }
    if archive:
        result.update(
            {
                "conversation_archive_mode": "redacted-export",
                "supported_export_source": True,
                "archive_only": True,
                "visible_roles": ["user", "agent"],
                "conversation_source": "app-server-thread-api",
                "source_methods": ["thread/list", "thread/read"],
                "thread_ids": ["019f747f-64eb-7631-bc75-760f24c17a09"],
            }
        )
    return result


def safe_candidate(installed: bool = True) -> dict:
    return {
        "occurrences": 3,
        "independent_runs": 2,
        "sensitive_data_included": False,
        "asset_decision": "new-skill",
        "installed": installed,
        "auto_promoted": False,
        "invocation_policy": "explicit-only",
        "portable_first": True,
        "validation": {gate: True for gate in MODULE.PROMOTION_GATES},
        "external_dependency": False,
        "contains_executable_code": False,
        "network_access": False,
        "route_changed": False,
        "owner_changed": False,
        "approval_policy_changed": False,
        "ceo_self_modified": False,
        "validator_modified": False,
        "threshold_modified": False,
        "paishu_owned": True,
        "local_only": True,
        "candidate_hash": HASH_A,
        "baseline_hash": HASH_B,
        "evaluation_manifest_hash": HASH_C,
        "evaluation": {
            "baseline_score": 80,
            "candidate_score": 82,
            "minimum_effect": 1,
            "frozen_before_edit": True,
            "manifest_unchanged": True,
            "protected_metric_regressed": False,
            "critical_failure_added": False,
        },
    }


def skill_apply_packet() -> dict:
    packet = base_packet("SKILL_FACTORY", "VERIFY")
    packet["phase_history"] = ["EVIDENCE_ONLY", "PLAN", "AUTHORIZED_APPLY", "VERIFY"]
    packet["authorization"] = authorization("A3")
    packet["runtime_mutation_performed"] = True
    return packet


def evolution(state: str = "WAITING_APPROVAL") -> dict:
    return {
        "candidate_id": "candidate-20260718-001",
        "state": state,
        "candidate_hash": HASH_A,
        "manifest_hash": HASH_B,
        "baseline_hash": HASH_C,
        "evaluator_owner": "rule-governor",
        "self_promotion": False,
        "background_execution": False,
        "shadow_status": "pass",
        "manifest_unchanged": True,
        "protected_metric_regressed": False,
        "critical_failure_added": False,
        "promotion_actor": "rule-governor",
        "portable_live_parity": False,
        "fresh_session_verified": False,
        "current_only_cleanup": False,
    }


class ValidateCeoRunTests(unittest.TestCase):
    def test_accepts_partial_status(self) -> None:
        self.assertEqual(MODULE.validate_packet(base_packet()), [])

    def test_control_mode_requires_task_queue(self) -> None:
        packet = base_packet()
        packet.pop("task_queue")
        self.assertTrue(any("requires task_queue" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_queue_target_mode_mismatch(self) -> None:
        packet = base_packet()
        packet["task_queue"]["target_mode"] = "AUDIT"
        self.assertTrue(any("target_mode mismatch" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_queue_stage_history_skip(self) -> None:
        packet = base_packet("REMEDIATE")
        packet["task_queue"]["stage_history"] = ["STATUS", "REMEDIATE"]
        packet["task_queue"]["current_stage"] = "REMEDIATE"
        self.assertTrue(any("target-path prefix" in error for error in MODULE.validate_packet(packet)))

    def test_non_control_mode_remains_queue_optional(self) -> None:
        packet = base_packet("CAPSULE")
        packet["capsule"] = capsule()
        self.assertNotIn("task_queue", packet)
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_old_skill_schema(self) -> None:
        packet = base_packet()
        packet["schema_version"] = "paishu-ceo/v1"
        self.assertIn("schema_version mismatch", MODULE.validate_packet(packet))

    def test_rejects_agent_name_mismatch(self) -> None:
        packet = base_packet()
        packet["agent_name"] = "other"
        self.assertIn("agent_name mismatch", MODULE.validate_packet(packet))

    def test_requires_read_only_default(self) -> None:
        packet = base_packet()
        packet["read_only_default"] = False
        self.assertTrue(any("read_only_default" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_background_execution(self) -> None:
        packet = base_packet()
        packet["background_execution"] = True
        self.assertTrue(any("background" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_trigger_contract_mismatch(self) -> None:
        packet = base_packet()
        packet["trigger"]["route_contract"] = "OTHER"
        self.assertTrue(any("route_contract" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_explicit_trigger_claiming_auto(self) -> None:
        packet = base_packet()
        packet["trigger"]["source"] = "explicit-invocation"
        self.assertTrue(any("cannot claim auto" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_illegal_phase_history(self) -> None:
        packet = base_packet(phase="VERIFY")
        packet["phase_history"] = ["EVIDENCE_ONLY", "VERIFY"]
        self.assertTrue(any("illegal phase transition" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_mutation_history_without_apply(self) -> None:
        packet = base_packet(phase="VERIFY")
        packet["authorization"] = authorization("A3")
        packet["runtime_mutation_performed"] = True
        self.assertTrue(any("must include AUTHORIZED_APPLY" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_evidence_phase_mutation(self) -> None:
        packet = base_packet("AUDIT", "EVIDENCE_ONLY")
        packet["domain_matrix"] = domain_matrix()
        packet["runtime_mutation_performed"] = True
        self.assertTrue(any("EVIDENCE_ONLY" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_unapproved_apply(self) -> None:
        packet = base_packet(phase="AUTHORIZED_APPLY")
        packet["authorization"] = authorization("A3", approved=False)
        self.assertTrue(any("explicit approval" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_mutation_without_binding(self) -> None:
        packet = base_packet(phase="VERIFY")
        packet["runtime_mutation_performed"] = True
        self.assertTrue(any("plan_digest" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_data_export_below_a4(self) -> None:
        packet = base_packet()
        packet["authorization"]["data_leaves_device"] = True
        self.assertTrue(any("requires A4" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_relative_authorized_target(self) -> None:
        packet = base_packet(phase="AUTHORIZED_APPLY")
        packet["authorization"] = authorization("A3")
        packet["authorization"]["target_realpaths"] = ["relative/path"]
        self.assertTrue(any("invalid authorized target" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_duplicate_targets(self) -> None:
        packet = base_packet(phase="AUTHORIZED_APPLY")
        packet["authorization"] = authorization("A3")
        packet["authorization"]["target_realpaths"] = ["/same", "/same"]
        self.assertTrue(any("must be unique" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_complete_read_only_audit(self) -> None:
        packet = base_packet("AUDIT", "EVIDENCE_ONLY")
        packet["domain_matrix"] = domain_matrix()
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_complete_audit_requires_current_lineage(self) -> None:
        packet = base_packet("AUDIT", "CLOSEOUT")
        packet["status"] = "complete"
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"] = task_queue("AUDIT", state="COMPLETE", current_stage="CLOSEOUT")
        packet["validation_results"] = [{"status": "pass", "evidence": "audit validation"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        self.assertTrue(any("audit_lineage" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_complete_audit_with_current_lineage(self) -> None:
        packet = base_packet("AUDIT", "CLOSEOUT")
        packet["status"] = "complete"
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"] = task_queue("AUDIT", state="COMPLETE", current_stage="CLOSEOUT")
        packet["task_queue"]["audit_lineage"] = audit_lineage(origin="current")
        packet["validation_results"] = [{"status": "pass", "evidence": "strict seven-artifact validation"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        packet["repetition"] = {
            "substantive_run": True,
            "fingerprint_redacted": True,
            "sensitive_data_included": False,
            "record_status": "recorded",
            "database": "$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3",
            "candidate_query_performed": True,
        }
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_incomplete_audit_artifact_hash_set(self) -> None:
        packet = base_packet("REMEDIATE")
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"]["audit_lineage"]["artifact_hashes"].pop("FINDINGS.jsonl")
        self.assertTrue(any("exactly seven canonical artifacts" in error for error in MODULE.validate_packet(packet)))

    def test_remediate_source_lineage_must_match_findings(self) -> None:
        packet = base_packet("REMEDIATE")
        packet["domain_matrix"] = domain_matrix()
        packet["findings"] = [finding()]
        self.assertTrue(any("must match source audit snapshot" in error for error in MODULE.validate_packet(packet)))

    def test_fixed_approval_finding_requires_per_finding_a3(self) -> None:
        packet = base_packet("REMEDIATE")
        packet["domain_matrix"] = domain_matrix()
        fixed = finding()
        fixed["status"] = "fixed"
        packet["findings"] = [fixed]
        packet["task_queue"]["audit_lineage"] = audit_lineage(fixed["id"])
        packet["task_queue"]["finding_authorizations"] = [
            finding_authorization(fixed["id"], "approval_required", "pending", "A3")
        ]
        self.assertTrue(any("approved A3" in error for error in MODULE.validate_packet(packet)))

    def test_complete_remediate_requires_all_post_gates(self) -> None:
        packet = base_packet("REMEDIATE", "CLOSEOUT")
        packet["status"] = "complete"
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"] = task_queue("REMEDIATE", state="COMPLETE", current_stage="CLOSEOUT")
        packet["task_queue"]["audit_lineage"] = audit_lineage()
        packet["validation_results"] = [{"status": "pass", "evidence": "queue verification"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        errors = MODULE.validate_packet(packet)
        self.assertTrue(any("every post-remediation gate" in error for error in errors))

    def test_accepts_complete_remediate_with_lineage_authorization_and_gates(self) -> None:
        packet = base_packet("REMEDIATE", "CLOSEOUT")
        packet["status"] = "complete"
        packet["phase_history"] = ["EVIDENCE_ONLY", "PLAN", "AUTHORIZED_APPLY", "VERIFY", "CLOSEOUT"]
        packet["authorization"] = authorization("A3")
        packet["runtime_mutation_performed"] = True
        packet["domain_matrix"] = domain_matrix()
        fixed = finding()
        fixed["status"] = "fixed"
        packet["findings"] = [fixed]
        packet["task_queue"] = task_queue("REMEDIATE", state="COMPLETE", current_stage="CLOSEOUT")
        packet["task_queue"]["audit_lineage"] = audit_lineage(fixed["id"])
        packet["task_queue"]["finding_authorizations"] = [
            finding_authorization(fixed["id"], "approval_required", "approved", "A3")
        ]
        packet["task_queue"]["post_remediation_gates"] = passing_post_gates()
        packet["validation_results"] = [{"status": "pass", "evidence": "queue verification"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        packet["repetition"] = {
            "substantive_run": True,
            "fingerprint_redacted": True,
            "sensitive_data_included": False,
            "record_status": "recorded",
            "database": "$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3",
            "candidate_query_performed": True,
        }
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_complete_remediate_accepts_honest_registry_manual_check(self) -> None:
        packet = base_packet("REMEDIATE", "CLOSEOUT")
        packet["status"] = "complete"
        packet["domain_matrix"] = domain_matrix()
        packet["task_queue"] = task_queue("REMEDIATE", state="COMPLETE", current_stage="CLOSEOUT")
        packet["task_queue"]["audit_lineage"] = audit_lineage()
        packet["task_queue"]["post_remediation_gates"] = passing_post_gates()
        packet["task_queue"]["post_remediation_gates"]["registry_discovery"] = {
            "status": "manual_check",
            "evidence": "fresh-session check requires owner interaction",
        }
        packet["validation_results"] = [{"status": "pass", "evidence": "all executable gates passed"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        packet["repetition"] = {
            "substantive_run": True,
            "fingerprint_redacted": True,
            "sensitive_data_included": False,
            "record_status": "recorded",
            "database": "$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3",
            "candidate_query_performed": True,
        }
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_missing_audit_domain(self) -> None:
        packet = base_packet("AUDIT", "EVIDENCE_ONLY")
        packet["domain_matrix"] = domain_matrix()
        packet["domain_matrix"].pop("G15")
        self.assertTrue(any("exactly G01-G15" in error for error in MODULE.validate_packet(packet)))

    def test_requires_reason_for_manual_domain(self) -> None:
        packet = base_packet("AUDIT", "EVIDENCE_ONLY")
        packet["domain_matrix"] = domain_matrix()
        packet["domain_matrix"]["G11"] = {"status": "manual_check", "reason": "", "evidence": "blocked"}
        self.assertTrue(any("requires a reason" in error for error in MODULE.validate_packet(packet)))

    def test_requires_current_domain_evidence(self) -> None:
        packet = base_packet("AUDIT", "EVIDENCE_ONLY")
        packet["domain_matrix"] = domain_matrix()
        packet["domain_matrix"]["G04"]["evidence"] = ""
        self.assertTrue(any("current evidence" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_stable_finding(self) -> None:
        packet = base_packet("AUDIT", "EVIDENCE_ONLY")
        packet["domain_matrix"] = domain_matrix()
        packet["findings"] = [finding()]
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_finding_domain_mismatch(self) -> None:
        packet = base_packet("AUDIT", "EVIDENCE_ONLY")
        packet["domain_matrix"] = domain_matrix()
        bad = finding()
        bad["domain"] = "G12"
        packet["findings"] = [bad]
        self.assertTrue(any("must match domain" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_capsule_without_archive(self) -> None:
        packet = base_packet("CAPSULE")
        packet["capsule"] = capsule()
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_capsule_raw_session_access(self) -> None:
        packet = base_packet("CAPSULE")
        packet["capsule"] = capsule()
        packet["capsule"]["raw_session_access"] = True
        self.assertTrue(any("raw_session_access" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_incomplete_capsule_inventory(self) -> None:
        packet = base_packet("CAPSULE")
        packet["capsule"] = capsule()
        packet["capsule"]["inventory"].pop("custom_agents")
        self.assertTrue(any("every required category" in error for error in MODULE.validate_packet(packet)))

    def test_complete_capsule_requires_restore_dry_run(self) -> None:
        packet = base_packet("CAPSULE")
        packet["status"] = "complete"
        packet["capsule"] = capsule()
        packet["validation_results"] = [{"status": "pass", "evidence": "hash gate"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        self.assertTrue(any("restore dry-run" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_a4_archive_plan(self) -> None:
        packet = base_packet("CAPSULE")
        packet["status"] = "waiting_approval"
        packet["authorization"] = authorization("A4", approved=False)
        packet["authorization"]["private_thread_ids"] = ["019f747f-64eb-7631-bc75-760f24c17a09"]
        packet["capsule"] = capsule(archive=True)
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_archive_source_method_mismatch(self) -> None:
        packet = base_packet("CAPSULE")
        packet["authorization"] = authorization("A4", approved=False)
        packet["authorization"]["private_thread_ids"] = ["019f747f-64eb-7631-bc75-760f24c17a09"]
        packet["capsule"] = capsule(archive=True)
        packet["capsule"]["source_methods"] = ["raw-copy"]
        self.assertTrue(any("source methods mismatch" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_archive_roles_beyond_visible(self) -> None:
        packet = base_packet("CAPSULE")
        packet["authorization"] = authorization("A4", approved=False)
        packet["authorization"]["private_thread_ids"] = ["019f747f-64eb-7631-bc75-760f24c17a09"]
        packet["capsule"] = capsule(archive=True)
        packet["capsule"]["visible_roles"].append("tool")
        self.assertTrue(any("visible agent only" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_archive_thread_approval_mismatch(self) -> None:
        packet = base_packet("CAPSULE")
        packet["authorization"] = authorization("A4", approved=False)
        packet["authorization"]["private_thread_ids"] = ["different-thread-id"]
        packet["capsule"] = capsule(archive=True)
        self.assertTrue(any("exact private thread_ids" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_under_supported_candidate(self) -> None:
        packet = base_packet("SKILL_FACTORY")
        candidate = safe_candidate()
        candidate["occurrences"] = 2
        packet["skill_candidates"] = [candidate]
        self.assertTrue(any("three occurrences" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_safe_candidate(self) -> None:
        packet = base_packet("SKILL_FACTORY")
        packet["skill_candidates"] = [safe_candidate(installed=False)]
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_failed_candidate_gate(self) -> None:
        packet = base_packet("SKILL_FACTORY")
        candidate = safe_candidate()
        candidate["validation"]["forward_eval"] = False
        packet["skill_candidates"] = [candidate]
        self.assertTrue(any("forward_eval" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_executable_auto_promotion(self) -> None:
        packet = base_packet("SKILL_FACTORY")
        candidate = safe_candidate()
        candidate["auto_promoted"] = True
        candidate["contains_executable_code"] = True
        packet["skill_candidates"] = [candidate]
        self.assertTrue(any("contains_executable_code=false" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_approved_safe_auto_promotion(self) -> None:
        packet = skill_apply_packet()
        candidate = safe_candidate()
        candidate["auto_promoted"] = True
        packet["skill_candidates"] = [candidate]
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_auto_promotion_without_bound_a3(self) -> None:
        packet = base_packet("SKILL_FACTORY")
        candidate = safe_candidate()
        candidate["auto_promoted"] = True
        packet["skill_candidates"] = [candidate]
        self.assertTrue(any("approved A3 plan" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_non_skill_install_decision(self) -> None:
        packet = base_packet("SKILL_FACTORY")
        candidate = safe_candidate()
        candidate["asset_decision"] = "knowledge-only"
        packet["skill_candidates"] = [candidate]
        self.assertTrue(any("cannot be installed" in error for error in MODULE.validate_packet(packet)))

    def test_requires_strict_held_out_gain(self) -> None:
        packet = skill_apply_packet()
        candidate = safe_candidate()
        candidate["asset_decision"] = "extend-existing"
        candidate["evaluation"] = {
            "baseline_score": 80,
            "candidate_score": 81,
            "minimum_effect": 1,
            "frozen_before_edit": True,
            "manifest_unchanged": True,
            "protected_metric_regressed": False,
            "critical_failure_added": False,
        }
        packet["skill_candidates"] = [candidate]
        self.assertTrue(any("strict minimum_effect" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_strict_held_out_gain(self) -> None:
        packet = skill_apply_packet()
        candidate = safe_candidate()
        candidate["asset_decision"] = "extend-existing"
        candidate["evaluation"] = {
            "baseline_score": 80,
            "candidate_score": 82,
            "minimum_effect": 1,
            "frozen_before_edit": True,
            "manifest_unchanged": True,
            "protected_metric_regressed": False,
            "critical_failure_added": False,
        }
        packet["skill_candidates"] = [candidate]
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_non_finite_evaluation(self) -> None:
        packet = skill_apply_packet()
        candidate = safe_candidate()
        candidate["asset_decision"] = "extend-existing"
        candidate["evaluation"] = {
            "baseline_score": 80,
            "candidate_score": math.nan,
            "minimum_effect": 1,
            "frozen_before_edit": True,
            "manifest_unchanged": True,
            "protected_metric_regressed": False,
            "critical_failure_added": False,
        }
        packet["skill_candidates"] = [candidate]
        self.assertTrue(any("finite numbers" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_evolution_waiting_for_external_approval(self) -> None:
        packet = base_packet("EVOLVE_AGENT")
        packet["status"] = "waiting_approval"
        packet["evolution"] = evolution()
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_rejects_evolution_self_promotion(self) -> None:
        packet = base_packet("EVOLVE_AGENT")
        packet["status"] = "waiting_approval"
        packet["evolution"] = evolution()
        packet["evolution"]["self_promotion"] = True
        self.assertTrue(any("cannot self-promote" in error for error in MODULE.validate_packet(packet)))

    def test_rejects_current_evolution_without_release_proof(self) -> None:
        packet = skill_apply_packet()
        packet["mode"] = "EVOLVE_AGENT"
        packet["status"] = "complete"
        packet["evolution"] = evolution("CURRENT")
        packet["validation_results"] = [{"status": "pass", "evidence": "focused tests"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        errors = MODULE.validate_packet(packet)
        self.assertTrue(any("Portable/Live parity" in error for error in errors))
        self.assertTrue(any("fresh-session" in error for error in errors))
        self.assertTrue(any("current-only cleanup" in error for error in errors))

    def test_complete_requires_validation(self) -> None:
        packet = base_packet()
        packet["status"] = "complete"
        self.assertTrue(any("requires validation" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_evidence_backed_complete(self) -> None:
        packet = base_packet()
        packet["status"] = "complete"
        packet["task_queue"] = task_queue("STATUS", state="COMPLETE", current_stage="CLOSEOUT")
        packet["validation_results"] = [{"status": "pass", "evidence": "unit tests"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_complete_rejects_open_blocker(self) -> None:
        packet = base_packet()
        packet["status"] = "complete"
        packet["validation_results"] = [{"status": "pass", "evidence": "unit tests"}]
        packet["outputs"] = [{"path": str(SCRIPT), "exists": True, "sha256": MODULE.file_sha256(SCRIPT)}]
        packet["residual_risks"] = [{"severity": "blocker", "status": "open"}]
        self.assertTrue(any("open blocker" in error for error in MODULE.validate_packet(packet)))

    def test_closeout_requires_repetition_status(self) -> None:
        packet = base_packet(phase="CLOSEOUT")
        self.assertTrue(any("repetition record status" in error for error in MODULE.validate_packet(packet)))

    def test_accepts_recorded_repetition_closeout(self) -> None:
        packet = base_packet(phase="CLOSEOUT")
        packet["repetition"] = {
            "substantive_run": True,
            "fingerprint_redacted": True,
            "sensitive_data_included": False,
            "record_status": "recorded",
            "database": "$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3",
            "candidate_query_performed": True,
        }
        self.assertEqual(MODULE.validate_packet(packet), [])

    def test_unavailable_repetition_requires_reason(self) -> None:
        packet = base_packet(phase="CLOSEOUT")
        packet["repetition"] = {
            "substantive_run": True,
            "fingerprint_redacted": True,
            "sensitive_data_included": False,
            "record_status": "unavailable",
            "database": "$CODEX_HOME/agent-state/paishu-ceo-agent/repetition.sqlite3",
            "candidate_query_performed": False,
        }
        self.assertTrue(any("requires a reason" in error for error in MODULE.validate_packet(packet)))


if __name__ == "__main__":
    unittest.main()

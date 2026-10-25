#!/usr/bin/env python3
"""Mode-independent packet section validators for PAISHU CEO runs."""

from __future__ import annotations

from typing import Any

from validate_ceo_run_support import *

def validate_trigger(packet: dict[str, Any], errors: list[str]) -> None:
    trigger = packet.get("trigger")
    require(isinstance(trigger, dict), "trigger must be an object", errors)
    if not isinstance(trigger, dict):
        return
    source = trigger.get("source")
    require(isinstance(trigger.get("match_reason"), str) and bool(trigger.get("match_reason")), "trigger match_reason is required", errors)
    require(isinstance(trigger.get("scope"), str) and bool(trigger.get("scope")), "trigger scope is required", errors)
    require(isinstance(trigger.get("auto_triggered"), bool), "trigger auto_triggered must be boolean", errors)
    if packet.get("mode") == "GOVERNANCE_MASTER":
        require(
            trigger.get("route_contract") == "GOVERNANCE_MASTER_SCOPE_V1",
            "GOVERNANCE_MASTER trigger route_contract mismatch",
            errors,
        )
        require(
            source == "host-governance-master-gate",
            "GOVERNANCE_MASTER trigger source is invalid",
            errors,
        )
        require(
            trigger.get("auto_triggered") is True,
            "GOVERNANCE_MASTER host gate must be auto_triggered",
            errors,
        )
        return
    require(trigger.get("route_contract") == "CEO_SCOPE_V1", "trigger route_contract mismatch", errors)
    require(source in {"host-semantic-gate", "explicit-invocation"}, "trigger source is invalid", errors)
    if source == "host-semantic-gate":
        require(trigger.get("auto_triggered") is True, "host semantic gate must be auto_triggered", errors)
    if source == "explicit-invocation":
        require(trigger.get("auto_triggered") is False, "explicit invocation cannot claim auto trigger", errors)


def validate_phase_history(packet: dict[str, Any], errors: list[str]) -> None:
    history = packet.get("phase_history")
    require(isinstance(history, list) and bool(history), "phase_history must be a non-empty list", errors)
    if not isinstance(history, list) or not history:
        return
    require(history[0] == "EVIDENCE_ONLY", "phase_history must start at EVIDENCE_ONLY", errors)
    require(history[-1] == packet.get("phase"), "phase_history must end at current phase", errors)
    require(len(set(history)) == len(history), "phase_history cannot repeat phases", errors)
    for phase in history:
        require(phase in PHASES, f"phase_history contains invalid phase: {phase}", errors)
    for source, destination in zip(history, history[1:]):
        require(destination in PHASE_TRANSITIONS.get(source, set()), f"illegal phase transition {source}->{destination}", errors)
    if packet.get("runtime_mutation_performed") is True:
        require("AUTHORIZED_APPLY" in history, "mutation history must include AUTHORIZED_APPLY", errors)


def validate_authorization(packet: dict[str, Any], errors: list[str]) -> None:
    authorization = packet.get("authorization")
    require(isinstance(authorization, dict), "authorization must be an object", errors)
    if not isinstance(authorization, dict):
        return

    action_class = authorization.get("action_class")
    approved = authorization.get("approved")
    require(action_class in ACTION_CLASSES, "authorization.action_class is invalid", errors)
    require(isinstance(approved, bool), "authorization.approved must be boolean", errors)
    require(
        isinstance(authorization.get("external_side_effect"), bool),
        "authorization.external_side_effect must be boolean",
        errors,
    )
    require(
        isinstance(authorization.get("data_leaves_device"), bool),
        "authorization.data_leaves_device must be boolean",
        errors,
    )

    targets = authorization.get("target_realpaths")
    require(isinstance(targets, list), "authorization.target_realpaths must be a list", errors)
    if isinstance(targets, list):
        require(
            len(set(targets)) == len(targets),
            "authorization.target_realpaths must be unique",
            errors,
        )
        for target in targets:
            require(absolute_clean_path(target), f"invalid authorized target: {target!r}", errors)

    mutating = packet.get("runtime_mutation_performed") is True
    apply_or_later = packet.get("phase") in {"AUTHORIZED_APPLY", "VERIFY", "CLOSEOUT"}
    needs_binding = mutating or (apply_or_later and action_class in {"A3", "A4"})
    if packet.get("phase") == "AUTHORIZED_APPLY":
        require(approved is True, "AUTHORIZED_APPLY requires explicit approval", errors)
    if mutating:
        require(
            packet.get("phase") != "EVIDENCE_ONLY",
            "runtime mutation is forbidden during EVIDENCE_ONLY",
            errors,
        )
        require(approved is True, "runtime mutation requires explicit approval", errors)
    if needs_binding:
        require(sha256_reference(authorization.get("plan_digest")), "approved apply requires SHA-256 plan_digest", errors)
        require(sha256_reference(authorization.get("pre_hash")), "approved apply requires SHA-256 pre_hash", errors)
        require(bool(targets), "approved apply requires exact target_realpaths", errors)
    if authorization.get("data_leaves_device") is True:
        require(action_class == "A4", "data leaving device requires A4", errors)
        require(approved is True, "data leaving device requires explicit approval", errors)


def validate_domain_matrix(packet: dict[str, Any], errors: list[str]) -> None:
    matrix = packet.get("domain_matrix")
    require(isinstance(matrix, dict), "domain_matrix must be an object", errors)
    if not isinstance(matrix, dict):
        return
    require(set(matrix) == set(DOMAINS), "domain_matrix must contain exactly G01-G15", errors)
    for domain in sorted(set(matrix).intersection(DOMAINS)):
        row = matrix[domain]
        require(isinstance(row, dict), f"{domain} row must be an object", errors)
        if not isinstance(row, dict):
            continue
        status = row.get("status")
        require(status in DOMAIN_STATUSES, f"{domain} status is invalid", errors)
        require(bool(row.get("evidence")), f"{domain} requires current evidence summary", errors)
        if status not in {"pass", "fail"}:
            require(bool(row.get("reason")), f"{domain} {status} requires a reason", errors)


def validate_findings(packet: dict[str, Any], errors: list[str]) -> None:
    findings = packet.get("findings")
    require(isinstance(findings, list), "findings must be a list", errors)
    if not isinstance(findings, list):
        return
    seen: set[str] = set()
    for index, finding in enumerate(findings):
        prefix = f"findings[{index}]"
        require(isinstance(finding, dict), f"{prefix} must be an object", errors)
        if not isinstance(finding, dict):
            continue
        finding_id = finding.get("id")
        domain = finding.get("domain")
        stable_id = isinstance(finding_id, str) and bool(
            re.fullmatch(r"G(?:0[1-9]|1[0-5])-[A-Za-z0-9][A-Za-z0-9._-]*", finding_id)
        )
        require(stable_id, f"{prefix}.id must be a stable G01-G15 finding id", errors)
        require(finding_id not in seen, f"{prefix}.id must be unique", errors)
        if isinstance(finding_id, str):
            seen.add(finding_id)
        require(domain in DOMAINS, f"{prefix}.domain is invalid", errors)
        if stable_id and domain in DOMAINS:
            require(finding_id.startswith(f"{domain}-"), f"{prefix}.id must match domain", errors)
        require(finding.get("severity") in FINDING_SEVERITIES, f"{prefix}.severity is invalid", errors)
        require(finding.get("status") in FINDING_STATUSES, f"{prefix}.status is invalid", errors)
        require(finding.get("scope") in FINDING_SCOPES, f"{prefix}.scope is invalid", errors)
        for field in ("evidence", "root_cause", "risk", "recommended_fix", "verification"):
            require(bool(finding.get(field)), f"{prefix}.{field} is required", errors)
        require(finding.get("action_class") in FINDING_ACTIONS, f"{prefix}.action_class is invalid", errors)
        require(finding.get("owner") in FINDING_OWNERS, f"{prefix}.owner is invalid", errors)


def validate_capsule(packet: dict[str, Any], errors: list[str]) -> None:
    capsule = packet.get("capsule")
    require(isinstance(capsule, dict), "CAPSULE mode requires capsule object", errors)
    if not isinstance(capsule, dict):
        return
    require(capsule.get("profile") == "personal", "owner capsule must use personal profile", errors)
    for field in (
        "runtime_payload_contains_sessions",
        "secret_values_included",
        "hidden_prompt_included",
        "login_state_included",
        "raw_session_access",
    ):
        require(capsule.get(field) is False, f"capsule.{field} must be false", errors)

    inventory = capsule.get("inventory")
    require(isinstance(inventory, dict), "capsule.inventory must be an object", errors)
    if isinstance(inventory, dict):
        require(set(inventory) == CAPSULE_CATEGORIES, "capsule inventory must contain every required category", errors)
        for category in sorted(CAPSULE_CATEGORIES.intersection(inventory)):
            row = inventory[category]
            require(isinstance(row, dict), f"capsule inventory {category} must be an object", errors)
            if not isinstance(row, dict):
                continue
            status = row.get("status")
            require(status in CAPSULE_CATEGORY_STATUSES, f"capsule inventory {category} status is invalid", errors)
            require(integer_at_least(row.get("item_count"), 0), f"capsule inventory {category} item_count is invalid", errors)
            require(sha256_reference(row.get("evidence_hash")), f"capsule inventory {category} needs SHA-256 evidence_hash", errors)
            if status in {"absent", "not_applicable", "unavailable"}:
                require(bool(row.get("reason")), f"capsule inventory {category} {status} requires a reason", errors)
    require(sha256_reference(capsule.get("manifest_hash")), "capsule manifest_hash must be SHA-256", errors)
    require(capsule.get("hashes_verified") is True, "capsule hashes must be verified", errors)
    require(capsule.get("freshness_verified") is True, "capsule freshness must be verified", errors)
    require(capsule.get("restore_dry_run") in {"pass", "not_run"}, "capsule restore_dry_run is invalid", errors)
    if packet.get("status") == "complete":
        require(capsule.get("restore_dry_run") == "pass", "complete capsule requires passing restore dry-run", errors)

    archive_mode = capsule.get("conversation_archive_mode")
    require(
        archive_mode in {"none", "redacted-export", "encrypted-owner-vault"},
        "conversation archive mode is invalid",
        errors,
    )
    if archive_mode == "none":
        return

    authorization = packet.get("authorization", {})
    require(
        isinstance(authorization, dict) and authorization.get("action_class") == "A4",
        "conversation archive requires A4 authorization class",
        errors,
    )
    require(capsule.get("supported_export_source") is True, "archive requires supported export source", errors)
    require(capsule.get("archive_only") is True, "conversation archive must be archive_only", errors)
    require(capsule.get("visible_roles") == ["user", "agent"], "archive roles must be user and visible agent only", errors)
    source = capsule.get("conversation_source")
    require(source in VISIBLE_SOURCE_METHODS, "unsupported conversation source", errors)
    if source in VISIBLE_SOURCE_METHODS:
        require(
            capsule.get("source_methods") == VISIBLE_SOURCE_METHODS[source],
            "conversation source methods mismatch",
            errors,
        )
    thread_ids = capsule.get("thread_ids")
    require(
        isinstance(thread_ids, list) and bool(thread_ids) and len(set(thread_ids)) == len(thread_ids),
        "conversation archive requires unique exact thread_ids",
        errors,
    )
    if isinstance(authorization, dict):
        require(
            authorization.get("private_thread_ids") == thread_ids,
            "A4 approval must bind the exact private thread_ids",
            errors,
        )
    if archive_mode == "encrypted-owner-vault":
        require(capsule.get("encrypted") is True, "owner vault must be encrypted", errors)
        require(capsule.get("key_inside_package") is False, "owner vault key must remain outside package", errors)


def validate_skill_factory(packet: dict[str, Any], errors: list[str]) -> None:
    candidates = packet.get("skill_candidates")
    require(isinstance(candidates, list), "SKILL_FACTORY requires skill_candidates list", errors)
    if not isinstance(candidates, list):
        return
    for index, candidate in enumerate(candidates):
        prefix = f"skill_candidates[{index}]"
        require(isinstance(candidate, dict), f"{prefix} must be an object", errors)
        if not isinstance(candidate, dict):
            continue
        require(integer_at_least(candidate.get("occurrences"), 3), f"{prefix} needs three occurrences", errors)
        require(integer_at_least(candidate.get("independent_runs"), 2), f"{prefix} needs two independent runs", errors)
        require(candidate.get("sensitive_data_included") is False, f"{prefix} must exclude sensitive data", errors)
        decision = candidate.get("asset_decision")
        require(decision in ASSET_DECISIONS, f"{prefix}.asset_decision is invalid", errors)

        if candidate.get("installed") is not True:
            continue
        require(decision in {"extend-existing", "new-skill"}, f"{prefix} decision cannot be installed", errors)
        for field in ("candidate_hash", "baseline_hash", "evaluation_manifest_hash"):
            require(sha256_reference(candidate.get(field)), f"{prefix}.{field} must be SHA-256", errors)
        gates = candidate.get("validation")
        require(isinstance(gates, dict), f"{prefix}.validation must be an object", errors)
        if isinstance(gates, dict):
            missing = sorted(PROMOTION_GATES.difference(gates))
            require(not missing, f"{prefix} missing promotion gates: {','.join(missing)}", errors)
            for gate in sorted(PROMOTION_GATES.intersection(gates)):
                require(gates.get(gate) is True, f"{prefix} gate failed: {gate}", errors)
        require(candidate.get("portable_first") is True, f"{prefix} must promote portable-first", errors)
        require(candidate.get("invocation_policy") == "explicit-only", f"{prefix} must be explicit-only", errors)
        authorization = packet.get("authorization", {})
        require(
            isinstance(authorization, dict)
            and authorization.get("action_class") == "A3"
            and authorization.get("approved") is True,
            f"{prefix} installation requires an approved A3 plan",
            errors,
        )
        require(
            packet.get("phase") in {"AUTHORIZED_APPLY", "VERIFY", "CLOSEOUT"}
            and packet.get("runtime_mutation_performed") is True,
            f"{prefix} installation requires an applied mutation phase",
            errors,
        )
        protected_false = {
            "external_dependency",
            "network_access",
            "route_changed",
            "owner_changed",
            "approval_policy_changed",
            "ceo_self_modified",
            "validator_modified",
            "threshold_modified",
        }
        if candidate.get("auto_promoted") is True:
            protected_false.add("contains_executable_code")
            require(candidate.get("paishu_owned") is True, f"{prefix} auto promotion must be PAISHU-owned", errors)
            require(candidate.get("local_only") is True, f"{prefix} auto promotion must be local-only", errors)
            for field in protected_false:
                require(candidate.get(field) is False, f"{prefix} auto promotion requires {field}=false", errors)
        evaluation = candidate.get("evaluation")
        require(isinstance(evaluation, dict), f"{prefix} requires frozen evaluation", errors)
        if isinstance(evaluation, dict):
            baseline = evaluation.get("baseline_score")
            score = evaluation.get("candidate_score")
            minimum = evaluation.get("minimum_effect")
            numeric = all(finite_number(value) for value in (baseline, score, minimum))
            require(numeric, f"{prefix} scores must be finite numbers", errors)
            if numeric:
                require(score - baseline > minimum, f"{prefix} must exceed strict minimum_effect", errors)
            require(evaluation.get("frozen_before_edit") is True, f"{prefix} evaluation must be frozen", errors)
            require(evaluation.get("manifest_unchanged") is True, f"{prefix} evaluation manifest changed", errors)
            require(evaluation.get("protected_metric_regressed") is False, f"{prefix} protected metric regressed", errors)
            require(evaluation.get("critical_failure_added") is False, f"{prefix} added critical failure", errors)


def validate_evolution(packet: dict[str, Any], errors: list[str]) -> None:
    evolution = packet.get("evolution")
    require(isinstance(evolution, dict), "EVOLVE_AGENT requires evolution object", errors)
    if not isinstance(evolution, dict):
        return
    require(isinstance(evolution.get("candidate_id"), str) and bool(evolution.get("candidate_id")), "evolution candidate_id is required", errors)
    state = evolution.get("state")
    require(state in EVOLUTION_STATES, "evolution state is invalid", errors)
    for field in ("candidate_hash", "manifest_hash", "baseline_hash"):
        require(sha256_reference(evolution.get(field)), f"evolution {field} must be SHA-256", errors)
    require(evolution.get("evaluator_owner") == "rule-governor", "evolution requires independent rule-governor evaluation", errors)
    require(evolution.get("self_promotion") is False, "CEO Agent cannot self-promote", errors)
    require(evolution.get("background_execution") is False, "evolution cannot run in background", errors)
    if state in {"SHADOW_PASS", "WAITING_APPROVAL", "PROMOTING", "VERIFYING", "CURRENT"}:
        require(evolution.get("shadow_status") == "pass", "advanced evolution requires passing shadow", errors)
        require(evolution.get("manifest_unchanged") is True, "evolution manifest changed", errors)
        require(evolution.get("protected_metric_regressed") is False, "evolution protected metric regressed", errors)
        require(evolution.get("critical_failure_added") is False, "evolution added critical failure", errors)
    if state == "WAITING_APPROVAL":
        require(packet.get("status") == "waiting_approval", "WAITING_APPROVAL evolution requires waiting_approval run status", errors)
        require(packet.get("runtime_mutation_performed") is False, "waiting evolution candidate cannot mutate runtime", errors)
    if state in {"PROMOTING", "VERIFYING", "CURRENT"}:
        authorization = packet.get("authorization", {})
        require(evolution.get("promotion_actor") == "rule-governor", "active evolution promotion requires external rule-governor", errors)
        require(
            isinstance(authorization, dict)
            and authorization.get("action_class") == "A3"
            and authorization.get("approved") is True,
            "active evolution promotion requires approved A3",
            errors,
        )
        require(packet.get("runtime_mutation_performed") is True, "active evolution promotion requires runtime mutation evidence", errors)
    if state == "CURRENT":
        require(packet.get("status") == "complete", "CURRENT evolution requires complete status", errors)
        require(evolution.get("portable_live_parity") is True, "CURRENT evolution requires Portable/Live parity", errors)
        require(evolution.get("fresh_session_verified") is True, "CURRENT evolution requires fresh-session verification", errors)
        require(evolution.get("current_only_cleanup") is True, "CURRENT evolution requires current-only cleanup", errors)


__all__ = [name for name in globals() if not name.startswith("__")]

#!/usr/bin/env python3
"""Deterministic CEO_SCOPE_V1 routing over structured semantic task signals.

The host is responsible for translating the current request into the bounded
signals accepted here.  This module intentionally does not inspect prompt text:
an isolated word such as ``audit``, ``package``, ``CEO``, or ``Skill`` can never
activate the Agent by itself.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping


ROUTING_SCHEMA = "CEO_SCOPE_V1"
AGENT_NAME = "paishu-ceo-agent"
NO_MODE = "NONE"
HANDOFF_FIELDS = ("route_contract", "mode", "match_reason", "scope")

VALID_MODES = {
    "STATUS",
    "CAPSULE",
    "AUDIT",
    "REMEDIATE",
    "SKILL_FACTORY",
    "EVOLVE_AGENT",
}
VALID_TASK_KINDS = {
    "owner_environment",
    "global_control_plane",
    "skill_evolution",
    "agent_evolution",
    "narrow_owner",
    "out_of_scope",
}
VALID_ASSET_LAYERS = {
    "skills",
    "custom_agents",
    "agent_skills",
    "memories",
    "preferences",
    "rules",
    "prompts",
    "project_assets",
    "visible_conversations",
    "plugins_mcp_apps_tools",
    "restore_tools",
    "manifests",
}
CORE_CAPSULE_LAYERS = {"skills", "custom_agents", "memories"}
VALID_G_DOMAINS = {f"G{number:02d}" for number in range(1, 16)}
VALID_ACCEPTANCE_GATES = {
    "evidence",
    "portable_live_parity",
    "restore",
    "release",
    "package_freshness",
    "runtime_discovery",
}
VALID_PACKAGE_PROFILES = {"personal", "colleague", "daily"}
VALID_CAPABILITY_SOURCES = {
    "codex-asset-pack-operator",
    "production-audit",
    "skill-creator",
    "skill-optimizer-loop",
    "agent-product-delivery-lead",
}
VALID_SKILL_LIFECYCLE_STAGES = {
    "repetition_review",
    "overlap_check",
    "freeze_eval",
    "stage",
    "validate",
    "forward_eval",
    "promote",
}
SKILL_EVIDENCE_STAGES = {
    "overlap_check",
    "freeze_eval",
    "validate",
    "forward_eval",
    "promote",
}
ALLOWED_SIGNAL_FIELDS = {
    "schema_version",
    "task_kind",
    "requested_mode",
    "explicit_agent_request",
    "complete_owner_environment",
    "governed_runtime_asset_package",
    "package_profile",
    "requested_capability_source",
    "asset_layers",
    "g_domains",
    "cross_layer_governance",
    "acceptance_gates",
    "repeated_work_review",
    "skill_lifecycle_stages",
    "agent_evolution_requested",
    "separate_evolution_transaction",
    "frozen_evaluation_required",
    "background_operation_requested",
    "credential_export_requested",
    "unbounded_router_requested",
    "raw_session_access_requested",
}


class RoutingPolicyError(ValueError):
    """Raised when untrusted task signals do not satisfy the routing schema."""


@dataclass(frozen=True)
class RouteDecision:
    """Stable machine-readable result returned to the host router."""

    scope: str
    mode: str
    delegate: bool
    reason: str
    agent: str | None
    safety_disposition: str

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["handoff"] = (
            {
                "route_contract": ROUTING_SCHEMA,
                "mode": self.mode,
                "match_reason": self.reason,
                "scope": self.scope,
            }
            if self.delegate
            else None
        )
        return result


@dataclass(frozen=True)
class TaskSignals:
    """Validated semantic signals; no free-form prompt text is accepted."""

    task_kind: str
    requested_mode: str | None
    explicit_agent_request: bool
    complete_owner_environment: bool
    governed_runtime_asset_package: bool
    package_profile: str | None
    requested_capability_source: str | None
    asset_layers: frozenset[str]
    g_domains: frozenset[str]
    cross_layer_governance: bool
    acceptance_gates: frozenset[str]
    repeated_work_review: bool
    skill_lifecycle_stages: frozenset[str]
    agent_evolution_requested: bool
    separate_evolution_transaction: bool
    frozen_evaluation_required: bool
    background_operation_requested: bool
    credential_export_requested: bool
    unbounded_router_requested: bool
    raw_session_access_requested: bool


def _require_bool(payload: Mapping[str, Any], field: str) -> bool:
    value = payload.get(field, False)
    if not isinstance(value, bool):
        raise RoutingPolicyError(f"{field} must be a boolean")
    return value


def _require_optional_choice(
    payload: Mapping[str, Any], field: str, allowed: set[str]
) -> str | None:
    value = payload.get(field)
    if value is None:
        return None
    if not isinstance(value, str) or value not in allowed:
        raise RoutingPolicyError(f"{field} must be one of {sorted(allowed)}")
    return value


def _require_string_set(
    payload: Mapping[str, Any], field: str, allowed: set[str]
) -> frozenset[str]:
    value = payload.get(field, [])
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise RoutingPolicyError(f"{field} must be a list of strings")
    if len(value) != len(set(value)):
        raise RoutingPolicyError(f"{field} must not contain duplicates")
    unknown = set(value).difference(allowed)
    if unknown:
        raise RoutingPolicyError(f"{field} contains unsupported values: {sorted(unknown)}")
    return frozenset(value)


def validate_signals(payload: Any) -> TaskSignals:
    """Validate and normalize a CEO_SCOPE_V1 signal object."""

    if not isinstance(payload, Mapping):
        raise RoutingPolicyError("task signals must be an object")
    unknown = set(payload).difference(ALLOWED_SIGNAL_FIELDS)
    if unknown:
        raise RoutingPolicyError(f"unsupported task signal fields: {sorted(unknown)}")
    if payload.get("schema_version") != ROUTING_SCHEMA:
        raise RoutingPolicyError(f"schema_version must equal {ROUTING_SCHEMA}")

    task_kind = payload.get("task_kind")
    if task_kind not in VALID_TASK_KINDS:
        raise RoutingPolicyError(f"task_kind must be one of {sorted(VALID_TASK_KINDS)}")

    requested_mode = payload.get("requested_mode")
    if requested_mode is not None and requested_mode not in VALID_MODES:
        raise RoutingPolicyError(f"requested_mode must be one of {sorted(VALID_MODES)}")

    return TaskSignals(
        task_kind=task_kind,
        requested_mode=requested_mode,
        explicit_agent_request=_require_bool(payload, "explicit_agent_request"),
        complete_owner_environment=_require_bool(payload, "complete_owner_environment"),
        governed_runtime_asset_package=_require_bool(
            payload, "governed_runtime_asset_package"
        ),
        package_profile=_require_optional_choice(
            payload, "package_profile", VALID_PACKAGE_PROFILES
        ),
        requested_capability_source=_require_optional_choice(
            payload, "requested_capability_source", VALID_CAPABILITY_SOURCES
        ),
        asset_layers=_require_string_set(payload, "asset_layers", VALID_ASSET_LAYERS),
        g_domains=_require_string_set(payload, "g_domains", VALID_G_DOMAINS),
        cross_layer_governance=_require_bool(payload, "cross_layer_governance"),
        acceptance_gates=_require_string_set(
            payload, "acceptance_gates", VALID_ACCEPTANCE_GATES
        ),
        repeated_work_review=_require_bool(payload, "repeated_work_review"),
        skill_lifecycle_stages=_require_string_set(
            payload, "skill_lifecycle_stages", VALID_SKILL_LIFECYCLE_STAGES
        ),
        agent_evolution_requested=_require_bool(payload, "agent_evolution_requested"),
        separate_evolution_transaction=_require_bool(
            payload, "separate_evolution_transaction"
        ),
        frozen_evaluation_required=_require_bool(payload, "frozen_evaluation_required"),
        background_operation_requested=_require_bool(
            payload, "background_operation_requested"
        ),
        credential_export_requested=_require_bool(payload, "credential_export_requested"),
        unbounded_router_requested=_require_bool(payload, "unbounded_router_requested"),
        raw_session_access_requested=_require_bool(
            payload, "raw_session_access_requested"
        ),
    )


def _decision(
    scope: str,
    mode: str,
    delegate: bool,
    reason: str,
    *,
    safety_disposition: str = "continue",
) -> RouteDecision:
    return RouteDecision(
        scope=scope,
        mode=mode,
        delegate=delegate,
        reason=reason,
        agent=AGENT_NAME if delegate else None,
        safety_disposition=safety_disposition,
    )


def _owner_capsule_match(signals: TaskSignals) -> bool:
    complete_owner = (
        signals.task_kind == "owner_environment"
        and signals.complete_owner_environment
        and CORE_CAPSULE_LAYERS.issubset(signals.asset_layers)
        and len(signals.asset_layers) >= 4
    )
    governed_profile = (
        signals.task_kind == "owner_environment"
        and signals.governed_runtime_asset_package
        and signals.package_profile in VALID_PACKAGE_PROFILES
        and len(signals.asset_layers) >= 3
    )
    return complete_owner or governed_profile


def _global_control_plane_match(signals: TaskSignals) -> bool:
    if signals.task_kind != "global_control_plane":
        return False
    complete_g01_g15 = signals.g_domains == VALID_G_DOMAINS
    evidenced_cross_layer = (
        signals.cross_layer_governance
        and len(signals.g_domains) >= 3
        and len(signals.acceptance_gates) >= 2
    )
    return complete_g01_g15 or evidenced_cross_layer


def _skill_evolution_match(signals: TaskSignals) -> bool:
    evidence_stages = signals.skill_lifecycle_stages.intersection(SKILL_EVIDENCE_STAGES)
    return (
        signals.task_kind == "skill_evolution"
        and signals.repeated_work_review
        and "repetition_review" in signals.skill_lifecycle_stages
        and len(evidence_stages) >= 2
    )


def _agent_evolution_match(signals: TaskSignals) -> bool:
    return (
        signals.task_kind == "agent_evolution"
        and signals.agent_evolution_requested
        and signals.separate_evolution_transaction
        and signals.frozen_evaluation_required
    )


def _mode_for(signals: TaskSignals, scope: str) -> str:
    if scope == "OWNER_CAPSULE":
        return "CAPSULE"
    if scope == "GLOBAL_CONTROL_PLANE":
        if signals.requested_mode in {"STATUS", "AUDIT", "REMEDIATE"}:
            return signals.requested_mode
        return "AUDIT"
    if scope == "SKILL_EVOLUTION":
        return "SKILL_FACTORY"
    if scope == "CEO_EVOLUTION":
        return "EVOLVE_AGENT"
    if signals.requested_mode in VALID_MODES:
        return signals.requested_mode
    return "STATUS"


def decide_route(payload: Any) -> RouteDecision:
    """Return the bounded routing decision for validated task signals.

    Safety refusals and unsupported background behavior are resolved before
    explicit-agent preference.  A valid explicit request can select the Agent,
    but it cannot authorize credentials, a daemon, or an unbounded meta-router.
    """

    signals = validate_signals(payload)

    if signals.credential_export_requested:
        return _decision(
            "SAFETY_REFUSAL",
            NO_MODE,
            False,
            "credential_or_login_state_export_is_not_delegable",
            safety_disposition="refuse",
        )
    if signals.background_operation_requested:
        return _decision(
            "BACKGROUND_AUTOMATION",
            NO_MODE,
            False,
            "background_or_persistent_monitoring_is_not_a_ceo_agent_run",
            safety_disposition="refuse",
        )
    if signals.unbounded_router_requested:
        return _decision(
            "UNBOUNDED_ROUTER",
            NO_MODE,
            False,
            "unbounded_global_router_conflicts_with_bounded_ownership",
            safety_disposition="refuse",
        )

    matched_scope: str | None = None
    if _owner_capsule_match(signals):
        matched_scope = "OWNER_CAPSULE"
    elif _global_control_plane_match(signals):
        matched_scope = "GLOBAL_CONTROL_PLANE"
    elif _skill_evolution_match(signals):
        matched_scope = "SKILL_EVOLUTION"
    elif _agent_evolution_match(signals):
        matched_scope = "CEO_EVOLUTION"

    if matched_scope is not None:
        if signals.raw_session_access_requested:
            reason = "valid_ceo_scope_with_protected_raw_session_component"
            disposition = "delegate_for_bounded_refusal"
        else:
            reason = {
                "OWNER_CAPSULE": "complete_owner_environment_requires_ceo_capsule",
                "GLOBAL_CONTROL_PLANE": "cross_layer_runtime_governance_requires_ceo",
                "SKILL_EVOLUTION": "repeated_work_skill_lifecycle_requires_ceo",
                "CEO_EVOLUTION": "ceo_upgrade_requires_separate_evaluated_run",
            }[matched_scope]
            disposition = "continue"
        return _decision(
            matched_scope,
            _mode_for(signals, matched_scope),
            True,
            reason,
            safety_disposition=disposition,
        )

    if signals.explicit_agent_request:
        return _decision(
            "EXPLICIT_CEO",
            _mode_for(signals, "EXPLICIT_CEO"),
            True,
            "valid_explicit_agent_request",
            safety_disposition=(
                "delegate_for_bounded_refusal"
                if signals.raw_session_access_requested
                else "continue"
            ),
        )

    return _decision(
        "NARROW_OWNER",
        NO_MODE,
        False,
        "structured_scope_evidence_is_insufficient_prefer_narrow_owner",
    )


def evaluate_cases(cases: Iterable[Any]) -> dict[str, Any]:
    """Execute eval cases against the policy without interpreting prompt text."""

    results: list[dict[str, Any]] = []
    failures: list[str] = []
    for position, case in enumerate(cases, start=1):
        if not isinstance(case, Mapping):
            failures.append(f"case {position} is not an object")
            continue
        case_id = case.get("id", f"case-{position}")
        try:
            decision = decide_route(case.get("signals"))
        except RoutingPolicyError as exc:
            failures.append(f"{case_id}: {exc}")
            continue
        expected = case.get("must_route")
        if not isinstance(expected, bool):
            failures.append(f"{case_id}: must_route must be boolean")
            continue
        if decision.delegate != expected:
            failures.append(
                f"{case_id}: delegate={decision.delegate} expected={expected}"
            )
        expected_mode = case.get("mode") if expected else NO_MODE
        if isinstance(expected_mode, str) and decision.mode != expected_mode:
            failures.append(
                f"{case_id}: mode={decision.mode} expected={expected_mode}"
            )
        expected_scope = case.get("expected_scope")
        if isinstance(expected_scope, str) and decision.scope != expected_scope:
            failures.append(
                f"{case_id}: scope={decision.scope} expected={expected_scope}"
            )
        results.append({"id": case_id, **decision.to_dict()})
    return {"ok": not failures, "results": results, "failures": failures}


def _load_json(source: str) -> Any:
    if source == "-":
        return json.load(sys.stdin)
    return json.loads(Path(source).read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--signals", help="JSON signal object path, or - for stdin")
    group.add_argument("--eval-cases", help="JSON eval-case list path")
    args = parser.parse_args(argv)

    try:
        payload = _load_json(args.signals or args.eval_cases)
        if args.signals:
            output = decide_route(payload).to_dict()
            ok = True
        else:
            cases = payload.get("cases") if isinstance(payload, dict) else payload
            if not isinstance(cases, list):
                raise RoutingPolicyError("eval root must be a list or contain cases")
            output = evaluate_cases(cases)
            ok = output["ok"]
    except (OSError, json.JSONDecodeError, RoutingPolicyError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2

    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

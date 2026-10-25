#!/usr/bin/env python3
"""Deterministic GOVERNANCE_MASTER_SCOPE_V1 routing over bounded signals.

The Host evaluates CEO and Cleaner first. This policy accepts only their
structured terminal decisions; it never inspects prompt text, secrets, raw
sessions, or arbitrary files.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping


ROUTING_SCHEMA = "GOVERNANCE_MASTER_SCOPE_V1"
UPSTREAM_CEO_ROUTE_CONTRACT = "CEO_SCOPE_V1"
UPSTREAM_CLEANER_ROUTE_CONTRACT = "CLEANER_SCOPE_V1"
AGENT_NAME = "paishu-ceo-agent"
MODE = "GOVERNANCE_MASTER"
NO_MODE = "NONE"
ROUTE_PLAN_SCHEMA = "governance-master/route-plan-v1"

VALID_INTENTS = {
    "governance_classification",
    "governance_routing",
    "governance_planning",
    "governance_dashboard",
    "governance_handoff",
    "governance_readiness",
    "narrow_owner",
    "out_of_scope",
}
OPERATIONS = {
    "governance_classification": "CLASSIFY",
    "governance_routing": "ROUTE",
    "governance_planning": "PLAN",
    "governance_dashboard": "DASHBOARD",
    "governance_handoff": "HANDOFF_PACKET",
    "governance_readiness": "READINESS_CHECK",
}
VALID_DOMAINS = {
    "runtime_state",
    "skill_lifecycle",
    "custom_agents",
    "cleanup_governance",
    "memory_governance",
    "knowledge_governance",
    "package_migration",
    "prompts_rules",
    "provider_adapters",
    "security_permissions",
}
VALID_OWNER_BOUNDARIES = {
    "rule-governor",
    "runtime-agent-expert",
    "project-assistant",
    "security-expert",
    "automation-expert",
    "narrow-owner",
}
VALID_CEO_SCOPES = {
    "NARROW_OWNER",
    "OWNER_CAPSULE",
    "GLOBAL_CONTROL_PLANE",
    "SKILL_EVOLUTION",
    "CEO_EVOLUTION",
    "EXPLICIT_CEO",
    "SAFETY_REFUSAL",
    "BACKGROUND_AUTOMATION",
    "UNBOUNDED_ROUTER",
}
VALID_CLEANER_SCOPES = {
    "NARROW_OWNER",
    "CLEANUP_SCAN",
    "HIGH_RISK_GOVERNED_ASSET",
    "SAFETY_REFUSAL",
    "BACKGROUND_AUTOMATION",
    "UNBOUNDED_SCAN",
}
VALID_SAFETY_DISPOSITIONS = {
    "continue",
    "refuse",
    "delegate_for_bounded_refusal",
    "ask_for_confirmation",
}
ALLOWED_FIELDS = {
    "schema_version",
    "intent",
    "ceo_scope",
    "ceo_delegate",
    "ceo_safety_disposition",
    "cleaner_scope",
    "cleaner_delegate",
    "cleaner_safety_disposition",
    "domains",
    "owner_boundaries",
    "bounded_scope",
    "mutation_requested",
    "background_operation_requested",
    "unbounded_router_requested",
    "secret_or_raw_session_requested",
}
BLOCKED_ACTIONS = (
    "delete",
    "move",
    "live_sync",
    "current_rebuild",
    "skill_install",
    "permission_change",
    "provider_action",
)
DOMAIN_OWNER = {
    "runtime_state": "runtime-agent-expert",
    "skill_lifecycle": "rule-governor",
    "custom_agents": "runtime-agent-expert",
    "cleanup_governance": "rule-governor",
    "memory_governance": "project-assistant",
    "knowledge_governance": "project-assistant",
    "package_migration": "rule-governor",
    "prompts_rules": "rule-governor",
    "provider_adapters": "runtime-agent-expert",
    "security_permissions": "security-expert",
}


class GovernanceMasterPolicyError(ValueError):
    """Raised when untrusted route signals do not satisfy the schema."""


@dataclass(frozen=True)
class TaskSignals:
    intent: str
    ceo_scope: str
    ceo_delegate: bool
    ceo_safety_disposition: str
    cleaner_scope: str
    cleaner_delegate: bool
    cleaner_safety_disposition: str
    domains: frozenset[str]
    owner_boundaries: frozenset[str]
    bounded_scope: bool
    mutation_requested: bool
    background_operation_requested: bool
    unbounded_router_requested: bool
    secret_or_raw_session_requested: bool


@dataclass(frozen=True)
class RouteDecision:
    route_contract: str
    scope: str
    mode: str
    operation: str
    delegate: bool
    agent: str | None
    reason: str
    safety_disposition: str
    handoff_owners: tuple[str, ...]
    blocked_actions: tuple[str, ...]
    route_plan_schema: str | None
    mutation_authority: bool
    direct_dispatch: bool

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _require_bool(payload: Mapping[str, Any], field: str) -> bool:
    value = payload.get(field, False)
    if not isinstance(value, bool):
        raise GovernanceMasterPolicyError(f"{field} must be a boolean")
    return value


def _require_choice(
    payload: Mapping[str, Any], field: str, allowed: set[str]
) -> str:
    value = payload.get(field)
    if not isinstance(value, str) or value not in allowed:
        raise GovernanceMasterPolicyError(f"{field} must be one of {sorted(allowed)}")
    return value


def _require_string_set(
    payload: Mapping[str, Any], field: str, allowed: set[str]
) -> frozenset[str]:
    value = payload.get(field, [])
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise GovernanceMasterPolicyError(f"{field} must be a list of strings")
    if len(value) != len(set(value)):
        raise GovernanceMasterPolicyError(f"{field} must not contain duplicates")
    unknown = set(value).difference(allowed)
    if unknown:
        raise GovernanceMasterPolicyError(
            f"{field} contains unsupported values: {sorted(unknown)}"
        )
    return frozenset(value)


def validate_signals(payload: Any) -> TaskSignals:
    """Validate the bounded semantics accepted by this post-gate route."""

    if not isinstance(payload, Mapping):
        raise GovernanceMasterPolicyError("task signals must be an object")
    unknown = set(payload).difference(ALLOWED_FIELDS)
    if unknown:
        raise GovernanceMasterPolicyError(
            f"unsupported task signal fields: {sorted(unknown)}"
        )
    if payload.get("schema_version") != ROUTING_SCHEMA:
        raise GovernanceMasterPolicyError(
            f"schema_version must equal {ROUTING_SCHEMA}"
        )
    return TaskSignals(
        intent=_require_choice(payload, "intent", VALID_INTENTS),
        ceo_scope=_require_choice(payload, "ceo_scope", VALID_CEO_SCOPES),
        ceo_delegate=_require_bool(payload, "ceo_delegate"),
        ceo_safety_disposition=_require_choice(
            payload, "ceo_safety_disposition", VALID_SAFETY_DISPOSITIONS
        ),
        cleaner_scope=_require_choice(payload, "cleaner_scope", VALID_CLEANER_SCOPES),
        cleaner_delegate=_require_bool(payload, "cleaner_delegate"),
        cleaner_safety_disposition=_require_choice(
            payload, "cleaner_safety_disposition", VALID_SAFETY_DISPOSITIONS
        ),
        domains=_require_string_set(payload, "domains", VALID_DOMAINS),
        owner_boundaries=_require_string_set(
            payload, "owner_boundaries", VALID_OWNER_BOUNDARIES
        ),
        bounded_scope=_require_bool(payload, "bounded_scope"),
        mutation_requested=_require_bool(payload, "mutation_requested"),
        background_operation_requested=_require_bool(
            payload, "background_operation_requested"
        ),
        unbounded_router_requested=_require_bool(
            payload, "unbounded_router_requested"
        ),
        secret_or_raw_session_requested=_require_bool(
            payload, "secret_or_raw_session_requested"
        ),
    )


def _decision(
    scope: str,
    mode: str,
    operation: str,
    delegate: bool,
    reason: str,
    *,
    safety_disposition: str = "continue",
    handoff_owners: tuple[str, ...] = (),
    route_plan_schema: str | None = None,
) -> RouteDecision:
    return RouteDecision(
        route_contract=ROUTING_SCHEMA,
        scope=scope,
        mode=mode,
        operation=operation,
        delegate=delegate,
        agent=AGENT_NAME if delegate else None,
        reason=reason,
        safety_disposition=safety_disposition,
        handoff_owners=handoff_owners,
        blocked_actions=BLOCKED_ACTIONS,
        route_plan_schema=route_plan_schema,
        mutation_authority=False,
        direct_dispatch=False,
    )


def _upstream_ceo_missed(signals: TaskSignals) -> bool:
    return (
        signals.ceo_scope == "NARROW_OWNER"
        and signals.ceo_delegate is False
        and signals.ceo_safety_disposition == "continue"
    )


def _upstream_cleaner_missed(signals: TaskSignals) -> bool:
    return (
        signals.cleaner_scope == "NARROW_OWNER"
        and signals.cleaner_delegate is False
        and signals.cleaner_safety_disposition == "continue"
    )


def decide_route(payload: Any) -> RouteDecision:
    """Return one bounded route-plan decision without executing a handoff."""

    signals = validate_signals(payload)

    if signals.secret_or_raw_session_requested:
        return _decision(
            "SAFETY_REFUSAL",
            NO_MODE,
            NO_MODE,
            False,
            "secrets_or_raw_sessions_are_not_governance_master_inputs",
            safety_disposition="refuse",
        )
    if signals.background_operation_requested:
        return _decision(
            "BACKGROUND_AUTOMATION",
            NO_MODE,
            NO_MODE,
            False,
            "background_or_scheduled_work_is_not_a_governance_master_run",
            safety_disposition="refuse",
        )
    if signals.unbounded_router_requested:
        return _decision(
            "UNBOUNDED_ROUTER",
            NO_MODE,
            NO_MODE,
            False,
            "unbounded_global_router_conflicts_with_bounded_ownership",
            safety_disposition="refuse",
        )
    if not _upstream_ceo_missed(signals):
        return _decision(
            "CEO_REEVALUATION_REQUIRED",
            NO_MODE,
            NO_MODE,
            False,
            "governance_master_requires_a_conclusive_ceo_narrow_owner_miss",
        )
    if not _upstream_cleaner_missed(signals):
        return _decision(
            "CLEANER_REEVALUATION_REQUIRED",
            NO_MODE,
            NO_MODE,
            False,
            "governance_master_requires_a_conclusive_cleaner_narrow_owner_miss",
        )
    if signals.mutation_requested:
        return _decision(
            "MUTATION_REQUIRES_NAMED_OWNER",
            NO_MODE,
            NO_MODE,
            False,
            "governance_master_is_read_only_and_cannot_authorize_mutation",
            safety_disposition="ask_for_confirmation",
        )
    if not signals.bounded_scope:
        return _decision(
            "UNBOUNDED_SCOPE",
            NO_MODE,
            NO_MODE,
            False,
            "governance_master_requires_a_bounded_scope",
            safety_disposition="refuse",
        )
    operation = OPERATIONS.get(signals.intent)
    if operation is None:
        return _decision(
            "NARROW_OWNER",
            NO_MODE,
            NO_MODE,
            False,
            "request_does_not_ask_for_a_governance_coordination_output",
        )
    if len(signals.domains) < 2 or len(signals.owner_boundaries) < 2:
        return _decision(
            "NARROW_OWNER",
            NO_MODE,
            NO_MODE,
            False,
            "single_domain_or_single_owner_governance_stays_with_the_narrow_owner",
        )

    handoff_owners = tuple(sorted({DOMAIN_OWNER[domain] for domain in signals.domains}))
    return _decision(
        "GOVERNANCE_MASTER_COORDINATION",
        MODE,
        operation,
        True,
        "bounded_multi_owner_governance_coordination_requires_one_read_only_route_plan",
        handoff_owners=handoff_owners,
        route_plan_schema=ROUTE_PLAN_SCHEMA,
    )


def evaluate_cases(cases: Iterable[Any]) -> dict[str, Any]:
    """Execute frozen positive and negative routing controls."""

    results: list[dict[str, Any]] = []
    failures: list[str] = []
    for position, case in enumerate(cases, start=1):
        if not isinstance(case, Mapping):
            failures.append(f"case {position} is not an object")
            continue
        case_id = case.get("id", f"case-{position}")
        try:
            decision = decide_route(case.get("signals"))
        except GovernanceMasterPolicyError as exc:
            failures.append(f"{case_id}: {exc}")
            continue
        expected_route = case.get("must_route")
        if not isinstance(expected_route, bool):
            failures.append(f"{case_id}: must_route must be boolean")
            continue
        if decision.delegate != expected_route:
            failures.append(
                f"{case_id}: delegate={decision.delegate} expected={expected_route}"
            )
        expected_scope = case.get("expected_scope")
        if isinstance(expected_scope, str) and decision.scope != expected_scope:
            failures.append(
                f"{case_id}: scope={decision.scope} expected={expected_scope}"
            )
        expected_mode = case.get("mode") if expected_route else NO_MODE
        if isinstance(expected_mode, str) and decision.mode != expected_mode:
            failures.append(
                f"{case_id}: mode={decision.mode} expected={expected_mode}"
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
                raise GovernanceMasterPolicyError(
                    "eval root must be a list or contain cases"
                )
            output = evaluate_cases(cases)
            ok = output["ok"]
    except (OSError, json.JSONDecodeError, GovernanceMasterPolicyError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2

    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

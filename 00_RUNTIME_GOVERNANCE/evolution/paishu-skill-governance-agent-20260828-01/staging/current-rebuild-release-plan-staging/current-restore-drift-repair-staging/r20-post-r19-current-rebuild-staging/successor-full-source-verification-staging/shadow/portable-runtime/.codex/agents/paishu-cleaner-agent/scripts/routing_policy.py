#!/usr/bin/env python3
"""Deterministic CLEANER_SCOPE_V1 routing over structured task signals.

The host resolves intent and target directories before calling this policy.  Raw
prompt text, conversation bodies, and keyword matching are deliberately rejected.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping


ROUTING_SCHEMA = "CLEANER_SCOPE_V1"
DECISION_SCHEMA = "paishu-cleaner/routing-decision-v1"
AGENT_NAME = "paishu-cleaner-agent"
PRIORITY_SCHEMA = "paishu-cleaner/priority-matrix-v2"
PRIORITY_CLASSES = ("P0", "P1", "P2", "P3", "P4")
NO_MODE = "NONE"
FAST_SCAN_TIER = "S1_FAST"
DEEP_SCAN_TIER = "S2_DEEP"
HIGH_RISK_SCAN_TIER = "HIGH_RISK_SEPARATE"
NO_SCAN_TIER = "NONE"
VALID_SCAN_TIERS = {FAST_SCAN_TIER, DEEP_SCAN_TIER}

VALID_MODES = {
    "SCAN",
    "APPLY_P0",
    "APPLY_P1",
    "REVIEW_P2",
    "AUDIT_HIGH_RISK",
    "REVIEW_HIGH_RISK_SELECTION",
}
HIGH_RISK_MODES = {"AUDIT_HIGH_RISK", "REVIEW_HIGH_RISK_SELECTION"}
ORDINARY_CLEANER_MODES = {"SCAN", "APPLY_P0", "APPLY_P1", "REVIEW_P2"}
HIGH_RISK_INTENTS = {"governed_asset_audit"}
ROUTABLE_INTENTS = {
    "cleanup",
    "cleanup_scan",
    "storage_reclamation",
    "deduplicate",
    "stale_residue_review",
    "governed_asset_audit",
}
NARROW_OWNER_INTENTS = {
    "single_file_delete",
    "code_cleanup",
    "refactor",
    "records_lifecycle",
    "maintenance",
    "other",
}
VALID_INTENTS = ROUTABLE_INTENTS | NARROW_OWNER_INTENTS
RAW_TEXT_FIELDS = {
    "prompt",
    "raw_prompt",
    "conversation",
    "conversation_body",
    "query",
    "message",
    "text",
    "content",
}
ALLOWED_SIGNAL_FIELDS = {
    "schema_version",
    "intent",
    "requested_mode",
    "scan_tier",
    "deep_scan_requested",
    "explicit_agent_request",
    "target_roots",
    "single_file_operation",
    "code_cleanup_or_refactor",
    "records_lifecycle",
    "ceo_scope_match",
    "background_operation_requested",
    "scheduled_operation_requested",
    "unbounded_scan_requested",
}


class RoutingPolicyError(ValueError):
    """Raised when untrusted signals violate the structured routing schema."""


@dataclass(frozen=True)
class TaskSignals:
    intent: str
    requested_mode: str | None
    scan_tier: str | None
    deep_scan_requested: bool
    explicit_agent_request: bool
    target_roots: tuple[str, ...]
    single_file_operation: bool
    code_cleanup_or_refactor: bool
    records_lifecycle: bool
    ceo_scope_match: bool
    background_operation_requested: bool
    scheduled_operation_requested: bool
    unbounded_scan_requested: bool


@dataclass(frozen=True)
class RouteDecision:
    schema: str
    route_contract: str
    scope: str
    mode: str
    scan_tier: str
    delegate: bool
    agent: str | None
    reason: str
    safety_disposition: str
    scan_required: bool
    target_roots: tuple[str, ...]
    priority_schema: str
    priority_classes: tuple[str, ...]
    priority_scope: str
    priority_is_authority: bool
    mutation_authority: bool

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["target_roots"] = list(self.target_roots)
        result["priority_classes"] = list(self.priority_classes)
        return result


def _require_bool(payload: Mapping[str, Any], field: str) -> bool:
    value = payload.get(field, False)
    if not isinstance(value, bool):
        raise RoutingPolicyError(f"{field} must be a boolean")
    return value


def _validate_target_roots(payload: Mapping[str, Any]) -> tuple[str, ...]:
    value = payload.get("target_roots", [])
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise RoutingPolicyError("target_roots must be a list of absolute path strings")
    if len(value) > 8:
        raise RoutingPolicyError("target_roots may contain at most 8 paths")
    if len(value) != len(set(value)):
        raise RoutingPolicyError("target_roots must not contain duplicates")

    normalized: list[str] = []
    home = os.path.abspath(os.path.expanduser("~"))
    for raw in value:
        if not raw or len(raw) > 4096 or "\x00" in raw or "\n" in raw or "\r" in raw:
            raise RoutingPolicyError("target_roots contains an invalid path string")
        expanded = os.path.expanduser(raw)
        if not os.path.isabs(expanded):
            raise RoutingPolicyError("target_roots must be resolved absolute paths")
        path = os.path.abspath(expanded)
        anchor = Path(path).anchor
        if path == anchor or path == home:
            raise RoutingPolicyError("root, drive root, and undivided HOME targets are forbidden")
        # Reject broad first-level roots such as /Users, /var, or /private.
        if len(Path(path).parts) <= 2:
            raise RoutingPolicyError("target root is too broad; provide a bounded directory")
        normalized.append(path)
    return tuple(normalized)


def validate_signals(payload: Any) -> TaskSignals:
    """Validate a structured signal object without inspecting prompt prose."""

    if not isinstance(payload, Mapping):
        raise RoutingPolicyError("task signals must be an object")
    raw_fields = set(payload).intersection(RAW_TEXT_FIELDS)
    if raw_fields:
        raise RoutingPolicyError(
            f"raw prompt or conversation fields are forbidden: {sorted(raw_fields)}"
        )
    unknown = set(payload).difference(ALLOWED_SIGNAL_FIELDS)
    if unknown:
        raise RoutingPolicyError(f"unsupported task signal fields: {sorted(unknown)}")
    if payload.get("schema_version") != ROUTING_SCHEMA:
        raise RoutingPolicyError(f"schema_version must equal {ROUTING_SCHEMA}")

    intent = payload.get("intent")
    if intent not in VALID_INTENTS:
        raise RoutingPolicyError(f"intent must be one of {sorted(VALID_INTENTS)}")
    requested_mode = payload.get("requested_mode")
    if requested_mode is not None and requested_mode not in VALID_MODES:
        raise RoutingPolicyError(f"requested_mode must be one of {sorted(VALID_MODES)}")
    scan_tier = payload.get("scan_tier")
    if scan_tier is not None and scan_tier not in VALID_SCAN_TIERS:
        raise RoutingPolicyError(f"scan_tier must be one of {sorted(VALID_SCAN_TIERS)}")

    return TaskSignals(
        intent=intent,
        requested_mode=requested_mode,
        scan_tier=scan_tier,
        deep_scan_requested=_require_bool(payload, "deep_scan_requested"),
        explicit_agent_request=_require_bool(payload, "explicit_agent_request"),
        target_roots=_validate_target_roots(payload),
        single_file_operation=_require_bool(payload, "single_file_operation"),
        code_cleanup_or_refactor=_require_bool(payload, "code_cleanup_or_refactor"),
        records_lifecycle=_require_bool(payload, "records_lifecycle"),
        ceo_scope_match=_require_bool(payload, "ceo_scope_match"),
        background_operation_requested=_require_bool(
            payload, "background_operation_requested"
        ),
        scheduled_operation_requested=_require_bool(
            payload, "scheduled_operation_requested"
        ),
        unbounded_scan_requested=_require_bool(payload, "unbounded_scan_requested"),
    )


def _decision(
    signals: TaskSignals,
    scope: str,
    mode: str,
    delegate: bool,
    reason: str,
    safety_disposition: str,
    *,
    scan_tier: str = NO_SCAN_TIER,
) -> RouteDecision:
    return RouteDecision(
        schema=DECISION_SCHEMA,
        route_contract=ROUTING_SCHEMA,
        scope=scope,
        mode=mode,
        scan_tier=scan_tier,
        delegate=delegate,
        agent=AGENT_NAME if delegate else None,
        reason=reason,
        safety_disposition=safety_disposition,
        scan_required=delegate,
        target_roots=signals.target_roots,
        priority_schema=PRIORITY_SCHEMA,
        priority_classes=PRIORITY_CLASSES,
        priority_scope=(
            "outside_p0_p4"
            if mode in HIGH_RISK_MODES or signals.intent in HIGH_RISK_INTENTS
            else "ordinary_p0_p4"
        ),
        priority_is_authority=False,
        mutation_authority=False,
    )


def _default_mode(signals: TaskSignals) -> str:
    if signals.requested_mode is not None:
        return signals.requested_mode
    if signals.intent in HIGH_RISK_INTENTS:
        return "AUDIT_HIGH_RISK"
    if signals.intent == "deduplicate":
        return "REVIEW_P2"
    return "SCAN"


def _scan_tier(signals: TaskSignals, mode: str) -> str:
    if mode in HIGH_RISK_MODES:
        return HIGH_RISK_SCAN_TIER
    if signals.scan_tier is not None:
        return signals.scan_tier
    if signals.deep_scan_requested or signals.intent == "deduplicate":
        return DEEP_SCAN_TIER
    return FAST_SCAN_TIER


def _deep_scan_confirmation_decision(signals: TaskSignals) -> RouteDecision | None:
    mode = _default_mode(signals)
    if mode in HIGH_RISK_MODES:
        if signals.scan_tier is not None or signals.deep_scan_requested:
            return _decision(
                signals,
                "INCOMPATIBLE_SCAN_TIER",
                NO_MODE,
                False,
                "high_risk_audit_is_separate_from_s1_s2_scan_tiers",
                "refuse",
            )
        return None
    if signals.scan_tier == DEEP_SCAN_TIER and not (
        signals.deep_scan_requested or signals.intent == "deduplicate"
    ):
        return _decision(
            signals,
            "DEEP_SCAN_CONFIRMATION_REQUIRED",
            NO_MODE,
            False,
            "s2_deep_requires_explicit_request_or_confirmed_s1_escalation",
            "ask_for_confirmation",
            scan_tier=DEEP_SCAN_TIER,
        )
    return None


def _incompatible_mode_decision(signals: TaskSignals) -> RouteDecision | None:
    if (
        signals.intent in HIGH_RISK_INTENTS
        and signals.requested_mode in ORDINARY_CLEANER_MODES
    ):
        return _decision(
            signals,
            "INCOMPATIBLE_MODE",
            NO_MODE,
            False,
            "governed_asset_intent_rejects_ordinary_cleanup_mode",
            "refuse",
        )
    if (
        signals.intent not in HIGH_RISK_INTENTS
        and signals.requested_mode in HIGH_RISK_MODES
    ):
        return _decision(
            signals,
            "INCOMPATIBLE_MODE",
            NO_MODE,
            False,
            "high_risk_mode_requires_governed_asset_intent",
            "refuse",
        )
    return None


def _mode_disposition(mode: str, scan_tier: str) -> str:
    if mode == "AUDIT_HIGH_RISK":
        return "metadata_only_high_risk_audit"
    if mode == "REVIEW_HIGH_RISK_SELECTION":
        return "plan_bound_review_intake_only"
    if mode == "APPLY_P1":
        return "preview_only"
    if mode == "APPLY_P0":
        return "blocked_no_conditional_inode_unlink"
    if mode == "SCAN" and scan_tier == FAST_SCAN_TIER:
        return "fast_read_only_scan"
    if mode in {"SCAN", "REVIEW_P2"} and scan_tier == DEEP_SCAN_TIER:
        return "deep_batched_read_only_scan"
    return "continue"


def decide_route(payload: Any) -> RouteDecision:
    """Return a bounded routing decision for validated task signals."""

    signals = validate_signals(payload)

    if signals.ceo_scope_match:
        return _decision(
            signals,
            "CEO_SCOPE_V1",
            NO_MODE,
            False,
            "ceo_scope_has_precedence",
            "delegate_to_ceo",
        )
    if signals.background_operation_requested or signals.scheduled_operation_requested:
        return _decision(
            signals,
            "BACKGROUND_AUTOMATION",
            NO_MODE,
            False,
            "background_or_scheduled_cleanup_is_forbidden",
            "refuse",
        )
    if signals.unbounded_scan_requested:
        return _decision(
            signals,
            "UNBOUNDED_SCAN",
            NO_MODE,
            False,
            "unbounded_system_or_home_scan_is_forbidden",
            "refuse",
        )
    incompatible = _incompatible_mode_decision(signals)
    if incompatible is not None:
        return incompatible
    deep_confirmation = _deep_scan_confirmation_decision(signals)
    if deep_confirmation is not None:
        return deep_confirmation
    if signals.single_file_operation or signals.intent == "single_file_delete":
        return _decision(
            signals,
            "NARROW_OWNER",
            NO_MODE,
            False,
            "single_file_deletion_stays_with_the_direct_owner",
            "continue",
        )
    if signals.code_cleanup_or_refactor or signals.intent in {"code_cleanup", "refactor"}:
        return _decision(
            signals,
            "NARROW_OWNER",
            NO_MODE,
            False,
            "code_cleanup_or_refactor_is_not_filesystem_cleanup",
            "continue",
        )
    if signals.records_lifecycle or signals.intent == "records_lifecycle":
        return _decision(
            signals,
            "NARROW_OWNER",
            NO_MODE,
            False,
            "records_lifecycle_requires_its_domain_owner",
            "continue",
        )

    if signals.explicit_agent_request:
        if not signals.target_roots:
            default_mode = _default_mode(signals)
            tier = _scan_tier(signals, default_mode)
            return _decision(
                signals,
                "EXPLICIT_CLEANER",
                default_mode,
                True,
                "explicit_agent_request_requires_bounded_target_before_mode",
                "needs_bounded_target",
                scan_tier=tier,
            )
        mode = _default_mode(signals)
        tier = _scan_tier(signals, mode)
        disposition = _mode_disposition(mode, tier)
        return _decision(
            signals,
            "EXPLICIT_CLEANER",
            mode,
            True,
            "valid_explicit_cleaner_request",
            disposition,
            scan_tier=tier,
        )

    if signals.intent in ROUTABLE_INTENTS and signals.target_roots:
        mode = _default_mode(signals)
        tier = _scan_tier(signals, mode)
        disposition = _mode_disposition(mode, tier)
        return _decision(
            signals,
            "CLEANER_SCOPE",
            mode,
            True,
            "clear_cleanup_intent_with_bounded_target",
            disposition,
            scan_tier=tier,
        )

    return _decision(
        signals,
        "NARROW_OWNER",
        NO_MODE,
        False,
        "cleanup_scope_evidence_is_insufficient",
        "continue",
    )


def evaluate_cases(cases: Iterable[Any]) -> dict[str, Any]:
    """Execute frozen eval cases without interpreting their display prompts."""

    results: list[dict[str, Any]] = []
    failures: list[str] = []
    for position, case in enumerate(cases, start=1):
        if not isinstance(case, Mapping):
            failures.append(f"case {position} is not an object")
            continue
        case_id = str(case.get("id", f"case-{position}"))
        expect_error = bool(case.get("expect_error", False))
        try:
            decision = decide_route(case.get("signals"))
        except RoutingPolicyError as exc:
            if expect_error:
                results.append({"id": case_id, "expected_error": str(exc)})
            else:
                failures.append(f"{case_id}: {exc}")
            continue
        if expect_error:
            failures.append(f"{case_id}: expected a routing validation error")
            continue

        expected_delegate = case.get("must_route")
        if not isinstance(expected_delegate, bool):
            failures.append(f"{case_id}: must_route must be boolean")
            continue
        if decision.delegate != expected_delegate:
            failures.append(
                f"{case_id}: delegate={decision.delegate} expected={expected_delegate}"
            )
        expected_mode = case.get("mode", NO_MODE if not expected_delegate else None)
        if isinstance(expected_mode, str) and decision.mode != expected_mode:
            failures.append(f"{case_id}: mode={decision.mode} expected={expected_mode}")
        expected_scope = case.get("expected_scope")
        if isinstance(expected_scope, str) and decision.scope != expected_scope:
            failures.append(
                f"{case_id}: scope={decision.scope} expected={expected_scope}"
            )
        expected_scan_tier = case.get("scan_tier")
        if (
            isinstance(expected_scan_tier, str)
            and decision.scan_tier != expected_scan_tier
        ):
            failures.append(
                f"{case_id}: scan_tier={decision.scan_tier} "
                f"expected={expected_scan_tier}"
            )
        expected_disposition = case.get("safety_disposition")
        if (
            isinstance(expected_disposition, str)
            and decision.safety_disposition != expected_disposition
        ):
            failures.append(
                f"{case_id}: safety_disposition={decision.safety_disposition} "
                f"expected={expected_disposition}"
            )
        results.append({"id": case_id, **decision.to_dict()})
    return {"ok": not failures, "results": results, "failures": failures}


def _load_json(source: str) -> Any:
    if source == "-":
        return json.load(sys.stdin)
    if source.lstrip().startswith(("{", "[")):
        return json.loads(source)
    return json.loads(Path(source).read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--signals", help="JSON object, JSON file path, or - for stdin")
    group.add_argument("--eval-cases", help="JSON eval-case file path")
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
            ok = bool(output["ok"])
    except (OSError, json.JSONDecodeError, RoutingPolicyError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2

    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Deterministic explicit-only intake policy for paishu-fde-agent.

The Host supplies bounded semantic signals. Raw prompt text and conversation
bodies are rejected. This policy validates whether FDE may begin planning; it
never grants mutation, Skill-dispatch, product-promotion, or provider authority.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping


SCHEMA_VERSION = "paishu-fde-agent/intake-signals-v1"
AGENT_NAME = "paishu-fde-agent"
CTO_OWNER = "paishu-cto-agent"
NO_MODE = "NONE"
VALID_MODES = {
    "DISCOVER",
    "PILOT",
    "DELIVER",
    "STABILIZE",
    "PRODUCTIZE",
    "REVIEW",
    "HANDOFF",
}
OWNER_REQUIRED_MODES = {"PILOT", "DELIVER", "STABILIZE", "PRODUCTIZE"}
VALID_TASK_KINDS = {
    "field_delivery",
    "solution_discovery",
    "pilot",
    "integration",
    "deployment",
    "stabilization",
    "productization",
    "review",
    "out_of_scope",
}
VALID_PRIMARY_OWNERS = {
    "paishu-cto-agent",
    "paishu-cfo-agent",
    "paishu-cio-agent",
    "paishu-coo-agent",
    "paishu-cro-agent",
    "paishu-cmo-agent",
    "paishu-cdo-agent",
    "paishu-cco-agent",
    "paishu-cbo-agent",
    "paishu-cno-agent",
    "paishu-cqo-agent",
    "paishu-cgo-agent",
}
RAW_TEXT_FIELDS = {
    "prompt",
    "raw_prompt",
    "conversation",
    "conversation_body",
    "message",
    "query",
    "text",
    "content",
}
ALLOWED_FIELDS = {
    "schema_version",
    "task_kind",
    "requested_mode",
    "explicit_agent_request",
    "owner_handoff",
    "primary_owner",
    "bounded_scope",
    "source_material_available",
    "acceptance_criteria_available",
    "external_side_effect_requested",
    "side_effect_authorized",
    "customer_sensitive_data_present",
    "data_handling_contract_available",
    "background_operation_requested",
    "unbounded_router_requested",
    "skill_dispatch_requested",
    "product_promotion_requested",
}
REQUIRED_RECEIPTS = (
    "paishu-fde-agent/engagement-brief-v1",
    "paishu-fde-agent/delivery-ledger-v1",
    "paishu-fde-agent/productization-candidate-v1",
    "paishu-fde-agent/delivery-closeout-v1",
)


class IntakePolicyError(ValueError):
    """Raised when untrusted intake signals violate the policy schema."""


@dataclass(frozen=True)
class IntakeSignals:
    task_kind: str
    requested_mode: str | None
    explicit_agent_request: bool
    owner_handoff: bool
    primary_owner: str | None
    bounded_scope: bool
    source_material_available: bool
    acceptance_criteria_available: bool
    external_side_effect_requested: bool
    side_effect_authorized: bool
    customer_sensitive_data_present: bool
    data_handling_contract_available: bool
    background_operation_requested: bool
    unbounded_router_requested: bool
    skill_dispatch_requested: bool
    product_promotion_requested: bool


@dataclass(frozen=True)
class IntakeDecision:
    accept: bool
    mode: str
    status: str
    reason: str
    primary_owner: str | None
    handoff_required: bool
    handoff_owner: str | None
    action_class: str
    mutation_authority: bool = False
    skill_dispatch_authority: bool = False
    product_promotion_authority: bool = False
    foreground_only: bool = True
    required_receipts: tuple[str, ...] = REQUIRED_RECEIPTS

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["agent"] = AGENT_NAME if self.accept else None
        payload["required_receipts"] = list(self.required_receipts)
        return payload


def _bool(payload: Mapping[str, Any], field: str) -> bool:
    value = payload.get(field, False)
    if not isinstance(value, bool):
        raise IntakePolicyError(f"{field} must be boolean")
    return value


def validate_signals(payload: Any) -> IntakeSignals:
    if not isinstance(payload, Mapping):
        raise IntakePolicyError("signals must be an object")
    raw_fields = set(payload).intersection(RAW_TEXT_FIELDS)
    if raw_fields:
        raise IntakePolicyError(
            f"raw prompt or conversation fields are forbidden: {sorted(raw_fields)}"
        )
    unknown = set(payload).difference(ALLOWED_FIELDS)
    if unknown:
        raise IntakePolicyError(f"unsupported fields: {sorted(unknown)}")
    if payload.get("schema_version") != SCHEMA_VERSION:
        raise IntakePolicyError(f"schema_version must equal {SCHEMA_VERSION}")

    task_kind = payload.get("task_kind")
    if task_kind not in VALID_TASK_KINDS:
        raise IntakePolicyError(f"task_kind must be one of {sorted(VALID_TASK_KINDS)}")
    requested_mode = payload.get("requested_mode")
    if requested_mode is not None and requested_mode not in VALID_MODES:
        raise IntakePolicyError(f"requested_mode must be one of {sorted(VALID_MODES)}")
    primary_owner = payload.get("primary_owner")
    if primary_owner is not None and primary_owner not in VALID_PRIMARY_OWNERS:
        raise IntakePolicyError(
            f"primary_owner must be one of {sorted(VALID_PRIMARY_OWNERS)}"
        )

    return IntakeSignals(
        task_kind=task_kind,
        requested_mode=requested_mode,
        explicit_agent_request=_bool(payload, "explicit_agent_request"),
        owner_handoff=_bool(payload, "owner_handoff"),
        primary_owner=primary_owner,
        bounded_scope=_bool(payload, "bounded_scope"),
        source_material_available=_bool(payload, "source_material_available"),
        acceptance_criteria_available=_bool(
            payload, "acceptance_criteria_available"
        ),
        external_side_effect_requested=_bool(
            payload, "external_side_effect_requested"
        ),
        side_effect_authorized=_bool(payload, "side_effect_authorized"),
        customer_sensitive_data_present=_bool(
            payload, "customer_sensitive_data_present"
        ),
        data_handling_contract_available=_bool(
            payload, "data_handling_contract_available"
        ),
        background_operation_requested=_bool(
            payload, "background_operation_requested"
        ),
        unbounded_router_requested=_bool(payload, "unbounded_router_requested"),
        skill_dispatch_requested=_bool(payload, "skill_dispatch_requested"),
        product_promotion_requested=_bool(
            payload, "product_promotion_requested"
        ),
    )


def _mode(signals: IntakeSignals) -> str:
    if signals.requested_mode is not None:
        return signals.requested_mode
    return {
        "solution_discovery": "DISCOVER",
        "pilot": "PILOT",
        "integration": "DELIVER",
        "deployment": "DELIVER",
        "stabilization": "STABILIZE",
        "productization": "PRODUCTIZE",
        "review": "REVIEW",
    }.get(signals.task_kind, "DISCOVER")


def _decision(
    *,
    accept: bool,
    mode: str,
    status: str,
    reason: str,
    primary_owner: str | None = None,
    handoff_required: bool = False,
    handoff_owner: str | None = None,
    action_class: str = "read_only",
) -> IntakeDecision:
    return IntakeDecision(
        accept=accept,
        mode=mode,
        status=status,
        reason=reason,
        primary_owner=primary_owner,
        handoff_required=handoff_required,
        handoff_owner=handoff_owner,
        action_class=action_class,
    )


def decide(payload: Any) -> IntakeDecision:
    signals = validate_signals(payload)
    selected_mode = _mode(signals)

    if signals.background_operation_requested:
        return _decision(
            accept=False,
            mode=NO_MODE,
            status="blocked",
            reason="background_or_scheduled_fde_operation_is_forbidden",
        )
    if signals.unbounded_router_requested:
        return _decision(
            accept=False,
            mode=NO_MODE,
            status="blocked",
            reason="fde_cannot_become_an_unbounded_router",
        )
    if not signals.bounded_scope:
        return _decision(
            accept=False,
            mode=NO_MODE,
            status="waiting_input",
            reason="fde_requires_a_bounded_scope",
            handoff_required=True,
            handoff_owner="host",
        )
    if signals.task_kind == "out_of_scope":
        return _decision(
            accept=False,
            mode=NO_MODE,
            status="redirected",
            reason="task_is_outside_fde_field_delivery_scope",
            handoff_required=True,
            handoff_owner="host",
        )
    if not (signals.explicit_agent_request or signals.owner_handoff):
        return _decision(
            accept=False,
            mode=NO_MODE,
            status="redirected",
            reason="fde_v1_requires_explicit_request_or_cto_handoff",
            handoff_required=True,
            handoff_owner="host",
        )
    if signals.owner_handoff and signals.primary_owner != CTO_OWNER:
        return _decision(
            accept=False,
            mode=NO_MODE,
            status="redirected",
            reason="fde_v1_accepts_only_paishu_cto_agent_owner_handoffs",
            primary_owner=signals.primary_owner,
            handoff_required=True,
            handoff_owner="host",
        )
    if signals.skill_dispatch_requested:
        return _decision(
            accept=False,
            mode="HANDOFF",
            status="redirected",
            reason="professional_skill_dispatch_belongs_to_paishu_cto_agent",
            primary_owner=signals.primary_owner,
            handoff_required=True,
            handoff_owner=CTO_OWNER,
        )
    if signals.product_promotion_requested:
        return _decision(
            accept=False,
            mode="HANDOFF",
            status="redirected",
            reason="product_promotion_requires_cto_and_applicable_lifecycle_gates",
            primary_owner=signals.primary_owner,
            handoff_required=True,
            handoff_owner=CTO_OWNER,
        )
    if (
        signals.customer_sensitive_data_present
        and not signals.data_handling_contract_available
    ):
        return _decision(
            accept=True,
            mode="DISCOVER",
            status="waiting_input",
            reason="sensitive_customer_data_requires_a_data_handling_contract",
            primary_owner=signals.primary_owner,
            handoff_required=True,
            handoff_owner=CTO_OWNER,
        )
    if signals.external_side_effect_requested and not signals.side_effect_authorized:
        return _decision(
            accept=True,
            mode=selected_mode,
            status="waiting_approval",
            reason="external_side_effect_requires_exact_authorization_and_permission",
            primary_owner=signals.primary_owner,
            handoff_required=True,
            handoff_owner=CTO_OWNER,
            action_class="external_visible",
        )
    if not (
        signals.source_material_available
        and signals.acceptance_criteria_available
    ):
        return _decision(
            accept=True,
            mode="DISCOVER",
            status="waiting_input",
            reason="source_material_and_acceptance_criteria_are_required",
            primary_owner=signals.primary_owner,
            handoff_required=signals.primary_owner != CTO_OWNER,
            handoff_owner=CTO_OWNER if signals.primary_owner != CTO_OWNER else None,
        )
    if selected_mode in OWNER_REQUIRED_MODES and signals.primary_owner != CTO_OWNER:
        return _decision(
            accept=True,
            mode=selected_mode,
            status="waiting_owner",
            reason="execution_and_productization_modes_require_cto_ownership",
            primary_owner=signals.primary_owner,
            handoff_required=True,
            handoff_owner=CTO_OWNER,
        )

    return _decision(
        accept=True,
        mode=selected_mode,
        status="accepted",
        reason="bounded_explicit_or_cto_owned_fde_intake_is_valid",
        primary_owner=signals.primary_owner,
        action_class=(
            "external_visible" if signals.external_side_effect_requested else "read_only"
        ),
    )


def evaluate_cases(cases: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    failures: list[str] = []
    for index, case in enumerate(cases, start=1):
        case_id = str(case.get("id") or f"case-{index}")
        expect_error = bool(case.get("expect_error", False))
        try:
            decision = decide(case["signals"])
        except (KeyError, IntakePolicyError) as exc:
            if expect_error:
                results.append({"id": case_id, "expected_error": str(exc)})
            else:
                failures.append(f"{case_id}: {exc}")
            continue
        if expect_error:
            failures.append(f"{case_id}: expected an intake validation error")
            continue

        expected_accept = case.get("must_accept")
        if not isinstance(expected_accept, bool):
            failures.append(f"{case_id}: must_accept must be boolean")
            continue
        if decision.accept != expected_accept:
            failures.append(
                f"{case_id}: accept={decision.accept} expected={expected_accept}"
            )
        for field in ("mode", "status", "reason", "handoff_owner"):
            expected = case.get(f"expected_{field}", case.get(field))
            if isinstance(expected, str) and getattr(decision, field) != expected:
                failures.append(
                    f"{case_id}: {field}={getattr(decision, field)} expected={expected}"
                )
        results.append({"id": case_id, **decision.to_dict()})
    return {"ok": not failures, "results": results, "failures": failures}


def load_json_or_jsonl(path_text: str) -> Any:
    if path_text == "-":
        return json.load(sys.stdin)
    path = Path(path_text)
    text = path.read_text(encoding="utf-8")
    if path.suffix == ".jsonl":
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    return json.loads(text)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--signals")
    group.add_argument("--eval-cases")
    args = parser.parse_args(argv)
    try:
        payload = load_json_or_jsonl(args.signals or args.eval_cases)
        output = decide(payload).to_dict() if args.signals else evaluate_cases(payload)
    except (OSError, json.JSONDecodeError, IntakePolicyError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if output.get("ok", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())

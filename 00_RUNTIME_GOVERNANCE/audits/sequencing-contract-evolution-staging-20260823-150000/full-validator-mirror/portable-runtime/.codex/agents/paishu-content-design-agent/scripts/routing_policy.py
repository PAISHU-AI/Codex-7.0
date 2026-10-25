#!/usr/bin/env python3
"""Deterministic routing policy for paishu-content-design-agent."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable, Mapping


SCHEMA_VERSION = "paishu-content-design-agent/routing-signals-v1"
AGENT_NAME = "paishu-content-design-agent"
VALID_MODES = {"PLAN", "PRODUCE", "TRANSFORM", "REVIEW", "REPAIR"}
NO_MODE = "NONE"
VALID_TASK_KINDS = {
    "content_package",
    "single_content",
    "still_image_only",
    "software_ui",
    "runtime_governance",
    "cleanup",
    "translation_simple",
    "data_analysis",
    "remote_publish",
    "code_task",
    "out_of_scope",
}
VALID_CARRIERS = {"markdown", "text", "html", "web_deck", "pdf", "pptx", "docx", "xlsx", "still_image"}
ALLOWED_FIELDS = {
    "schema_version",
    "task_kind",
    "requested_mode",
    "content_asset",
    "final_or_near_final",
    "carriers",
    "cross_owner_package",
    "includes_still_image",
    "includes_office_file",
    "source_material_available",
    "asks_direct_image_generation",
    "asks_runtime_governance",
    "asks_cleanup",
    "asks_remote_provider",
    "asks_code_change",
}


class RoutingPolicyError(ValueError):
    """Raised when signals do not satisfy the routing schema."""


@dataclass(frozen=True)
class TaskSignals:
    task_kind: str
    requested_mode: str | None
    content_asset: bool
    final_or_near_final: bool
    carriers: frozenset[str]
    cross_owner_package: bool
    includes_still_image: bool
    includes_office_file: bool
    source_material_available: bool
    asks_direct_image_generation: bool
    asks_runtime_governance: bool
    asks_cleanup: bool
    asks_remote_provider: bool
    asks_code_change: bool


@dataclass(frozen=True)
class RouteDecision:
    accept: bool
    mode: str
    status: str
    reason: str
    primary_owner: str
    final_owner: str | None
    knowledge_gate_required: bool
    handoff_required: bool
    handoff_owner: str | None

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["agent"] = AGENT_NAME if self.accept else None
        return payload


def _bool(payload: Mapping[str, Any], field: str) -> bool:
    value = payload.get(field, False)
    if not isinstance(value, bool):
        raise RoutingPolicyError(f"{field} must be boolean")
    return value


def _carriers(payload: Mapping[str, Any]) -> frozenset[str]:
    value = payload.get("carriers", [])
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise RoutingPolicyError("carriers must be a list of strings")
    if len(value) != len(set(value)):
        raise RoutingPolicyError("carriers must not contain duplicates")
    unknown = set(value).difference(VALID_CARRIERS)
    if unknown:
        raise RoutingPolicyError(f"carriers contain unsupported values: {sorted(unknown)}")
    return frozenset(value)


def validate_signals(payload: Any) -> TaskSignals:
    if not isinstance(payload, Mapping):
        raise RoutingPolicyError("signals must be an object")
    unknown = set(payload).difference(ALLOWED_FIELDS)
    if unknown:
        raise RoutingPolicyError(f"unsupported fields: {sorted(unknown)}")
    if payload.get("schema_version") != SCHEMA_VERSION:
        raise RoutingPolicyError(f"schema_version must equal {SCHEMA_VERSION}")
    task_kind = payload.get("task_kind")
    if task_kind not in VALID_TASK_KINDS:
        raise RoutingPolicyError(f"task_kind must be one of {sorted(VALID_TASK_KINDS)}")
    requested_mode = payload.get("requested_mode")
    if requested_mode is not None and requested_mode not in VALID_MODES:
        raise RoutingPolicyError(f"requested_mode must be one of {sorted(VALID_MODES)}")
    return TaskSignals(
        task_kind=task_kind,
        requested_mode=requested_mode,
        content_asset=_bool(payload, "content_asset"),
        final_or_near_final=_bool(payload, "final_or_near_final"),
        carriers=_carriers(payload),
        cross_owner_package=_bool(payload, "cross_owner_package"),
        includes_still_image=_bool(payload, "includes_still_image"),
        includes_office_file=_bool(payload, "includes_office_file"),
        source_material_available=_bool(payload, "source_material_available"),
        asks_direct_image_generation=_bool(payload, "asks_direct_image_generation"),
        asks_runtime_governance=_bool(payload, "asks_runtime_governance"),
        asks_cleanup=_bool(payload, "asks_cleanup"),
        asks_remote_provider=_bool(payload, "asks_remote_provider"),
        asks_code_change=_bool(payload, "asks_code_change"),
    )


def _redirect(reason: str, owner: str) -> RouteDecision:
    return RouteDecision(False, NO_MODE, "redirect", reason, owner, owner, False, True, owner)


def decide(payload: Any) -> RouteDecision:
    signals = validate_signals(payload)
    if signals.asks_runtime_governance or signals.task_kind == "runtime_governance":
        return _redirect("runtime_governance_belongs_to_paishu_ceo_agent", "paishu-ceo-agent")
    if signals.asks_cleanup or signals.task_kind == "cleanup":
        return _redirect("cleanup_belongs_to_paishu_cleaner_agent", "paishu-cleaner-agent")
    if signals.asks_remote_provider or signals.task_kind == "remote_publish":
        return _redirect("remote_provider_actions_belong_to_provider_owner", "provider_owner")
    if signals.asks_code_change or signals.task_kind in {"software_ui", "code_task"}:
        return _redirect("software_or_code_work_belongs_to_software_owner", "software_owner")
    if signals.task_kind == "still_image_only" and signals.asks_direct_image_generation:
        return _redirect("pure_still_image_generation_belongs_to_multimedia_owner", "multimedia_owner")
    if not signals.content_asset and signals.task_kind not in {"content_package", "single_content"}:
        return _redirect("no_content_asset_signal", "host")

    knowledge_required = signals.final_or_near_final
    if knowledge_required and not signals.source_material_available:
        return RouteDecision(
            True,
            "PLAN",
            "waiting_input",
            "final_content_requires_source_or_local_knowledge",
            AGENT_NAME,
            "content_owner",
            True,
            False,
            None,
        )

    handoff_owner = None
    handoff_required = False
    if signals.includes_still_image:
        handoff_owner = "multimedia_owner"
        handoff_required = True
    elif signals.includes_office_file or signals.carriers.intersection({"html", "web_deck", "pdf", "pptx", "docx", "xlsx"}):
        handoff_owner = "office_owner"
        handoff_required = True
    elif signals.cross_owner_package:
        handoff_owner = "host"
        handoff_required = True

    final_owner = handoff_owner or "content_owner"
    mode = signals.requested_mode or ("PRODUCE" if signals.final_or_near_final else "PLAN")
    return RouteDecision(
        True,
        mode,
        "accepted",
        "content_asset_package_requires_content_design_control_plane",
        AGENT_NAME,
        final_owner,
        knowledge_required,
        handoff_required,
        handoff_owner,
    )


def evaluate_cases(cases: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    failures: list[str] = []
    for index, case in enumerate(cases, start=1):
        case_id = str(case.get("id") or f"case-{index}")
        try:
            decision = decide(case["signals"])
        except (KeyError, RoutingPolicyError) as exc:
            failures.append(f"{case_id}: {exc}")
            continue
        expected_accept = case.get("must_accept")
        if not isinstance(expected_accept, bool):
            failures.append(f"{case_id}: must_accept must be boolean")
            continue
        if decision.accept != expected_accept:
            failures.append(f"{case_id}: accept={decision.accept} expected={expected_accept}")
        expected_mode = case.get("mode")
        if isinstance(expected_mode, str) and decision.mode != expected_mode:
            failures.append(f"{case_id}: mode={decision.mode} expected={expected_mode}")
        expected_status = case.get("expected_status")
        if isinstance(expected_status, str) and decision.status != expected_status:
            failures.append(f"{case_id}: status={decision.status} expected={expected_status}")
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
    except (OSError, json.JSONDecodeError, RoutingPolicyError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if output.get("ok", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())

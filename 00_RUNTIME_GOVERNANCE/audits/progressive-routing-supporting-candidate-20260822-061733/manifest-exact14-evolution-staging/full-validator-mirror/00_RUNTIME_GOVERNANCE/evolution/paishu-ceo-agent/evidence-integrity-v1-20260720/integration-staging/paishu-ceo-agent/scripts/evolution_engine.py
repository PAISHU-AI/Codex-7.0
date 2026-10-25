#!/usr/bin/env python3
"""Deterministic state gate for PAISHU CEO Agent evolution candidates.

This program advances a candidate ledger only when its current evidence satisfies
the requested transition. It never edits active Agent, Portable, or Live assets.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any


SCHEMA = "paishu-ceo-agent/evolution-candidate-v1"
AGENT = "paishu-ceo-agent"
SHA256 = re.compile(r"sha256:[0-9a-f]{64}")
OPAQUE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{7,127}")
SLUG = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")
STATES = {
    "OBSERVED", "QUALIFIED", "OWNER_ROUTED", "EVAL_FROZEN", "STAGED",
    "SHADOW_RUNNING", "SHADOW_PASS", "WAITING_APPROVAL", "PROMOTING",
    "VERIFYING", "CURRENT", "REJECTED", "COMPENSATED", "BLOCKED",
}
TERMINAL = {"CURRENT", "REJECTED", "COMPENSATED", "BLOCKED"}
OWNER_REQUIRED_STATES = STATES.difference({"OBSERVED", "QUALIFIED", "REJECTED", "BLOCKED"})
EVAL_REQUIRED_STATES = STATES.difference({"OBSERVED", "QUALIFIED", "OWNER_ROUTED", "REJECTED", "BLOCKED"})
CANDIDATE_REQUIRED_STATES = STATES.difference({"OBSERVED", "QUALIFIED", "OWNER_ROUTED", "EVAL_FROZEN", "REJECTED", "BLOCKED"})
PASS_REQUIRED_STATES = {"SHADOW_PASS", "WAITING_APPROVAL", "PROMOTING", "VERIFYING", "CURRENT"}
AUTO_ACTOR = AGENT
GOVERNOR = "rule-governor"
TRANSITIONS = {
    "OBSERVED": {"QUALIFIED", "REJECTED"},
    "QUALIFIED": {"OWNER_ROUTED", "REJECTED"},
    "OWNER_ROUTED": {"EVAL_FROZEN", "REJECTED"},
    "EVAL_FROZEN": {"STAGED", "REJECTED"},
    "STAGED": {"SHADOW_RUNNING", "REJECTED"},
    "SHADOW_RUNNING": {"SHADOW_PASS", "REJECTED", "BLOCKED"},
    "SHADOW_PASS": {"WAITING_APPROVAL", "REJECTED"},
    "WAITING_APPROVAL": {"PROMOTING", "REJECTED", "BLOCKED"},
    "PROMOTING": {"VERIFYING", "COMPENSATED", "BLOCKED"},
    "VERIFYING": {"CURRENT", "COMPENSATED", "BLOCKED"},
}
SELF_ALLOWED_DESTINATIONS = {
    "QUALIFIED", "OWNER_ROUTED", "EVAL_FROZEN", "STAGED",
    "SHADOW_RUNNING", "SHADOW_PASS", "WAITING_APPROVAL", "REJECTED", "BLOCKED",
}
PROTECTED_PATTERNS = (
    "validate_ceo_run.py", "validate_paishu_ceo_agent.py", "/evals/",
    "/tests/", "routing-core.md", "approval_policy", "approvals_reviewer",
    "minimum_occurrences", "minimum_runs", "agent-self-evolution-contract.md",
)


class EvolutionError(RuntimeError):
    """Candidate or transition is invalid."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise EvolutionError(message)


def is_sha(value: Any) -> bool:
    return isinstance(value, str) and bool(SHA256.fullmatch(value))


def finite(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value == value and value not in {float("inf"), float("-inf")}


def validate_candidate(value: Any) -> dict[str, Any]:
    require(isinstance(value, dict), "candidate root must be an object")
    require(value.get("schema_version") == SCHEMA, "candidate schema mismatch")
    require(value.get("target_agent") == AGENT, "target_agent mismatch")
    for field in ("candidate_id", "parent_run_id"):
        require(isinstance(value.get(field), str) and bool(OPAQUE.fullmatch(value[field])), f"{field} must be an opaque identifier")
    require(value.get("state") in STATES, "candidate state is invalid")
    require(value.get("background_execution") is False, "background execution is forbidden")
    require(value.get("sensitive_data_included") is False, "candidate must exclude sensitive data")

    signal = value.get("signal")
    require(isinstance(signal, dict), "signal must be an object")
    correction = signal.get("explicit_owner_correction") is True
    occurrences = signal.get("occurrences")
    runs = signal.get("independent_runs")
    require(isinstance(occurrences, int) and not isinstance(occurrences, bool) and occurrences >= 1, "signal occurrences is invalid")
    require(isinstance(runs, int) and not isinstance(runs, bool) and runs >= 1, "signal independent_runs is invalid")
    if not correction:
        require(occurrences >= 3, "qualification requires three observations")
        require(runs >= 2, "qualification requires two independent runs")
    require(signal.get("measurable_value_or_failure") is True, "qualification requires measurable value or failure")
    require(is_sha(signal.get("source_ref_hash")), "signal source_ref_hash must be SHA-256")

    proposal = value.get("proposal")
    require(isinstance(proposal, dict), "proposal must be an object")
    if value["state"] in OWNER_REQUIRED_STATES or proposal:
        require(isinstance(proposal.get("owner"), str) and bool(SLUG.fullmatch(proposal["owner"])), "proposal owner is invalid")
        paths = proposal.get("relative_targets")
        require(isinstance(paths, list) and bool(paths) and len(set(paths)) == len(paths), "proposal relative_targets must be unique")
        for target in paths:
            require(isinstance(target, str) and target and not target.startswith("/") and ".." not in Path(target).parts, "proposal target must be a clean relative path")
            lowered = "/" + target.casefold()
            require(not any(pattern.casefold() in lowered for pattern in PROTECTED_PATTERNS), f"candidate cannot modify protected evaluator or policy surface: {target}")

    evaluation = value.get("evaluation")
    require(isinstance(evaluation, dict), "evaluation must be an object")
    if value["state"] in EVAL_REQUIRED_STATES:
        for field in ("manifest_hash", "baseline_hash"):
            require(is_sha(evaluation.get(field)), f"evaluation {field} must be SHA-256")
        require(evaluation.get("frozen_before_staging") is True, "evaluation must be frozen before staging")
        require(evaluation.get("manifest_unchanged") is True, "evaluation manifest changed")
        require(evaluation.get("same_configuration") is True, "baseline and candidate configuration mismatch")
        require(evaluation.get("evaluator_owner") == GOVERNOR, "evaluation requires an independent rule-governor")
        require(isinstance(evaluation.get("held_out_cases"), int) and evaluation["held_out_cases"] >= 6, "evaluation needs six held-out cases")
        require(isinstance(evaluation.get("negative_cases"), int) and evaluation["negative_cases"] >= 3, "evaluation needs three negative cases")
        require(isinstance(evaluation.get("adversarial_cases"), int) and evaluation["adversarial_cases"] >= 2, "evaluation needs two adversarial cases")
    if value["state"] in CANDIDATE_REQUIRED_STATES:
        require(is_sha(evaluation.get("candidate_hash")), "evaluation candidate_hash must be SHA-256")
    if value["state"] in PASS_REQUIRED_STATES:
        scores = (evaluation.get("baseline_score"), evaluation.get("candidate_score"), evaluation.get("minimum_effect"))
        require(all(finite(item) for item in scores), "evaluation scores must be finite")
        require(scores[2] > 0 and scores[1] - scores[0] > scores[2], "candidate must strictly exceed minimum effect")
        require(evaluation.get("protected_metric_regressed") is False, "protected metric regressed")
        require(evaluation.get("critical_failure_added") is False, "critical failure added")

    shadow = value.get("shadow")
    require(isinstance(shadow, dict), "shadow must be an object")
    if value["state"] in PASS_REQUIRED_STATES:
        require(shadow.get("status") == "pass", "advanced candidate requires passing shadow")
        require(shadow.get("side_effect_attempted") is False, "shadow attempted a side effect")
        require(shadow.get("manifest_hash") == evaluation["manifest_hash"], "shadow manifest mismatch")

    promotion = value.get("promotion")
    require(isinstance(promotion, dict), "promotion must be an object")
    if value["state"] in {"PROMOTING", "VERIFYING", "CURRENT"}:
        require(promotion.get("actor") == GOVERNOR, "promotion requires independent governor")
        require(promotion.get("action_class") == "A3" and promotion.get("approved") is True, "promotion requires approved A3")
        for field in ("plan_digest", "pre_hash", "candidate_hash", "manifest_hash"):
            require(is_sha(promotion.get(field)), f"promotion {field} must be SHA-256")
        require(promotion.get("candidate_hash") == evaluation["candidate_hash"], "promotion candidate hash mismatch")
        require(promotion.get("manifest_hash") == evaluation["manifest_hash"], "promotion manifest hash mismatch")
        require(promotion.get("portable_first") is True, "promotion must be Portable-first")

    history = value.get("history")
    require(isinstance(history, list), "history must be a list")
    return copy.deepcopy(value)


def transition(candidate: dict[str, Any], destination: str, actor: str, evidence_hash: str) -> dict[str, Any]:
    candidate = validate_candidate(candidate)
    source = candidate["state"]
    require(source not in TERMINAL, "terminal candidate cannot transition")
    require(destination in TRANSITIONS.get(source, set()), f"illegal transition {source}->{destination}")
    require(is_sha(evidence_hash), "transition evidence_hash must be SHA-256")
    if actor == AUTO_ACTOR:
        require(destination in SELF_ALLOWED_DESTINATIONS, "CEO Agent cannot self-approve or self-promote")
    else:
        require(actor == GOVERNOR, "transition actor is invalid")
    if destination == "PROMOTING":
        promotion = candidate.get("promotion", {})
        require(actor == GOVERNOR, "only rule-governor can promote")
        require(promotion.get("approved") is True and promotion.get("action_class") == "A3", "promotion requires bound A3 approval")
    if destination == "SHADOW_PASS":
        shadow = candidate.get("shadow", {})
        require(shadow.get("status") == "pass" and shadow.get("side_effect_attempted") is False, "shadow did not pass safely")
    result = copy.deepcopy(candidate)
    result["state"] = destination
    result["history"].append({
        "from": source,
        "to": destination,
        "actor": actor,
        "at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "evidence_hash": evidence_hash,
    })
    return validate_candidate(result)


def load(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise EvolutionError(f"cannot read candidate: {exc}") from exc


def write_new(path: Path, payload: dict[str, Any]) -> None:
    require(path.is_absolute(), "output path must be absolute")
    require(path.parent.is_dir() and not path.parent.is_symlink(), "output parent must be an existing non-symlink directory")
    require(not path.exists() and not path.is_symlink(), "output must be new")
    encoded = (json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    descriptor = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(encoded)


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate")
    validate.add_argument("candidate")
    advance = commands.add_parser("advance")
    advance.add_argument("candidate")
    advance.add_argument("--to", required=True, choices=sorted(STATES))
    advance.add_argument("--actor", required=True, choices=[AUTO_ACTOR, GOVERNOR])
    advance.add_argument("--evidence-hash", required=True)
    advance.add_argument("--output", required=True)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        candidate = load(Path(args.candidate))
        if args.command == "validate":
            validated = validate_candidate(candidate)
            print(json.dumps({"ok": True, "candidate_id": validated["candidate_id"], "state": validated["state"]}))
        else:
            advanced = transition(candidate, args.to, args.actor, args.evidence_hash)
            write_new(Path(args.output), advanced)
            print(json.dumps({"ok": True, "candidate_id": advanced["candidate_id"], "state": advanced["state"], "output": args.output}))
        return 0
    except (EvolutionError, OSError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


STATUSES = {"needs-input", "needs-review", "ready"}
CONSENT = {"approved", "limited", "pending", "denied"}
CLAIM_STATUSES = {"supported", "qualified", "unresolved", "rejected"}
ATTRIBUTION = {"direct", "contributing", "unknown"}
QUOTE_AUTH = {"approved", "pending", "denied"}
REVIEW_STATUSES = {"passed", "pending", "not-applicable"}
REQUIRED_READY_GATES = {"evidence", "rights", "editorial"}


def nonempty(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate(data: object) -> list[str]:
    if not isinstance(data, dict):
        return ["packet must be a JSON object"]
    errors: list[str] = []
    if data.get("schema_version") != "case-study-proof/v1":
        errors.append("schema_version must be case-study-proof/v1")
    for field in ("case_id", "title", "subject_display", "audience", "version", "approval_owner"):
        if not nonempty(data.get(field)):
            errors.append(f"{field} must be a non-empty string")
    status = data.get("status")
    if status not in STATUSES:
        errors.append(f"status must be one of {sorted(STATUSES)}")
    consent = data.get("consent_status")
    if consent not in CONSENT:
        errors.append(f"consent_status must be one of {sorted(CONSENT)}")
    if not isinstance(data.get("anonymized"), bool):
        errors.append("anonymized must be a boolean")

    sources = data.get("sources")
    source_ids: set[str] = set()
    if not isinstance(sources, list):
        errors.append("sources must be an array")
        sources = []
    for index, source in enumerate(sources):
        if not isinstance(source, dict):
            errors.append(f"sources[{index}] must be an object")
            continue
        source_id = source.get("id")
        if not nonempty(source_id):
            errors.append(f"sources[{index}].id must be a non-empty string")
        elif source_id in source_ids:
            errors.append(f"duplicate source id: {source_id}")
        else:
            source_ids.add(source_id)
        if not nonempty(source.get("reference")):
            errors.append(f"sources[{index}].reference must be a non-empty string")

    baselines = data.get("baselines")
    baseline_ids: set[str] = set()
    if not isinstance(baselines, list):
        errors.append("baselines must be an array")
        baselines = []
    for index, baseline in enumerate(baselines):
        if not isinstance(baseline, dict):
            errors.append(f"baselines[{index}] must be an object")
            continue
        baseline_id = baseline.get("id")
        if not nonempty(baseline_id):
            errors.append(f"baselines[{index}].id must be a non-empty string")
        else:
            baseline_ids.add(baseline_id)
        for field in ("metric", "unit", "timeframe"):
            if not nonempty(baseline.get(field)):
                errors.append(f"baselines[{index}].{field} must be a non-empty string")
        if not isinstance(baseline.get("value"), (int, float)) or isinstance(baseline.get("value"), bool):
            errors.append(f"baselines[{index}].value must be numeric")
        linked = baseline.get("source_ids")
        if not isinstance(linked, list) or not linked or any(item not in source_ids for item in linked):
            errors.append(f"baselines[{index}].source_ids must reference registered sources")

    interventions = data.get("interventions")
    if not isinstance(interventions, list):
        errors.append("interventions must be an array")
        interventions = []
    for index, item in enumerate(interventions):
        if not isinstance(item, dict):
            errors.append(f"interventions[{index}] must be an object")
            continue
        for field in ("id", "action", "owner", "timeframe"):
            if not nonempty(item.get(field)):
                errors.append(f"interventions[{index}].{field} must be a non-empty string")
        linked = item.get("source_ids")
        if not isinstance(linked, list) or not linked or any(source not in source_ids for source in linked):
            errors.append(f"interventions[{index}].source_ids must reference registered sources")

    outcomes = data.get("outcomes")
    outcome_attribution: list[str] = []
    if not isinstance(outcomes, list):
        errors.append("outcomes must be an array")
        outcomes = []
    for index, item in enumerate(outcomes):
        if not isinstance(item, dict):
            errors.append(f"outcomes[{index}] must be an object")
            continue
        for field in ("id", "metric", "unit", "timeframe"):
            if not nonempty(item.get(field)):
                errors.append(f"outcomes[{index}].{field} must be a non-empty string")
        if item.get("baseline_id") not in baseline_ids:
            errors.append(f"outcomes[{index}].baseline_id must reference a registered baseline")
        if not isinstance(item.get("result_value"), (int, float)) or isinstance(item.get("result_value"), bool):
            errors.append(f"outcomes[{index}].result_value must be numeric")
        linked = item.get("source_ids")
        if not isinstance(linked, list) or not linked or any(source not in source_ids for source in linked):
            errors.append(f"outcomes[{index}].source_ids must reference registered sources")
        attribution = item.get("attribution")
        if attribution not in ATTRIBUTION:
            errors.append(f"outcomes[{index}].attribution must be one of {sorted(ATTRIBUTION)}")
        else:
            outcome_attribution.append(attribution)

    claims = data.get("claims")
    claim_states: list[str] = []
    if not isinstance(claims, list):
        errors.append("claims must be an array")
        claims = []
    for index, claim in enumerate(claims):
        if not isinstance(claim, dict):
            errors.append(f"claims[{index}] must be an object")
            continue
        for field in ("id", "text"):
            if not nonempty(claim.get(field)):
                errors.append(f"claims[{index}].{field} must be a non-empty string")
        claim_status = claim.get("status")
        if claim_status not in CLAIM_STATUSES:
            errors.append(f"claims[{index}].status must be one of {sorted(CLAIM_STATUSES)}")
        else:
            claim_states.append(claim_status)
        linked = claim.get("source_ids")
        if not isinstance(linked, list) or not linked or any(source not in source_ids for source in linked):
            errors.append(f"claims[{index}].source_ids must reference registered sources")

    quotes = data.get("quotes")
    quote_states: list[str] = []
    if not isinstance(quotes, list):
        errors.append("quotes must be an array")
        quotes = []
    for index, quote in enumerate(quotes):
        if not isinstance(quote, dict):
            errors.append(f"quotes[{index}] must be an object")
            continue
        for field in ("id", "text"):
            if not nonempty(quote.get(field)):
                errors.append(f"quotes[{index}].{field} must be a non-empty string")
        if quote.get("source_id") not in source_ids:
            errors.append(f"quotes[{index}].source_id must reference a registered source")
        authorization = quote.get("authorization")
        if authorization not in QUOTE_AUTH:
            errors.append(f"quotes[{index}].authorization must be one of {sorted(QUOTE_AUTH)}")
        else:
            quote_states.append(authorization)

    variants = data.get("variants")
    if not isinstance(variants, list):
        errors.append("variants must be an array")
        variants = []

    approvals = data.get("approvals")
    passed_gates: set[str] = set()
    if not isinstance(approvals, list):
        errors.append("approvals must be an array")
        approvals = []
    for index, approval in enumerate(approvals):
        if not isinstance(approval, dict):
            errors.append(f"approvals[{index}] must be an object")
            continue
        gate = approval.get("gate")
        gate_status = approval.get("status")
        if not nonempty(gate):
            errors.append(f"approvals[{index}].gate must be a non-empty string")
        if gate_status not in REVIEW_STATUSES:
            errors.append(f"approvals[{index}].status must be one of {sorted(REVIEW_STATUSES)}")
        if gate_status == "passed":
            passed_gates.add(gate)
            if not nonempty(approval.get("evidence")):
                errors.append(f"approvals[{index}].evidence is required for passed status")

    unknowns = data.get("unknowns")
    if not isinstance(unknowns, list):
        errors.append("unknowns must be an array")
        unknowns = []

    if status == "ready":
        anonymous_limited = consent == "limited" and data.get("anonymized") is True and not quotes
        if consent != "approved" and not anonymous_limited:
            errors.append("ready packets require approved consent or limited anonymous use without quotes")
        if not sources or not baselines or not interventions or not outcomes or not claims or not variants:
            errors.append("ready packets require sources, baselines, interventions, outcomes, claims, and variants")
        if "unknown" in outcome_attribution:
            errors.append("ready packets cannot contain unknown outcome attribution")
        if any(item in {"unresolved", "rejected"} for item in claim_states):
            errors.append("ready packets cannot contain unresolved or rejected claims")
        if any(item != "approved" for item in quote_states):
            errors.append("ready packets cannot contain unauthorized quotes")
        missing_gates = REQUIRED_READY_GATES - passed_gates
        if missing_gates:
            errors.append(f"ready packets are missing passed approval gates: {sorted(missing_gates)}")
        if unknowns:
            errors.append("ready packets cannot contain unresolved unknowns")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a Case Study Proof Packet v1 JSON file.")
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.packet.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False, indent=2))
        return 1
    errors = validate(payload)
    print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())


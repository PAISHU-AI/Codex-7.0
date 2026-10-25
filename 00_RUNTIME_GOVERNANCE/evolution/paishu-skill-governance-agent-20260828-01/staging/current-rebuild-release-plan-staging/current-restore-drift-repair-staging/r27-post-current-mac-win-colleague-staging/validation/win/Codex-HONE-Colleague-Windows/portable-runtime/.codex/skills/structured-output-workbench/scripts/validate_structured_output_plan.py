#!/usr/bin/env python3
"""Validate a structured-output plan without calling a model."""

from __future__ import annotations

import json
import sys
from pathlib import Path


SCHEMA = "paihang-structured-output-plan/v1"
MODES = {"SCHEMA", "GRAMMAR", "ADAPTER_EVAL", "FAILURE_REVIEW"}
KINDS = {"positive", "negative", "adversarial"}
EFFECTS = {"DOWNLOAD", "AUTH", "DATA_LEAVES_DEVICE", "SPEND", "REMOTE_MUTATION"}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate(value: object) -> dict[str, object]:
    require(isinstance(value, dict), "plan must be an object")
    plan = value
    require(plan.get("schema_version") == SCHEMA, "schema mismatch")
    require(plan.get("mode") in MODES, "invalid mode")
    require(isinstance(plan.get("consumer"), str) and bool(plan["consumer"].strip()), "consumer is required")
    constraint = plan.get("constraint")
    require(isinstance(constraint, dict) and all(bool(constraint.get(k)) for k in ("kind", "revision", "sha256")), "constraint is incomplete")
    fixtures = plan.get("fixtures")
    require(isinstance(fixtures, list) and len(fixtures) >= 3, "at least three fixtures are required")
    kinds = {row.get("kind") for row in fixtures if isinstance(row, dict)}
    require(KINDS <= kinds, "positive, negative, and adversarial fixtures are required")
    for row in fixtures:
        require(isinstance(row, dict) and all(bool(row.get(k)) for k in ("id", "kind", "sha256")), "invalid fixture")
    adapter = plan.get("adapter")
    require(isinstance(adapter, dict) and all(k in adapter for k in ("name", "availability", "provider")), "adapter is incomplete")
    commands = plan.get("commands")
    require(isinstance(commands, list) and bool(commands), "commands are required")
    for row in commands:
        require(isinstance(row, dict) and bool(row.get("command")), "invalid command")
        require(isinstance(row.get("effects"), list) and set(row["effects"]) <= EFFECTS, "invalid effects")
        require(row.get("executed") is False, "plan commands must be unexecuted")
    evaluation = plan.get("evaluation")
    require(isinstance(evaluation, dict) and bool(evaluation.get("stop_condition")), "evaluation is incomplete")
    metrics = evaluation.get("metrics")
    require(isinstance(metrics, list) and {"schema_valid_rate", "semantic_valid_rate"} <= set(metrics), "validity metrics are incomplete")
    require(isinstance(evaluation.get("retry_limit"), int) and evaluation["retry_limit"] >= 0, "retry_limit is invalid")
    auth = plan.get("authorization")
    required_auth = {"downloads", "auth", "data_leaves_device", "spend", "remote_mutation"}
    require(isinstance(auth, dict) and set(auth) == required_auth, "authorization keys mismatch")
    require(all(isinstance(v, bool) for v in auth.values()), "authorization values must be booleans")
    require(plan.get("observed_result") == "UNEXECUTED", "observed_result must be UNEXECUTED")
    return {"ok": True, "mode": plan["mode"], "fixture_count": len(fixtures)}


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_structured_output_plan.py PLAN.json", file=sys.stderr)
        return 2
    try:
        value = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
        print(json.dumps(validate(value), ensure_ascii=False, indent=2))
        return 0
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())


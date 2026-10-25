#!/usr/bin/env python3
"""Validate a <UserName> LLM training plan without starting training."""

from __future__ import annotations

import json
import sys
from pathlib import Path


SCHEMA = "paihang-llm-training-plan/v1"
PROFILES = {"CORE_TRAIN", "DISTRIBUTED", "POST_TRAIN", "RL_POST_TRAIN", "SAE_INTERPRET"}
EFFECTS = {"DOWNLOAD", "GPU", "AUTH", "SPEND", "REMOTE_MUTATION"}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate(value: object) -> dict[str, object]:
    require(isinstance(value, dict), "plan must be an object")
    plan = value
    require(plan.get("schema_version") == SCHEMA, "schema mismatch")
    require(plan.get("profile") in PROFILES, "invalid profile")
    require(isinstance(plan.get("goal"), str) and bool(plan["goal"].strip()), "goal is required")
    for field in ("model", "tokenizer", "dataset", "compute", "checkpoint", "evaluation", "authorization"):
        require(isinstance(plan.get(field), dict), f"{field} must be an object")
    for field in ("model", "tokenizer"):
        require(bool(plan[field].get("id")) and bool(plan[field].get("revision")), f"{field} requires id and revision")
    dataset = plan["dataset"]
    require(all(bool(dataset.get(key)) for key in ("id", "revision", "license")), "dataset lineage is incomplete")
    splits = dataset.get("split_hashes")
    require(isinstance(splits, dict) and all(bool(splits.get(key)) for key in ("train", "dev", "test")), "split hashes are incomplete")
    evaluation = plan["evaluation"]
    require(all(bool(evaluation.get(key)) for key in ("baseline", "held_out", "stop_condition")), "evaluation controls are incomplete")
    require(isinstance(evaluation.get("metrics"), list) and bool(evaluation["metrics"]), "metrics are required")
    require(isinstance(evaluation.get("protected_metrics"), list) and bool(evaluation["protected_metrics"]), "protected metrics are required")
    commands = plan.get("commands")
    require(isinstance(commands, list) and bool(commands), "commands are required")
    for index, row in enumerate(commands):
        require(isinstance(row, dict) and bool(row.get("command")), f"command[{index}] is invalid")
        effects = row.get("effects")
        require(isinstance(effects, list) and set(effects) <= EFFECTS, f"command[{index}] effects are invalid")
        require(row.get("executed") is False, f"command[{index}] must remain unexecuted in a plan")
    require(plan.get("observed_result") == "UNEXECUTED", "observed_result must be UNEXECUTED")
    auth = plan["authorization"]
    require(set(auth) == {"downloads", "gpu", "auth", "spend", "remote_mutation"}, "authorization keys mismatch")
    require(all(isinstance(value, bool) for value in auth.values()), "authorization values must be booleans")
    return {"ok": True, "profile": plan["profile"], "command_count": len(commands)}


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_llm_training_plan.py PLAN.json", file=sys.stderr)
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


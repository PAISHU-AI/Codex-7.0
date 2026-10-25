#!/usr/bin/env python3
"""Validate a vector-retrieval plan without touching a backend."""

from __future__ import annotations

import json
import sys
from pathlib import Path


SCHEMA = "paihang-vector-retrieval-plan/v1"
MODES = {"DESIGN", "LOCAL_EXACT", "ANN_EVAL", "SERVICE_ADAPTER", "FAILURE_REVIEW"}
EFFECTS = {"DOWNLOAD", "AUTH", "DATA_LEAVES_DEVICE", "SPEND", "REMOTE_MUTATION"}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate(value: object) -> dict[str, object]:
    require(isinstance(value, dict), "plan must be an object")
    plan = value
    require(plan.get("schema_version") == SCHEMA, "schema mismatch")
    require(plan.get("mode") in MODES, "invalid mode")
    for field in ("corpus", "queries", "relevance", "embedding", "baseline", "adapter", "evaluation", "lifecycle", "authorization"):
        require(isinstance(plan.get(field), dict), f"{field} must be an object")
    for field in ("corpus", "queries"):
        require(bool(plan[field].get("sha256")) and isinstance(plan[field].get("count"), int), f"{field} is incomplete")
    embedding = plan["embedding"]
    require(all(k in embedding for k in ("model", "revision", "dimension", "normalized", "distance")), "embedding contract is incomplete")
    require(isinstance(embedding["dimension"], int) and embedding["dimension"] > 0, "dimension is invalid")
    require(plan["baseline"].get("kind") == "exact" and bool(plan["baseline"].get("artifact_sha256")), "exact baseline is required")
    commands = plan.get("commands")
    require(isinstance(commands, list) and bool(commands), "commands are required")
    for row in commands:
        require(isinstance(row, dict) and bool(row.get("command")), "invalid command")
        require(isinstance(row.get("effects"), list) and set(row["effects"]) <= EFFECTS, "invalid effects")
        require(row.get("executed") is False, "plan commands must be unexecuted")
    metrics = plan["evaluation"].get("metrics")
    require(isinstance(metrics, list) and {"recall_at_k", "p95_ms", "filter_recall"} <= set(metrics), "evaluation metrics are incomplete")
    require(isinstance(plan["evaluation"].get("floors"), dict) and bool(plan["evaluation"].get("stop_condition")), "evaluation controls are incomplete")
    lifecycle = plan["lifecycle"]
    require(all(bool(lifecycle.get(k)) for k in ("freshness", "persistence", "delete_semantics", "tenant_isolation", "replacement")), "lifecycle checks are incomplete")
    auth = plan["authorization"]
    required_auth = {"downloads", "auth", "data_leaves_device", "spend", "remote_mutation"}
    require(set(auth) == required_auth and all(isinstance(v, bool) for v in auth.values()), "authorization is invalid")
    require(plan.get("observed_result") == "UNEXECUTED", "observed_result must be UNEXECUTED")
    return {"ok": True, "mode": plan["mode"], "command_count": len(commands)}


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: validate_vector_retrieval_plan.py PLAN.json", file=sys.stderr)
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


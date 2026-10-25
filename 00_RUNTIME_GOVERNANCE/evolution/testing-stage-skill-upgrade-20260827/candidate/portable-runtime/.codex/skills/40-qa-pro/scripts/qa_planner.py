#!/usr/bin/env python3
"""Deterministic testing-stage planner. It never executes supplied commands."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any


RETRYABLE = {"timeout", "transient_environment", "resource_contention", "flaky_observation"}
NEVER_RETRY = {
    "assertion", "security", "data_integrity", "contract", "authorization",
    "validation", "deterministic_validation", "deterministic_failure",
}
RECEIPT_REQUIRED = {
    "schema_version", "receipt_id", "scope", "selection", "dag", "batches",
    "commands", "results", "failure_clusters", "retries", "coverage_delta",
    "risk_gaps", "handoffs", "status", "residual_risk",
}


class PlanError(ValueError):
    """Stable validation failure for an inert planning input."""


def _require_string_list(value: Any, field: str) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(item, str) or not item for item in value):
        raise PlanError(f"{field}: expected nonempty string array")
    return value


def validate_command(command: Any) -> list[str]:
    tokens = _require_string_list(command, "command")
    for token in tokens:
        if "\x00" in token or "\n" in token or "\r" in token or any(ord(ch) < 32 and ch != "\t" for ch in token):
            raise PlanError("command: control characters are forbidden")
    return list(tokens)


def select_impact(
    changed: list[str],
    catalog: list[dict[str, Any]],
    dependency_graph: dict[str, list[str]] | None,
    fallback_limit: int = 1,
) -> dict[str, Any]:
    changed = sorted(set(_require_string_list(changed, "changed")))
    if not isinstance(catalog, list) or not catalog:
        raise PlanError("catalog: expected nonempty array")
    by_id: dict[str, dict[str, Any]] = {}
    for item in catalog:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"]:
            raise PlanError("catalog: every item needs an id")
        if item["id"] in by_id:
            raise PlanError("catalog: duplicate id")
        covers = item.get("covers", [])
        _require_string_list(covers, f"catalog.{item['id']}.covers") if covers else None
        by_id[item["id"]] = item

    graph_supplied = isinstance(dependency_graph, dict) and bool(dependency_graph)
    reached = set(changed)
    if graph_supplied:
        queue = deque(changed)
        while queue:
            node = queue.popleft()
            next_nodes = dependency_graph.get(node, [])
            if not isinstance(next_nodes, list) or any(not isinstance(value, str) for value in next_nodes):
                raise PlanError("dependency_graph: adjacency must be string arrays")
            for next_node in sorted(next_nodes):
                if next_node not in reached:
                    reached.add(next_node)
                    queue.append(next_node)

    selected = {
        test_id for test_id, item in by_id.items()
        if test_id in reached or set(item.get("covers", [])) & reached
    }
    graph_usable = graph_supplied and bool(selected)
    mode = "dependency_graph"
    reason = "graph traversal and explicit coverage links"
    if not graph_usable:
        mode = "absent_graph_fallback"
        reason = "dependency graph absent, empty, or unusable for changed targets and catalog"
        selected = {
            test_id for test_id, item in by_id.items()
            if set(item.get("covers", [])) & set(changed)
        }
        if not selected:
            local = sorted(
                test_id for test_id, item in by_id.items()
                if item.get("kind") in {"focused", "local", "smoke"}
            )
            selected = set(local[: max(0, fallback_limit)])

    covered = set()
    for test_id in selected:
        covered.update(by_id[test_id].get("covers", []))
    return {
        "selection_mode": mode,
        "reason": reason,
        "selected_test_ids": sorted(selected),
        "risk_gaps": sorted(set(changed) - covered),
    }


def build_batches(
    tests: list[dict[str, Any]],
    max_parallel: int,
    max_batch_size: int,
    resource_budget: dict[str, int] | None = None,
) -> list[list[str]]:
    if max_parallel < 1 or max_batch_size < 1:
        raise PlanError("batch limits must be positive")
    budget = resource_budget or {}
    if any(not isinstance(value, int) or value < 0 for value in budget.values()):
        raise PlanError("resource budgets must be nonnegative integers")
    by_id = {item.get("id"): item for item in tests if isinstance(item, dict)}
    if len(by_id) != len(tests) or None in by_id or any(not isinstance(key, str) or not key for key in by_id):
        raise PlanError("tests require unique nonempty ids")

    dependencies: dict[str, set[str]] = {}
    dependents: dict[str, set[str]] = defaultdict(set)
    for test_id, item in by_id.items():
        deps = set(item.get("depends_on", []))
        if any(not isinstance(dep, str) or dep not in by_id for dep in deps):
            raise PlanError(f"unknown dependency for {test_id}")
        dependencies[test_id] = deps
        for dep in deps:
            dependents[dep].add(test_id)
        resources = item.get("resources", {})
        if not isinstance(resources, dict):
            raise PlanError(f"resources for {test_id} must be an object")
        for name, amount in resources.items():
            if not isinstance(amount, int) or amount < 0:
                raise PlanError(f"resource amount for {test_id} must be nonnegative")
            if name in budget and amount > budget[name]:
                raise PlanError(f"test {test_id} exceeds resource budget {name}")

    indegree = {test_id: len(deps) for test_id, deps in dependencies.items()}
    completed: set[str] = set()
    batches: list[list[str]] = []
    while len(completed) < len(by_id):
        ready = sorted(test_id for test_id, degree in indegree.items() if degree == 0 and test_id not in completed)
        if not ready:
            raise PlanError("dependency cycle detected")
        current: list[str] = []
        used = defaultdict(int)
        for test_id in ready:
            if len(current) >= min(max_parallel, max_batch_size):
                break
            resources = by_id[test_id].get("resources", {})
            if any(name in budget and used[name] + amount > budget[name] for name, amount in resources.items()):
                continue
            current.append(test_id)
            for name, amount in resources.items():
                used[name] += amount
        if not current:
            raise PlanError("ready tests cannot fit declared resource budget")
        batches.append(current)
        for test_id in current:
            completed.add(test_id)
            for child in dependents[test_id]:
                indegree[child] -= 1
    return batches


def retry_decision(failure_class: str, attempt: int, max_attempts: int, idempotent: bool) -> dict[str, Any]:
    if not isinstance(failure_class, str) or not failure_class:
        raise PlanError("failure_class is required")
    eligible = failure_class in RETRYABLE and failure_class not in NEVER_RETRY
    allowed = eligible and idempotent and 0 <= attempt < max_attempts
    return {
        "failure_class": failure_class,
        "eligible_class": eligible,
        "retry_allowed": allowed,
        "reason": "eligible_bounded_retry" if allowed else "not_eligible_or_limit_reached",
    }


def _signature(result: dict[str, Any]) -> str:
    code = str(result.get("error_code", "UNKNOWN"))[:80]
    message = str(result.get("message", ""))[:240].lower()
    normalized = re.sub(r"\b[0-9a-f]{8,}\b|\b\d+\b", "#", message)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return hashlib.sha256(f"{code}|{normalized}".encode("utf-8")).hexdigest()[:16]


def cluster_failures(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    clusters: dict[tuple[str, str], list[str]] = defaultdict(list)
    for result in results:
        if not isinstance(result, dict) or result.get("status") != "failed":
            continue
        failure_class = result.get("failure_class")
        result_id = result.get("result_id")
        if not isinstance(failure_class, str) or not isinstance(result_id, str):
            raise PlanError("failed results require failure_class and result_id")
        clusters[(failure_class, _signature(result))].append(result_id)
    return [
        {"failure_class": key[0], "signature": key[1], "result_ids": sorted(ids)}
        for key, ids in sorted(clusters.items())
    ]


def validate_receipt(receipt: Any) -> dict[str, Any]:
    if not isinstance(receipt, dict):
        raise PlanError("receipt must be an object")
    missing = sorted(RECEIPT_REQUIRED - set(receipt))
    if missing:
        raise PlanError("receipt missing: " + ", ".join(missing))
    allowed = RECEIPT_REQUIRED | {"optional_model_evaluation"}
    extra = sorted(set(receipt) - allowed)
    if extra:
        raise PlanError("receipt extra properties: " + ", ".join(extra))
    if receipt.get("schema_version") != "paishu-qa/test-execution-receipt-v1":
        raise PlanError("unsupported receipt schema_version")
    _require_nonempty_string(receipt.get("receipt_id"), "receipt_id")
    _require_object(receipt.get("scope"), "scope")
    _validate_selection(receipt.get("selection"))
    _validate_dag(receipt.get("dag"))
    _validate_batches(receipt.get("batches"))
    if receipt.get("status") not in {"complete", "partial", "waiting_input", "manual_check", "blocked", "failed"}:
        raise PlanError("invalid receipt status")
    if not isinstance(receipt.get("commands"), dict):
        raise PlanError("receipt commands must be an object")
    for test_id, command in receipt["commands"].items():
        _require_nonempty_string(test_id, "commands key")
        validate_command(command)
    _validate_results(receipt.get("results"))
    _validate_failure_clusters(receipt.get("failure_clusters"))
    _validate_retries(receipt.get("retries"))
    _validate_coverage_delta(receipt.get("coverage_delta"))
    _validate_string_or_object_array(receipt.get("risk_gaps"), "risk_gaps")
    _validate_handoffs(receipt.get("handoffs"))
    _validate_string_or_object_array(receipt.get("residual_risk"), "residual_risk")
    if "optional_model_evaluation" in receipt and receipt["optional_model_evaluation"] is not None:
        _validate_optional_model_evaluation(receipt["optional_model_evaluation"])
    return {"valid": True, "missing": []}


def _require_nonempty_string(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value:
        raise PlanError(f"{field}: expected nonempty string")
    return value


def _require_object(value: Any, field: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise PlanError(f"{field}: expected object")
    return value


def _require_source_refs(value: Any, field: str) -> list[str]:
    refs = _require_string_list(value, field)
    if not refs:
        raise PlanError(f"{field}: at least one source reference is required")
    return refs


def _require_exact_keys(value: dict[str, Any], field: str, required: set[str], optional: set[str] | None = None) -> None:
    optional = optional or set()
    missing = sorted(required - set(value))
    extra = sorted(set(value) - required - optional)
    if missing:
        raise PlanError(f"{field} missing: " + ", ".join(missing))
    if extra:
        raise PlanError(f"{field} extra properties: " + ", ".join(extra))


def _validate_selection(value: Any) -> None:
    obj = _require_object(value, "selection")
    _require_exact_keys(obj, "selection", {"selection_mode", "reason", "selected_test_ids", "risk_gaps"})
    if obj["selection_mode"] not in {"dependency_graph", "absent_graph_fallback", "explicit"}:
        raise PlanError("selection.selection_mode: invalid")
    _require_nonempty_string(obj["reason"], "selection.reason")
    _require_string_list(obj["selected_test_ids"], "selection.selected_test_ids") if obj["selected_test_ids"] else None
    _require_string_list(obj["risk_gaps"], "selection.risk_gaps") if obj["risk_gaps"] else None


def _validate_dag(value: Any) -> None:
    obj = _require_object(value, "dag")
    _require_exact_keys(obj, "dag", {"nodes", "edges", "acyclic"})
    _require_string_list(obj["nodes"], "dag.nodes") if obj["nodes"] else None
    if not isinstance(obj["edges"], list):
        raise PlanError("dag.edges: expected array")
    for index, edge in enumerate(obj["edges"]):
        if not isinstance(edge, list) or len(edge) != 2:
            raise PlanError(f"dag.edges[{index}]: expected two-item array")
        _require_string_list(edge, f"dag.edges[{index}]")
    if obj["acyclic"] is not True:
        raise PlanError("dag.acyclic: must be true")


def _validate_batches(value: Any) -> None:
    if not isinstance(value, list):
        raise PlanError("batches: expected array")
    for index, batch in enumerate(value):
        _require_string_list(batch, f"batches[{index}]")


def _validate_results(value: Any) -> None:
    if not isinstance(value, list):
        raise PlanError("results: expected array")
    for index, result in enumerate(value):
        obj = _require_object(result, f"results[{index}]")
        required = {"result_id", "test_id", "status", "source_refs"}
        optional = {"failure_class", "error_code", "message", "duration_ms"}
        _require_exact_keys(obj, f"results[{index}]", required, optional)
        _require_nonempty_string(obj["result_id"], f"results[{index}].result_id")
        _require_nonempty_string(obj["test_id"], f"results[{index}].test_id")
        if obj["status"] not in {"passed", "failed", "skipped", "blocked", "not_run"}:
            raise PlanError(f"results[{index}].status: invalid")
        _require_source_refs(obj["source_refs"], f"results[{index}].source_refs")
        if obj["status"] == "failed":
            for field in ("failure_class", "error_code"):
                _require_nonempty_string(obj.get(field), f"results[{index}].{field}")
        if "duration_ms" in obj and (not isinstance(obj["duration_ms"], int) or obj["duration_ms"] < 0):
            raise PlanError(f"results[{index}].duration_ms: invalid")


def _validate_failure_clusters(value: Any) -> None:
    if not isinstance(value, list):
        raise PlanError("failure_clusters: expected array")
    for index, cluster in enumerate(value):
        obj = _require_object(cluster, f"failure_clusters[{index}]")
        _require_exact_keys(obj, f"failure_clusters[{index}]", {"failure_class", "signature", "result_ids", "source_refs"})
        _require_nonempty_string(obj["failure_class"], f"failure_clusters[{index}].failure_class")
        _require_nonempty_string(obj["signature"], f"failure_clusters[{index}].signature")
        _require_string_list(obj["result_ids"], f"failure_clusters[{index}].result_ids")
        _require_source_refs(obj["source_refs"], f"failure_clusters[{index}].source_refs")


def _validate_retries(value: Any) -> None:
    if not isinstance(value, list):
        raise PlanError("retries: expected array")
    required = {"result_id", "failure_class", "attempt", "max_attempts", "idempotent", "retry_allowed", "source_refs"}
    for index, retry in enumerate(value):
        obj = _require_object(retry, f"retries[{index}]")
        _require_exact_keys(obj, f"retries[{index}]", required)
        _require_nonempty_string(obj["result_id"], f"retries[{index}].result_id")
        _require_nonempty_string(obj["failure_class"], f"retries[{index}].failure_class")
        if not isinstance(obj["attempt"], int) or isinstance(obj["attempt"], bool) or obj["attempt"] < 0:
            raise PlanError(f"retries[{index}].attempt: invalid")
        if not isinstance(obj["max_attempts"], int) or isinstance(obj["max_attempts"], bool) or obj["max_attempts"] < 1:
            raise PlanError(f"retries[{index}].max_attempts: invalid")
        if obj["attempt"] > obj["max_attempts"]:
            raise PlanError(f"retries[{index}].attempt: beyond max_attempts")
        if not isinstance(obj["idempotent"], bool) or not isinstance(obj["retry_allowed"], bool):
            raise PlanError(f"retries[{index}]: boolean fields invalid")
        _require_source_refs(obj["source_refs"], f"retries[{index}].source_refs")
        expected = retry_decision(obj["failure_class"], obj["attempt"], obj["max_attempts"], obj["idempotent"])["retry_allowed"]
        if obj["retry_allowed"] is not expected:
            raise PlanError(f"retries[{index}].retry_allowed: semantic mismatch")


def _validate_coverage_delta(value: Any) -> None:
    obj = _require_object(value, "coverage_delta")
    _require_exact_keys(obj, "coverage_delta", {"status", "evidence_refs"}, {"before", "after", "unit"})
    if obj["status"] not in {"measured", "estimated", "unavailable", "not_applicable"}:
        raise PlanError("coverage_delta.status: invalid")
    if not isinstance(obj["evidence_refs"], list) or any(not isinstance(item, str) or not item for item in obj["evidence_refs"]):
        raise PlanError("coverage_delta.evidence_refs: invalid")
    if obj["status"] == "measured":
        for field in ("before", "after"):
            if not isinstance(obj.get(field), (int, float)) or isinstance(obj.get(field), bool):
                raise PlanError(f"coverage_delta.{field}: required numeric measurement")
        _require_nonempty_string(obj.get("unit"), "coverage_delta.unit")


def _validate_string_or_object_array(value: Any, field: str) -> None:
    if not isinstance(value, list):
        raise PlanError(f"{field}: expected array")
    for index, item in enumerate(value):
        if isinstance(item, str):
            _require_nonempty_string(item, f"{field}[{index}]")
        elif isinstance(item, dict):
            if not item:
                raise PlanError(f"{field}[{index}]: empty object")
        else:
            raise PlanError(f"{field}[{index}]: expected string or object")


def _validate_handoffs(value: Any) -> None:
    if not isinstance(value, list):
        raise PlanError("handoffs: expected array")
    for index, handoff in enumerate(value):
        obj = _require_object(handoff, f"handoffs[{index}]")
        _require_exact_keys(obj, f"handoffs[{index}]", {"owner", "reason", "source_refs"})
        _require_nonempty_string(obj["owner"], f"handoffs[{index}].owner")
        _require_nonempty_string(obj["reason"], f"handoffs[{index}].reason")
        _require_source_refs(obj["source_refs"], f"handoffs[{index}].source_refs")


def _validate_optional_model_evaluation(value: Any) -> None:
    obj = _require_object(value, "optional_model_evaluation")
    required = {
        "golden_set_id", "golden_set_sha256", "baseline_id", "baseline_result_sha256",
        "scorer_versions", "calibration_evidence_refs", "thresholds", "supplied_results",
        "provider_invocation_count",
    }
    _require_exact_keys(obj, "optional_model_evaluation", required)
    for field in ("golden_set_id", "golden_set_sha256", "baseline_id", "baseline_result_sha256"):
        _require_nonempty_string(obj[field], f"optional_model_evaluation.{field}")
    _require_object(obj["scorer_versions"], "optional_model_evaluation.scorer_versions")
    _require_source_refs(obj["calibration_evidence_refs"], "optional_model_evaluation.calibration_evidence_refs")
    _require_object(obj["thresholds"], "optional_model_evaluation.thresholds")
    if not isinstance(obj["supplied_results"], list):
        raise PlanError("optional_model_evaluation.supplied_results: expected array")
    if obj["provider_invocation_count"] != 0:
        raise PlanError("optional_model_evaluation.provider_invocation_count: must be zero")


def _load(path: str) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["select-impact", "build-batches", "cluster-failures", "validate-receipt"])
    parser.add_argument("input_json")
    args = parser.parse_args(argv)
    payload = _load(args.input_json)
    if args.operation == "select-impact":
        output = select_impact(payload["changed"], payload["catalog"], payload.get("dependency_graph"), payload.get("fallback_limit", 1))
    elif args.operation == "build-batches":
        output = build_batches(payload["tests"], payload["max_parallel"], payload["max_batch_size"], payload.get("resource_budget"))
    elif args.operation == "cluster-failures":
        output = cluster_failures(payload["results"])
    else:
        output = validate_receipt(payload)
    json.dump(output, sys.stdout, ensure_ascii=False, sort_keys=True)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyError, json.JSONDecodeError, OSError, PlanError) as exc:
        print(f"INPUT_ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)

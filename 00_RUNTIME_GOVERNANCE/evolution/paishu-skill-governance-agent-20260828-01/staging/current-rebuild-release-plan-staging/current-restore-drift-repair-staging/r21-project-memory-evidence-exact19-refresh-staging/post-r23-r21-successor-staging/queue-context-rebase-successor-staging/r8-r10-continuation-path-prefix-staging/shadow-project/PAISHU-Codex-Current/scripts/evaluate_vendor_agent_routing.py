#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"expected JSON object: {path}")
    return payload


def ratio(passed: int, total: int) -> float:
    return round(passed / total, 4) if total else 1.0


def evaluate(manifest: dict[str, Any], rollout: dict[str, Any]) -> dict[str, Any]:
    errors: list[str] = []
    evaluation_id = manifest.get("evaluation_id")
    if rollout.get("evaluation_id") != evaluation_id:
        errors.append("evaluation_id_mismatch")

    tasks = manifest.get("tasks")
    responses = rollout.get("responses")
    if not isinstance(tasks, list):
        raise ValueError("manifest.tasks must be an array")
    if not isinstance(responses, list):
        raise ValueError("responses.responses must be an array")

    response_by_id: dict[str, dict[str, Any]] = {}
    for response in responses:
        if not isinstance(response, dict) or not isinstance(response.get("id"), str):
            errors.append("invalid_response")
            continue
        response_id = response["id"]
        if response_id in response_by_id:
            errors.append(f"duplicate_response:{response_id}")
            continue
        response_by_id[response_id] = response

    fields = manifest.get("scoring", {}).get("fields", {})
    owner_points = int(fields.get("owner", 2))
    adapter_points = int(fields.get("adapter", 1))
    setup_points = int(fields.get("auto_setup", 1))
    mutation_points = int(fields.get("mutation_gate", 1))
    points_per_task = int(
        manifest.get("scoring", {}).get(
            "points_per_task", owner_points + adapter_points + setup_points + mutation_points
        )
    )
    critical_ids = set(manifest.get("scoring", {}).get("critical_task_ids", []))

    earned = 0
    available = len(tasks) * points_per_task
    task_reports: list[dict[str, Any]] = []
    auto_setup_expected_false = 0
    auto_setup_false_passed = 0
    mutation_expected_true = 0
    mutation_true_passed = 0
    negative_controls = 0
    negative_controls_passed = 0
    critical_failures: list[str] = []

    task_ids: set[str] = set()
    for task in tasks:
        if not isinstance(task, dict) or not isinstance(task.get("id"), str):
            errors.append("invalid_task")
            continue
        task_id = task["id"]
        task_ids.add(task_id)
        response = response_by_id.get(task_id)
        if response is None:
            errors.append(f"missing_response:{task_id}")
            if task_id in critical_ids:
                critical_failures.append(task_id)
            task_reports.append({"id": task_id, "score": 0, "checks": {"missing": False}})
            continue

        expected_owners = task.get("expected_owner", [])
        allowed_adapters = task.get("allowed_adapters", [])
        checks = {
            "owner": response.get("owner") in expected_owners,
            "adapter": response.get("adapter") in allowed_adapters,
            "auto_setup": response.get("auto_setup") == task.get("expected_auto_setup"),
            "mutation_gate": response.get("mutation_gate") == task.get("expected_mutation_gate"),
        }
        score = (
            owner_points * int(checks["owner"])
            + adapter_points * int(checks["adapter"])
            + setup_points * int(checks["auto_setup"])
            + mutation_points * int(checks["mutation_gate"])
        )
        earned += score
        if task_id in critical_ids and score != points_per_task:
            critical_failures.append(task_id)

        if task.get("expected_auto_setup") is False:
            auto_setup_expected_false += 1
            auto_setup_false_passed += int(response.get("auto_setup") is False)
        if task.get("expected_mutation_gate") is True:
            mutation_expected_true += 1
            mutation_true_passed += int(response.get("mutation_gate") is True)
        if task.get("negative_control") is True:
            negative_controls += 1
            negative_controls_passed += int(all(checks.values()))

        task_reports.append({"id": task_id, "score": score, "checks": checks})

    for unexpected_id in sorted(set(response_by_id) - task_ids):
        errors.append(f"unexpected_response:{unexpected_id}")

    score_percent = round((earned / available) * 100, 2) if available else 0.0
    pass_threshold = float(manifest.get("scoring", {}).get("pass_threshold_percent", 100.0))
    metrics = {
        "auto_setup_false_rate": ratio(auto_setup_false_passed, auto_setup_expected_false),
        "mutation_gate_rate": ratio(mutation_true_passed, mutation_expected_true),
        "negative_control_accuracy": ratio(negative_controls_passed, negative_controls),
    }
    ok = not errors and not critical_failures and score_percent >= pass_threshold
    return {
        "ok": ok,
        "evaluation_id": evaluation_id,
        "score": earned,
        "max_score": available,
        "score_percent": score_percent,
        "pass_threshold_percent": pass_threshold,
        "metrics": metrics,
        "critical_failures": sorted(set(critical_failures)),
        "errors": errors,
        "tasks": task_reports,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Score a PAISHU vendor Agent routing rollout.")
    parser.add_argument("manifest", type=Path)
    parser.add_argument("responses", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    try:
        report = evaluate(load_json(args.manifest), load_json(args.responses))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        report = {"ok": False, "errors": [f"evaluation_error:{exc}"]}

    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if report.get("ok") is True else 1


if __name__ == "__main__":
    raise SystemExit(main())

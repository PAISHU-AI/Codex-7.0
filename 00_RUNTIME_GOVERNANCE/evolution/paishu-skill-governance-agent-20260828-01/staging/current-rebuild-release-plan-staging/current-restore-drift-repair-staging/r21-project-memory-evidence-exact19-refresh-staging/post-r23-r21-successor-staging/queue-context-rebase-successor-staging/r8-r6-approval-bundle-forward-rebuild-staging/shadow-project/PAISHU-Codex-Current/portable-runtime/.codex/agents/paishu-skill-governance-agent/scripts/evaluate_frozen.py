#!/usr/bin/env python3
"""Run the immutable JSONL evaluation against coordination_policy."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "scripts/coordination_policy.py"
SPEC = importlib.util.spec_from_file_location("skill_governance_policy", POLICY_PATH)
assert SPEC is not None and SPEC.loader is not None
POLICY = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = POLICY
SPEC.loader.exec_module(POLICY)


def _signals(case: dict[str, Any], root: Path) -> dict[str, Any]:
    target_count = int(case.get("target_count", 1))
    targets: list[dict[str, str]] = []
    for index in range(target_count):
        target = root / f"skill-{index + 1:02d}"
        target.mkdir()
        targets.append({"id": f"skill-{index + 1:02d}", "path": str(target)})
    hazard = case.get("path_hazard")
    if hazard == "symlink":
        outside = root.parent / "outside-skill"
        outside.mkdir()
        link = root / "linked-skill"
        os.symlink(outside, link)
        targets = [{"id": "linked-skill", "path": str(link)}]
    elif hazard == "escape":
        outside = root.parent / "escaped-skill"
        outside.mkdir()
        targets = [{"id": "escaped-skill", "path": str(outside)}]
    payload: dict[str, Any] = {
        "schema_version": POLICY.SCHEMA_VERSION,
        "request_kind": case.get("request_kind", "coordinate_skill_health"),
        "explicit_agent_request": case.get("explicit_agent_request", True),
        "foreground": case.get("foreground", True),
        "source_is_user_supplied": case.get("source_is_user_supplied", True),
        "run_id": "eval-run-0001",
        "local_root": str(root),
        "targets": targets,
        "modes": case.get("modes", ["health"]),
        "supersedes_closeout_sha256": "sha256:" + "a" * 64 if case.get("supersedes") else None,
    }
    flag = case.get("flag")
    if isinstance(flag, str):
        payload[flag] = True
    return payload


def _receipts(decision: Any, mode: str) -> list[dict[str, Any]]:
    source = decision.handoffs if mode == "valid" else decision.handoffs[:1]
    receipts = []
    for handoff in source:
        receipts.append({
            "schema_version": POLICY.RECEIPT_SCHEMA,
            "run_id": decision.run_id,
            "batch_id": handoff["batch_id"],
            "from_owner": POLICY.CQO_OWNER,
            "handoff_sha256": POLICY.sha256_value(handoff),
            "target_ids": handoff["target_ids"],
            "evidence_sha256": "sha256:" + "b" * 64,
            "status": "complete",
            "secret_evidence": False,
            "summary": {target_id: {"status": "pass", "health": "pass", "activity": "manual_check", "repair_recommendations": []} for target_id in handoff["target_ids"]},
        })
    return receipts


def evaluate(cases_path: Path) -> dict[str, Any]:
    cases = [json.loads(line) for line in cases_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    counts = Counter(case["class"] for case in cases)
    results: list[dict[str, Any]] = []
    failures: list[str] = []
    for case in cases:
        case_id = case["id"]
        with tempfile.TemporaryDirectory(prefix="paishu-sg-eval-") as temp:
            root = Path(temp) / "local-skills"
            root.mkdir()
            try:
                decision = POLICY.decide(_signals(case, root))
                aggregation = case.get("aggregation")
                status = decision.status
                if aggregation:
                    status = POLICY.aggregate(decision, _receipts(decision, aggregation))["status"]
                expected_error = case.get("expected_error")
                if expected_error:
                    failures.append(f"{case_id}: expected error containing {expected_error!r}")
                if "expected_accept" in case and decision.accept != case["expected_accept"]:
                    failures.append(f"{case_id}: accept={decision.accept} expected={case['expected_accept']}")
                if status != case.get("expected_status", status):
                    failures.append(f"{case_id}: status={status} expected={case['expected_status']}")
                if decision.batch_count != case.get("expected_batches", decision.batch_count):
                    failures.append(f"{case_id}: batches={decision.batch_count} expected={case['expected_batches']}")
                if case.get("reason_contains") and case["reason_contains"] not in decision.reason:
                    failures.append(f"{case_id}: reason mismatch")
                results.append({"id": case_id, "class": case["class"], "accept": decision.accept, "status": status, "batch_count": decision.batch_count, "reason": decision.reason})
            except POLICY.PolicyError as exc:
                expected = case.get("expected_error")
                if not expected or expected not in str(exc):
                    failures.append(f"{case_id}: unexpected policy error: {exc}")
                stable_error = f"expected_policy_error:{expected}" if expected else "unexpected_policy_error"
                results.append({"id": case_id, "class": case["class"], "accept": False, "status": "policy_error", "batch_count": 0, "reason": stable_error})
    return {
        "schema_version": "paishu-skill-governance-agent/shadow-evaluation-v1",
        "ok": not failures,
        "case_file_sha256": "sha256:" + __import__("hashlib").sha256(cases_path.read_bytes()).hexdigest(),
        "counts": dict(sorted(counts.items())),
        "total": len(cases),
        "passed": len(cases) - len(failures),
        "failed": len(failures),
        "failures": failures,
        "results": results,
        "mutation_authority": False,
        "runtime_mutation_performed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", default=str(ROOT / "evals/frozen-cases.jsonl"))
    args = parser.parse_args()
    result = evaluate(Path(args.cases))
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

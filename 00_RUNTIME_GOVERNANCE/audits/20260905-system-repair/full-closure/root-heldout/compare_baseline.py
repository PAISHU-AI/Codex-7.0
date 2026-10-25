"""Compare fixed independent behaviors; unsupported interfaces are not successes."""
from pathlib import Path
import datetime
import hashlib
import importlib.util
import io
import json
import sys
import unittest

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()
spec = importlib.util.spec_from_file_location("root_fixed_heldout", HERE / "test_independent.py")
tests = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tests)
candidate = (tests.engine, tests.profile, tests.builder)
baseline_paths = (
    ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py",
    ROOT / "scripts/current_package_contract.py",
    ROOT / "scripts/build_current_package.py",
)
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
before = {str(path): digest(path) for path in baseline_paths}
plan = {
    "schema": "paishu-root-heldout-comparison-plan-v1",
    "frozen_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "case_plan_sha256": digest(HERE / "PLAN.json"),
    "test_source_sha256": digest(HERE / "test_independent.py"),
    "case_count": 8, "scoring": "passed fixed cases divided by 8; errors and unsupported interfaces receive zero",
    "minimum_effect": 0.125, "minimum_effect_reason": "one case is the smallest positive effect on this fixed eight-case scale",
    "baseline_hashes": before, "declared_before_baseline_execution": True,
    "scope": "specified capability coverage, not general code or system quality",
    "fixture_rule": "both variants receive identical candidate-format test fixtures; expectations and assertions are unchanged",
}
with (HERE / "COMPARISON-PLAN.json").open("x") as stream:
    json.dump(plan, stream, ensure_ascii=False, indent=2)
    stream.write("\n")

old_engine = tests.load("root_baseline_engine", baseline_paths[0])
old_profile = tests.load("root_baseline_profile", baseline_paths[1])
sys.modules["current_package_contract"] = old_profile
old_builder = tests.load("root_baseline_builder", baseline_paths[2])
sys.modules["current_package_contract"] = candidate[1]
baseline = (old_engine, old_profile, old_builder)


class Baseline(tests.HeldOut):
    def setUp(self):
        tests.engine, tests.profile, tests.builder = candidate
        super().setUp()
        tests.engine, tests.profile, tests.builder = baseline

    def tearDown(self):
        tests.engine, tests.profile, tests.builder = candidate


def evaluate(case, name):
    output = io.StringIO()
    result = unittest.TextTestRunner(verbosity=2, stream=output).run(unittest.defaultTestLoader.loadTestsFromTestCase(case))
    (HERE / f"{name}.txt").write_text(output.getvalue())
    passed = result.testsRun - len(result.errors) - len(result.failures)
    return {"tests": result.testsRun, "passed": passed, "failures": len(result.failures),
            "errors_or_unsupported": len(result.errors), "score": passed / 8,
            "diagnostics": [{"case": test.id(), "last_line": details.strip().splitlines()[-1]}
                            for test, details in result.errors + result.failures]}


base_result = evaluate(Baseline, "baseline-results")
tests.engine, tests.profile, tests.builder = candidate
candidate_result = evaluate(tests.HeldOut, "candidate-results")
unchanged = before == {str(path): digest(path) for path in baseline_paths}
report = {"schema": "paishu-root-heldout-comparison-v1", "baseline": base_result,
          "candidate": candidate_result, "minimum_effect": 0.125,
          "effect": candidate_result["score"] - base_result["score"], "baseline_source_unchanged": unchanged,
          "limitations": "Baseline lacks the newly required interfaces; unsupported cases are explicitly zero, not evidence of unsafe execution. Fixture production never changes the asserted outcomes.",
          "production_writes": False, "host_memory_writes": False}
report["accepted"] = unchanged and candidate_result["passed"] == 8 and report["effect"] >= report["minimum_effect"]
(HERE / "COMPARISON-RESULT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(report, ensure_ascii=False, indent=2))
raise SystemExit(not report["accepted"])

"""Agent-only comparison with identical reviewed package dependencies and cases."""
from pathlib import Path
import datetime
import hashlib
import importlib.util
import io
import json
import unittest

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()
spec = importlib.util.spec_from_file_location("root_engine_fixed_cases", HERE / "test_independent.py")
tests = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tests)
candidate = tests.engine
baseline_path = ROOT / "portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py"
baseline = tests.load("root_agent_baseline_only", baseline_path)
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
hashes = {str(path): digest(path) for path in (baseline_path, tests.ENGINE_PATH, tests.PROFILE_PATH, tests.BUILDER_PATH)}
plan = {
    "schema": "paishu-root-agent-heldout-plan-v1",
    "frozen_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "case_plan_sha256": digest(HERE / "PLAN.json"), "test_source_sha256": digest(HERE / "test_independent.py"),
    "case_count": 8, "negative_count": 3, "adversarial_count": 3,
    "scoring": "passed fixed cases divided by 8; errors or unsupported interfaces receive zero",
    "minimum_effect": 0.125, "minimum_effect_reason": "one fixed case is the smallest positive score increment",
    "only_variant": "Agent task_queue.py", "same_configuration": True,
    "fixed_dependencies": {str(tests.PROFILE_PATH): digest(tests.PROFILE_PATH), str(tests.BUILDER_PATH): digest(tests.BUILDER_PATH)},
    "all_source_hashes": hashes, "production_writes": False,
    "fixture_rule": "identical producer and fixture definitions for both Agent variants; external package checks remain unchanged controls",
}
with (HERE / "ENGINE-COMPARISON-PLAN.json").open("x") as stream:
    json.dump(plan, stream, ensure_ascii=False, indent=2)
    stream.write("\n")


class Baseline(tests.HeldOut):
    def setUp(self):
        tests.engine = candidate
        super().setUp()
        tests.engine = baseline

    def tearDown(self):
        tests.engine = candidate


def evaluate(case, name):
    log = io.StringIO()
    result = unittest.TextTestRunner(verbosity=2, stream=log).run(unittest.defaultTestLoader.loadTestsFromTestCase(case))
    (HERE / name).write_text(log.getvalue())
    passed = result.testsRun - len(result.errors) - len(result.failures)
    return {"tests": result.testsRun, "passed": passed, "failures": len(result.failures),
            "errors_or_unsupported": len(result.errors), "score": passed / 8,
            "diagnostics": [{"case": test.id(), "last_line": trace.strip().splitlines()[-1]}
                            for test, trace in result.errors + result.failures]}


old = evaluate(Baseline, "engine-baseline-results.txt")
tests.engine = candidate
new = evaluate(tests.HeldOut, "engine-candidate-results.txt")
unchanged = hashes == {str(Path(path)): digest(Path(path)) for path in hashes}
report = {"schema": "paishu-root-agent-heldout-comparison-v1", "baseline": old, "candidate": new,
          "minimum_effect": 0.125, "effect": new["score"] - old["score"], "same_configuration": True,
          "source_bytes_unchanged": unchanged, "source_hashes": hashes,
          "scope": "eight specified behaviors under fixed reviewed package dependencies, not overall system quality",
          "limitations": "Unsupported baseline Agent interfaces are explicit errors, not evidence of unsafe historical execution. External package checks are unchanged controls.",
          "production_writes": False, "host_memory_writes": False}
report["accepted"] = unchanged and new["passed"] == 8 and report["effect"] >= report["minimum_effect"]
(HERE / "ENGINE-COMPARISON-RESULT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(report, ensure_ascii=False, indent=2))
raise SystemExit(not report["accepted"])

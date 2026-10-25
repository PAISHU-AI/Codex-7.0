#!/usr/bin/env python3
"""Frozen per-case evaluator for the frontmatter route repair executor."""
from __future__ import annotations
import importlib.util, json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "eval/cases.json").read_text())["cases"]
spec = importlib.util.spec_from_file_location("repair_scenarios", ROOT / "tests/scenarios.py")
module = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(module)
results = []
for case in CASES:
    fn = module.SCENARIOS.get(case["id"])
    try:
        observed = bool(fn()) if fn else False
        status = "pass" if observed else "fail"
    except Exception as exc:
        observed, status = type(exc).__name__, "fail"
    results.append({**case, "status": status, "observed": observed})
counts = {kind: sum(r["status"] == "pass" and r["class"] == kind for r in results)
          for kind in ("positive", "negative", "adversarial")}
payload = {"schema_version":"paishu-skill-health/frontmatter-route-repair-eval-v1",
           "total":len(results), "passed":sum(r["status"] == "pass" for r in results),
           "counts":counts, "results":results}
print(json.dumps(payload, sort_keys=True, indent=2))
sys.exit(0 if payload["passed"] == payload["total"] else 1)

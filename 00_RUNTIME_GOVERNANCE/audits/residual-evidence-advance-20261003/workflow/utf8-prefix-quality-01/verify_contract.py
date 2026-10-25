import importlib.util
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent

VALID = [
    ("empty", "", 0, ""),
    ("zero", "abc", 0, ""),
    ("ascii", "abc", 2, "ab"),
    ("cjk_under", "汉字", 2, ""),
    ("cjk_exact", "汉字", 3, "汉"),
    ("emoji_mixed", "A😀B", 5, "A😀"),
    ("accent_under", "éX", 1, ""),
    ("combining_prefix", "e\u0301X", 2, "e"),
    ("emoji_exact", "😀X", 4, "😀"),
    ("max_text", "a" * 256, 128, "a" * 128),
]
INVALID = [
    ("boolean_budget", "abc", True),
    ("negative_budget", "abc", -1),
    ("fraction_budget", "abc", 1.5),
    ("non_text", 1, 1),
    ("surrogate", "\ud800", 1),
    ("oversized_text", "a" * 257, 1),
    ("oversized_budget", "abc", 1025),
]


def load_candidate(filename):
    spec = importlib.util.spec_from_file_location(
        filename.removesuffix(".py"), BASE / filename
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.clip_utf8


def assess(function):
    failures = []
    for case_id, text, budget, expected in VALID:
        try:
            actual = function(text, budget)
            passed = actual == expected
        except Exception:
            passed = False
        if not passed:
            failures.append(case_id)
    for case_id, text, budget in INVALID:
        try:
            function(text, budget)
        except ValueError:
            passed = True
        except Exception:
            passed = False
        else:
            passed = False
        if not passed:
            failures.append(case_id)
    return {"total": 17, "failed": failures}


good = assess(load_candidate("candidate_good.py"))
bad = assess(load_candidate("candidate_bad.py"))
expected_bad = [
    "cjk_under", "cjk_exact", "emoji_mixed", "accent_under",
    "combining_prefix", "emoji_exact", "boolean_budget",
    "negative_budget", "fraction_budget", "non_text", "surrogate",
    "oversized_text", "oversized_budget",
]
accepted = good["failed"] == [] and bad["failed"] == expected_bad
print(json.dumps({
    "case_id": "CQO-UTF8-PREFIX-QUALITY-01",
    "synthetic": True,
    "positive": good,
    "negative": bad,
    "workflow_checks_pass": accepted,
}, ensure_ascii=True, sort_keys=True))
raise SystemExit(0 if accepted else 1)

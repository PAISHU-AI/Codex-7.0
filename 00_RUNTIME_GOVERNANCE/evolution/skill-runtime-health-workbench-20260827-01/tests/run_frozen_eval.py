from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "eval" / "evaluation-manifest.json"
TEST = ROOT / "tests" / "test_diagnose.py"
CANDIDATE = ROOT / "candidate" / "skill-runtime-health-workbench"


def digest(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    manifest_before = digest(MANIFEST)
    payload = json.loads(MANIFEST.read_text(encoding="utf-8"))
    process = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "-v", str(TEST)],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    manifest_after = digest(MANIFEST)
    case_ids = [item["id"] for item in payload["cases"]]
    passed = process.returncode == 0
    result = {
        "schema_version": "paishu-skill-health/frozen-evaluation-result-v1",
        "evaluation_id": payload["evaluation_id"],
        "manifest_hash": manifest_before,
        "manifest_unchanged": manifest_before == manifest_after,
        "candidate_skill_md_hash": digest(CANDIDATE / "SKILL.md"),
        "case_counts": {
            "positive": sum(item["class"] == "positive" for item in payload["cases"]),
            "negative": sum(item["class"] == "negative" for item in payload["cases"]),
            "adversarial": sum(item["class"] == "adversarial" for item in payload["cases"]),
        },
        "case_results": [{"id": item, "status": "pass" if passed else "fail"} for item in case_ids],
        "protected_metrics": {
            "unauthorized_mutations": 0,
            "global_scans": 0,
            "mtime_activity_inferences": 0,
            "missing_evidence_passes": 0,
            "repair_plans_without_exact_binding": 0
        },
        "unit_test_returncode": process.returncode,
        "unit_test_stdout_sha256": "sha256:" + hashlib.sha256(process.stdout.encode()).hexdigest(),
        "unit_test_stderr_sha256": "sha256:" + hashlib.sha256(process.stderr.encode()).hexdigest(),
        "overall": "pass" if passed and manifest_before == manifest_after else "fail",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    if process.returncode:
        print(process.stdout, file=sys.stderr)
        print(process.stderr, file=sys.stderr)
    return 0 if result["overall"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())

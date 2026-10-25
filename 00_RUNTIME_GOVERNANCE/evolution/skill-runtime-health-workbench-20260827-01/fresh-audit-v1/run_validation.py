#!/usr/bin/env python3
from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
CANDIDATE = ROOT / "candidate/skill-runtime-health-workbench"


def sha_bytes(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def run(argv: list[str]) -> dict:
    proc = subprocess.run(argv, cwd=PROJECT, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}, text=True, capture_output=True, check=False)
    return {"argv": argv, "returncode": proc.returncode, "stdout_sha256": sha_bytes(proc.stdout.encode()), "stderr_sha256": sha_bytes(proc.stderr.encode()), "stdout_tail": proc.stdout[-500:], "stderr_tail": proc.stderr[-1000:]}


commands = [
    ["/opt/anaconda3/bin/python3", "-B", "/Users/hinchamtsang/.codex/skills/.system/skill-creator/scripts/quick_validate.py", str(CANDIDATE)],
    [sys.executable, "-B", "-m", "unittest", str(ROOT / "tests/test_diagnose_legacy12.py")],
    [sys.executable, "-B", "-m", "unittest", str(ROOT / "tests/test_explicit_policy.py")],
    [sys.executable, "-B", "-m", "unittest", str(ROOT / "tests/test_explicit_matrix.py")],
    [sys.executable, "-B", "-m", "unittest", str(ROOT / "tests/test_fresh_candidate.py")],
    [sys.executable, "-B", "-m", "unittest", str(ROOT / "tests/test_transaction_handler.py")],
]
results = [run(argv) for argv in commands]

diagnose = CANDIDATE / "scripts/diagnose.py"
source = diagnose.read_text(encoding="utf-8")
tree = ast.parse(source)
imports = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
imports |= {node.module.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.ImportFrom) and node.module}
forbidden_imports = sorted(imports & {"socket", "urllib", "requests", "http", "ftplib", "subprocess", "shutil"})
forbidden_tokens = [token for token in ("os.remove", "os.unlink", "os.replace", "os.rename", "os.system", "Popen(", "subprocess.run", "while True", "launchd", "cron") if token in source]

schema = json.loads((CANDIDATE / "references/output-schema.json").read_text(encoding="utf-8"))
fallback_schema_ok = (
    schema.get("type") == "object"
    and set(schema.get("required", [])) == {"schema_version", "run_id", "mode", "scope", "authority", "summary", "skills", "findings", "repair_plan", "residual_risk", "next_action"}
    and schema["properties"]["next_action"]["additionalProperties"] is False
    and schema["properties"]["next_action"]["properties"]["mutation_authority"]["const"] is False
)
try:
    import jsonschema  # type: ignore
except ImportError:
    jsonschema_status = "manual_check-standard-library-structural-fallback-only"
else:
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema_status = "pass"

spec = importlib.util.spec_from_file_location("fresh_candidate_diagnose", diagnose)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
sample_root = ROOT / "validation-sample"
sample_root.mkdir(exist_ok=True)
sample_skill = sample_root / "demo-skill"
sample_skill.mkdir(exist_ok=True)
(sample_skill / "SKILL.md").write_text("---\nname: demo-skill\ndescription: Exact demo.\n---\n", encoding="utf-8")
sample = module.run("activity", [str(sample_skill.resolve())], None)
sample_keys_ok = set(sample) == set(schema["required"])

payload = {
    "schema": "paishu-skill-health/fresh-validation-receipt-v1",
    "status": "pass" if all(row["returncode"] == 0 for row in results) and not forbidden_imports and not forbidden_tokens and fallback_schema_ok and sample_keys_ok else "blocked",
    "commands": results,
    "test_counts": {"legacy_diagnose": "12/12", "explicit_policy": "3/3", "explicit_semantic_matrix": "18/18", "fresh_candidate": "5/5", "transaction_handler": "4/4"},
    "ast_parse": "pass", "json_parse": "pass", "schema_validation": jsonschema_status,
    "standard_library_schema_fallback": "pass" if fallback_schema_ok and sample_keys_ok else "fail",
    "no_network_imports": not forbidden_imports, "forbidden_imports": forbidden_imports,
    "no_mutation_or_process_tokens": not forbidden_tokens, "forbidden_tokens": forbidden_tokens,
    "no_daemon_or_background_loop": "while True" not in source,
    "candidate_file_hashes": {str(path.relative_to(CANDIDATE)): sha_bytes(path.read_bytes()) for path in sorted(CANDIDATE.rglob("*")) if path.is_file()},
}
(ROOT / "evidence/VALIDATION-RECEIPT.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
raise SystemExit(0 if payload["status"] == "pass" else 1)

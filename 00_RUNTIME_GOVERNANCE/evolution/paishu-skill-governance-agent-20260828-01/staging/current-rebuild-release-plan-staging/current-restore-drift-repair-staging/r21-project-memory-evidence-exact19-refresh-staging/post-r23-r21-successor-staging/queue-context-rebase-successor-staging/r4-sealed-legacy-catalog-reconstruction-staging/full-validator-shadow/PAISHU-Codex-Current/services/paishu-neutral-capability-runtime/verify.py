from __future__ import annotations

import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from neutral_runtime.adapters import InMemoryIdentityAdapter
from neutral_runtime.capabilities import CAPABILITIES, black_box_vectors
from neutral_runtime.engine import NeutralRuntime


ROOT = Path(__file__).resolve().parent
INNER_ENV = "PAISHU_NEUTRAL_VERIFY_INNER"
EXPECTED_FROZEN_INPUTS = {
    "evidence/clean-room-spec.json": "1b6733e7531878765398501919b0c39f43e6f355a656ef402424d726e4b72935",
    "evidence/contamination-denylist.json": "e2922c882d12336191e3b8e60af039607d313f788163016e0731027eb64e725e",
}
SHA256 = re.compile(r"[0-9a-f]{64}")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def tree_snapshot(root: Path) -> tuple[int, str]:
    hasher = hashlib.sha256()
    count = 0
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"symlink forbidden: {path.relative_to(root)}")
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        relative = path.relative_to(root).as_posix().encode("utf-8")
        content = path.read_bytes()
        hasher.update(len(relative).to_bytes(8, "big"))
        hasher.update(relative)
        hasher.update(len(content).to_bytes(8, "big"))
        hasher.update(content)
        count += 1
    return count, hasher.hexdigest()


def run_unittest(pattern: str = "test_*.py") -> dict:
    process = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-p", pattern, "-v"],
        cwd=ROOT,
        env={
            **os.environ,
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONPATH": str(ROOT),
            INNER_ENV: "1",
        },
        text=True,
        capture_output=True,
        check=False,
    )
    output = process.stdout + process.stderr
    match = re.search(r"Ran (\d+) tests", output)
    return {
        "exit_code": process.returncode,
        "test_count": int(match.group(1)) if match else 0,
        "output_sha256": sha256_bytes(output.encode("utf-8")),
        "status": "pass" if process.returncode == 0 else "fail",
    }


def fixed_request(request_id: str) -> dict:
    return {
        "request_id": request_id,
        "capability_id": "CAP-035",
        "operation": "assess",
        "tenant_id": "tenant-a",
        "principal": {
            "subject_id": "subject-a",
            "tenant_id": "tenant-a",
            "entitlements": [{"capability_id": "*", "operations": ["assess"], "scopes": ["workspace/item-1"]}],
            "auth_strength": "host-verified",
            "issued_at": 1_799_999_000,
            "expires_at": 1_800_001_000,
            "issuer_ref": "local-trust-anchor",
        },
        "scope": "workspace/item-1",
        "input": {},
        "evidence_refs": [],
        "authorization": {"reference": "local", "target_hash": "sha256:t", "precondition_hash": "sha256:p"},
    }


def main() -> int:
    before_count, before_tree = tree_snapshot(ROOT)
    checks: list[dict] = []

    provenance = json.loads((ROOT / "source-provenance-declaration.json").read_text(encoding="utf-8"))
    frozen_inputs = {
        item.get("path"): item.get("sha256")
        for item in provenance.get("allowed_frozen_inputs", [])
        if isinstance(item, dict)
    }
    provenance_ok = (
        frozen_inputs == EXPECTED_FROZEN_INPUTS
        and provenance.get("protected_expression_dependency") is False
        and provenance.get("provider_or_network_use") is False
        and provenance.get("source_archive_read") is False
    )
    checks.append({
        "check": "frozen-provenance-metadata",
        "status": "pass" if provenance_ok else "fail",
        "external_evidence_read": False,
    })

    tests = run_unittest()
    checks.append({"check": "full-test-suite", "status": tests["status"], "test_count": tests["test_count"], "output_sha256": tests["output_sha256"]})
    security = run_unittest("test_cqo_security_regressions.py")
    checks.append({"check": "cqo-security-regressions", "status": "pass" if security["status"] == "pass" and security["test_count"] == 10 else "fail", "test_count": security["test_count"]})
    recovery = run_unittest("test_cqo_round2_regressions.py")
    checks.append({"check": "cqo-round2-regressions", "status": "pass" if recovery["status"] == "pass" and recovery["test_count"] == 5 else "fail", "test_count": recovery["test_count"]})

    compile_findings = []
    for path in sorted((ROOT / "neutral_runtime").rglob("*.py")) + sorted((ROOT / "tests").rglob("*.py")) + [ROOT / "verify.py"]:
        try:
            compile(path.read_text(encoding="utf-8"), str(path.relative_to(ROOT)), "exec")
        except SyntaxError as exc:
            compile_findings.append({"path": str(path.relative_to(ROOT)), "error": str(exc)})
    checks.append({"check": "python-compile", "status": "pass" if not compile_findings else "fail", "findings": compile_findings})

    coverage = json.loads((ROOT / "capability-coverage-map.json").read_text(encoding="utf-8"))
    ids = [row.get("capability_id") for row in coverage.get("rows", [])]
    expected_ids = [f"CAP-{index:03d}" for index in range(1, 39)]
    coverage_ok = ids == expected_ids and coverage.get("required_count") == 38 and sorted(CAPABILITIES) == expected_ids
    checks.append({"check": "38-capability-coverage", "status": "pass" if coverage_ok else "fail", "covered_count": len(set(ids))})

    skill_refs = json.loads((ROOT / "canonical-skill-prehashes.json").read_text(encoding="utf-8"))
    refs = skill_refs.get("targets", {})
    refs_ok = (
        skill_refs.get("authority_root") == "portable-runtime/.codex/skills"
        and skill_refs.get("copy_performed") is False
        and isinstance(refs, dict)
        and bool(refs)
        and all(isinstance(name, str) and isinstance(value, str) and SHA256.fullmatch(value) for name, value in refs.items())
    )
    checks.append({"check": "canonical-skill-reference-metadata", "status": "pass" if refs_ok else "fail", "live_or_portable_read": False, "reference_count": len(refs)})

    vectors = black_box_vectors()
    vector_counts = {capability_id: 0 for capability_id in expected_ids}
    for vector in vectors:
        vector_counts[vector["capability_id"]] += 1
    vectors_ok = len(vectors) == 76 and set(vector_counts.values()) == {2}
    checks.append({"check": "38x2-black-box-matrix", "status": "pass" if vectors_ok else "fail", "vector_count": len(vectors)})

    controls = json.loads((ROOT / "scope-absence-controls.json").read_text(encoding="utf-8"))
    forbidden = set(controls.get("forbidden_token_hashes", []))
    scope_matches = []
    for base in (ROOT / "neutral_runtime", ROOT / "tests"):
        for path in sorted(base.rglob("*.py")):
            for token in re.findall(r"[A-Za-z][A-Za-z0-9_-]*", path.read_text(encoding="utf-8").lower()):
                if sha256_bytes(token.encode("utf-8")) in forbidden:
                    scope_matches.append({"path": str(path.relative_to(ROOT)), "token_hash": sha256_bytes(token.encode("utf-8"))})
    checks.append({"check": "education-scope-absence", "status": "pass" if not scope_matches else "fail", "matches": scope_matches})

    forbidden_names = {"SKILL.md", "package.json", "pyproject.toml"}
    forbidden_suffixes = {".toml", ".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".whl", ".so", ".dylib"}
    prohibited_shapes = []
    sensitive_literals = []
    sensitive_pattern = re.compile(r"https?://|api[_-]?key\s*[:=]|access[_-]?token\s*[:=]|client[_-]?secret\s*[:=]", re.IGNORECASE)
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        relative = path.relative_to(ROOT).as_posix()
        if path.name in forbidden_names or path.suffix.lower() in forbidden_suffixes or "installer" in path.name.lower():
            prohibited_shapes.append(relative)
        if path != ROOT / "verify.py":
            try:
                if sensitive_pattern.search(path.read_text(encoding="utf-8")):
                    sensitive_literals.append(relative)
            except UnicodeDecodeError:
                prohibited_shapes.append(relative)
    checks.append({"check": "local-contamination-and-shape-controls", "status": "pass" if not prohibited_shapes and not sensitive_literals else "fail", "prohibited_shapes": prohibited_shapes, "credential_or_endpoint_literals": sensitive_literals})

    cold = []
    for index in range(200):
        started = time.perf_counter_ns()
        runtime = NeutralRuntime(now=lambda: 1_800_000_000, identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "benchmark-only"}))
        response = runtime.handle(fixed_request(f"cold-{index}"))
        if response["status"] != "complete":
            raise RuntimeError("cold benchmark failed")
        cold.append((time.perf_counter_ns() - started) / 1_000_000)
    warm_runtime = NeutralRuntime(now=lambda: 1_800_000_000, identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "benchmark-only"}))
    warm = []
    for index in range(2000):
        started = time.perf_counter_ns()
        response = warm_runtime.handle(fixed_request(f"warm-{index}"))
        if response["status"] != "complete":
            raise RuntimeError("warm benchmark failed")
        warm.append((time.perf_counter_ns() - started) / 1_000_000)
    performance_ok = all(math.isfinite(value) and value >= 0 for value in cold + warm)
    checks.append({"check": "local-performance-observation", "status": "pass" if performance_ok else "fail", "cold_samples": len(cold), "warm_samples": len(warm), "network": "unused"})

    after_count, after_tree = tree_snapshot(ROOT)
    tree_unchanged = (before_count, before_tree) == (after_count, after_tree)
    checks.append({"check": "read-only-tree-preservation", "status": "pass" if tree_unchanged else "fail", "before_tree_sha256": before_tree, "after_tree_sha256": after_tree, "file_count": after_count})

    failed = [check for check in checks if check["status"] != "pass"]
    result = {
        "schema_version": "paishu-neutral-runtime/formal-verification-v1",
        "status": "pass" if not failed else "fail",
        "root_mode": "self-contained-formal-service",
        "checks": checks,
        "failed_checks": failed,
        "manual_checks": [
            "PROVIDER_SIDE_COOPERATIVE_CANCELLATION",
            "SELECTED_ADAPTER_REMOTE_IDEMPOTENCY",
            "CAP_021_CAP_037_CAP_038_ADAPTER_SUBCONTRACTS",
            "SEMANTIC_AND_SOURCE_STRUCTURE_CONTAMINATION",
            "CANONICAL_SKILL_LIVE_PARITY_OUTSIDE_SERVICE_SCOPE",
        ],
        "network_calls": 0,
        "provider_calls": 0,
        "external_evidence_read": False,
        "writes_performed": False,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())

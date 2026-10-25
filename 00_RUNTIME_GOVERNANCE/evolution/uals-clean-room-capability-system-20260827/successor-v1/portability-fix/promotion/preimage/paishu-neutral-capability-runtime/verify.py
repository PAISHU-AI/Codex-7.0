from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

from neutral_runtime.engine import NeutralRuntime
from neutral_runtime.adapters import InMemoryIdentityAdapter
from neutral_runtime.capabilities import black_box_vectors


ROOT = Path(__file__).resolve().parent
SYSTEM_ROOT = ROOT.parents[3]
EVOLUTION_ROOT = ROOT.parent
EVIDENCE_ROOT = EVOLUTION_ROOT / "evidence"
CANDIDATE_ROOT = EVOLUTION_ROOT / "candidate"
RECEIPTS = ROOT / "receipts"

EXPECTED_INPUTS = {
    "clean-room-spec.json": "1b6733e7531878765398501919b0c39f43e6f355a656ef402424d726e4b72935",
    "contamination-denylist.json": "e2922c882d12336191e3b8e60af039607d313f788163016e0731027eb64e725e",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, int(round((len(ordered) - 1) * fraction))))
    return ordered[index]


def tree_files(base: Path, exclusions: set[str] | None = None) -> list[Path]:
    excluded = exclusions or set()
    return [
        path for path in sorted(base.rglob("*"))
        if path.is_file()
        and "__pycache__" not in path.parts
        and not any(part in excluded for part in path.parts)
        and path.name not in excluded
    ]


def tree_digest(base: Path, files: list[Path]) -> str:
    hasher = hashlib.sha256()
    for path in files:
        relative = path.relative_to(base).as_posix().encode("utf-8")
        content = path.read_bytes()
        hasher.update(len(relative).to_bytes(8, "big"))
        hasher.update(relative)
        hasher.update(len(content).to_bytes(8, "big"))
        hasher.update(content)
    return hasher.hexdigest()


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
    RECEIPTS.mkdir(exist_ok=True)
    checks: list[dict] = []

    for name, expected in EXPECTED_INPUTS.items():
        actual = sha256_file(EVIDENCE_ROOT / name)
        checks.append({"check": f"frozen-input:{name}", "status": "pass" if actual == expected else "fail", "expected": expected, "actual": actual})
    if any(item["status"] == "fail" for item in checks):
        write_json(RECEIPTS / "verification-summary.json", {"status": "blocked", "checks": checks})
        return 2

    test_process = subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=ROOT,
        env={**os.environ, "PYTHONPATH": str(ROOT)},
        text=True,
        capture_output=True,
        check=False,
    )
    test_output = test_process.stdout + test_process.stderr
    match = re.search(r"Ran (\d+) tests", test_output)
    test_count = int(match.group(1)) if match else 0
    write_json(RECEIPTS / "test-receipt.json", {
        "schema_version": "paishu-neutral-runtime/test-receipt-v1",
        "command": [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-v"],
        "exit_code": test_process.returncode,
        "test_count": test_count,
        "status": "pass" if test_process.returncode == 0 and test_count > 0 else "fail",
        "output_sha256": sha256_bytes(test_output.encode("utf-8")),
        "output_tail": test_output.splitlines()[-8:],
    })
    checks.append({"check": "full-test-suite", "status": "pass" if test_process.returncode == 0 and test_count > 0 else "fail", "test_count": test_count})
    focused_process = subprocess.run([sys.executable,"-B","-m","unittest","discover","-s","tests","-p","test_cqo_security_regressions.py","-v"],cwd=ROOT,env={**os.environ,"PYTHONPATH":str(ROOT)},text=True,capture_output=True,check=False)
    focused_output=focused_process.stdout+focused_process.stderr
    focused_match=re.search(r"Ran (\d+) tests",focused_output); focused_count=int(focused_match.group(1)) if focused_match else 0
    write_json(RECEIPTS / "cqo-security-repair-receipt.json",{"schema_version":"paishu-neutral-runtime/cqo-security-repair-receipt-v1","exit_code":focused_process.returncode,"test_count":focused_count,"status":"pass" if focused_process.returncode==0 and focused_count==10 else "fail","output_sha256":sha256_bytes(focused_output.encode()),"finding_ids":[f"SEC-BLOCKER-{i:03d}" for i in range(1,8)]+[f"SEC-HIGH-{i:03d}" for i in range(1,6)]})
    checks.append({"check":"cqo-security-repair-focused","status":"pass" if focused_process.returncode==0 and focused_count==10 else "fail","test_count":focused_count})
    r2_process=subprocess.run([sys.executable,"-B","-m","unittest","discover","-s","tests","-p","test_cqo_round2_regressions.py","-v"],cwd=ROOT,env={**os.environ,"PYTHONPATH":str(ROOT)},text=True,capture_output=True,check=False)
    r2_output=r2_process.stdout+r2_process.stderr; r2_match=re.search(r"Ran (\d+) tests",r2_output); r2_count=int(r2_match.group(1)) if r2_match else 0
    write_json(RECEIPTS / "cqo-round2-repair-receipt.json",{"schema_version":"paishu-neutral-runtime/cqo-round2-repair-receipt-v1","status":"pass" if r2_process.returncode==0 and r2_count==5 else "fail","test_count":r2_count,"output_sha256":sha256_bytes(r2_output.encode()),"finding_ids":["SEC-BLOCKER-004-R2","SEC-BLOCKER-TELEMETRY-METADATA-R2","SEC-BLOCKER-TELEMETRY-TIMEOUT-R2","SEC-HIGH-005-R2","SEC-HIGH-RETRY-R2"]})
    checks.append({"check":"cqo-round2-focused","status":"pass" if r2_process.returncode==0 and r2_count==5 else "fail","test_count":r2_count})

    compile_findings = []
    for path in tree_files(ROOT / "neutral_runtime") + tree_files(ROOT / "tests") + [ROOT / "verify.py"]:
        try:
            compile(path.read_text(encoding="utf-8"), str(path), "exec")
        except SyntaxError as exc:
            compile_findings.append({"path": str(path.relative_to(ROOT)), "error": str(exc)})
    checks.append({"check": "python-compile", "status": "pass" if not compile_findings else "fail", "findings": compile_findings})

    coverage = json.loads((ROOT / "capability-coverage-map.json").read_text(encoding="utf-8"))
    ids = [row["capability_id"] for row in coverage["rows"]]
    expected_ids = [f"CAP-{index:03d}" for index in range(1, 39)]
    prehashes = json.loads((ROOT / "canonical-skill-prehashes.json").read_text(encoding="utf-8"))["targets"]
    skill_findings = []
    referenced_skills = sorted({skill for row in coverage["rows"] for skill in row["existing_skills"]})
    for skill in referenced_skills:
        target = SYSTEM_ROOT / "portable-runtime" / ".codex" / "skills" / skill / "SKILL.md"
        expected_hash = prehashes.get(skill)
        actual_hash = sha256_file(target) if target.is_file() else None
        if actual_hash != expected_hash:
            skill_findings.append({"skill": skill, "expected": expected_hash, "actual": actual_hash})
    coverage_status = ids == expected_ids and not skill_findings and coverage["required_count"] == 38
    coverage_receipt = {
        "schema_version": "paishu-neutral-runtime/capability-coverage-receipt-v1",
        "required_count": 38,
        "covered_count": len(set(ids)),
        "ordered_ids_exact": ids == expected_ids,
        "duplicate_ids": sorted({capability_id for capability_id in ids if ids.count(capability_id) > 1}),
        "missing_ids": sorted(set(expected_ids) - set(ids)),
        "referenced_skill_count": len(referenced_skills),
        "canonical_skill_hash_findings": skill_findings,
        "candidate_skill_count": 0,
        "operational_execution_claim": False,
        "claim_boundary": coverage["claim_boundary"],
        "status": "pass" if coverage_status else "fail",
    }
    write_json(RECEIPTS / "capability-coverage-receipt.json", coverage_receipt)
    checks.append({"check": "38-capability-coverage", "status": coverage_receipt["status"]})
    vectors = black_box_vectors()
    vector_counts = {f"CAP-{index:03d}": 0 for index in range(1, 39)}
    for vector in vectors:
        vector_counts[vector["capability_id"]] += 1
    vector_status = len(vectors) == 76 and set(vector_counts.values()) == {2}
    write_json(RECEIPTS / "black-box-matrix-receipt.json", {
        "schema_version": "paishu-neutral-runtime/black-box-matrix-receipt-v1",
        "capability_count": len(vector_counts),
        "vector_count": len(vectors),
        "minimum_vectors_per_capability": min(vector_counts.values()),
        "vectors_per_capability": vector_counts,
        "test_binding": "tests/test_capability_matrix.py",
        "claim_boundary": "shared-core envelope and authorization vectors only; not capability-specific domain execution",
        "status": "pass" if vector_status else "fail",
    })
    checks.append({"check": "38x2-black-box-matrix", "status": "pass" if vector_status else "fail"})

    controls = json.loads((ROOT / "scope-absence-controls.json").read_text(encoding="utf-8"))
    forbidden_hashes = set(controls["forbidden_token_hashes"])
    scope_matches = []
    for base in (ROOT / "neutral_runtime", ROOT / "tests"):
        for path in sorted(base.rglob("*.py")):
            for token in re.findall(r"[A-Za-z][A-Za-z0-9_-]*", path.read_text(encoding="utf-8").lower()):
                digest = sha256_bytes(token.encode("utf-8"))
                if digest in forbidden_hashes:
                    scope_matches.append({"path": str(path.relative_to(ROOT)), "token_hash": digest})
    write_json(RECEIPTS / "scope-absence-receipt.json", {
        "schema_version": "paishu-neutral-runtime/scope-absence-receipt-v1",
        "method": controls["method"],
        "forbidden_token_count": len(forbidden_hashes),
        "matches": scope_matches,
        "status": "pass" if not scope_matches else "fail",
    })
    checks.append({"check": "scope-absence-negative-controls", "status": "pass" if not scope_matches else "fail"})

    denylist = json.loads((EVIDENCE_ROOT / "contamination-denylist.json").read_text(encoding="utf-8"))
    source_hashes = set(denylist["source_exact_hashes"]) | {denylist["source_archive_sha256"]}
    scan_files = tree_files(ROOT, {"receipts", "implementation-manifest.json", "implementation-closeout.json"}) + tree_files(CANDIDATE_ROOT)
    exact_matches = [str(path) for path in scan_files if sha256_file(path) in source_hashes]
    prohibited_shapes = []
    binary_suffixes = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".whl", ".so", ".dylib"}
    for path in scan_files:
        relative = path.relative_to(EVOLUTION_ROOT).as_posix()
        lowered = relative.lower()
        if path.name == "SKILL.md" or path.suffix.lower() in binary_suffixes or path.suffix.lower() == ".toml" or "installer" in lowered:
            prohibited_shapes.append(relative)
    sensitive_literal_findings = []
    literal_pattern = re.compile(r"https?://|api[_-]?key\s*[:=]|access[_-]?token\s*[:=]|client[_-]?secret\s*[:=]", re.IGNORECASE)
    for path in scan_files:
        if path == ROOT / "verify.py":
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if literal_pattern.search(text):
            sensitive_literal_findings.append(str(path.relative_to(EVOLUTION_ROOT)))
    contamination_status = "pass" if not exact_matches and not prohibited_shapes and not sensitive_literal_findings else "fail"
    contamination_receipt = {
        "schema_version": "paishu-neutral-runtime/contamination-scan-receipt-v1",
        "denylist_sha256": EXPECTED_INPUTS["contamination-denylist.json"],
        "pattern_classes_checked": denylist["pattern_classes"],
        "embedded_protected_pattern_count": 0,
        "exact_hash_matches": exact_matches,
        "prohibited_shape_findings": prohibited_shapes,
        "credential_endpoint_literal_findings": sensitive_literal_findings,
        "semantic_phrase_and_structure_review": "manual_check",
        "manual_check_reason": "denylist embeds no protected text; semantic phrase fingerprints and structure similarity require an independent reviewer",
        "automated_status": contamination_status,
    }
    write_json(RECEIPTS / "contamination-scan-receipt.json", contamination_receipt)
    checks.append({"check": "contamination-automated-scan", "status": contamination_status})

    cold_ms = []
    for index in range(200):
        started = time.perf_counter_ns()
        runtime = NeutralRuntime(now=lambda: 1_800_000_000, identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "benchmark-only"}))
        response = runtime.handle(fixed_request(f"cold-{index}"))
        if response["status"] != "complete":
            raise RuntimeError("cold benchmark request failed")
        cold_ms.append((time.perf_counter_ns() - started) / 1_000_000)
    warm_runtime = NeutralRuntime(now=lambda: 1_800_000_000, identity_adapter=InMemoryIdentityAdapter({"local-trust-anchor": "benchmark-only"}))
    warm_ms = []
    for index in range(2000):
        started = time.perf_counter_ns()
        response = warm_runtime.handle(fixed_request(f"warm-{index}"))
        if response["status"] != "complete":
            raise RuntimeError("warm benchmark request failed")
        warm_ms.append((time.perf_counter_ns() - started) / 1_000_000)
    performance_receipt = {
        "schema_version": "paishu-neutral-runtime/local-performance-receipt-v1",
        "environment": {"platform": platform.platform(), "python": platform.python_version(), "network": "unused", "adapter_mode": "deterministic-local-identity-only"},
        "method": "perf_counter_ns around one validated CAP-035 assess request",
        "cold": {"samples": len(cold_ms), "p50_ms": percentile(cold_ms, .50), "p95_ms": percentile(cold_ms, .95), "p99_ms": percentile(cold_ms, .99)},
        "warm": {"samples": len(warm_ms), "p50_ms": percentile(warm_ms, .50), "p95_ms": percentile(warm_ms, .95), "p99_ms": percentile(warm_ms, .99)},
        "claims_boundary": "local host observation only; not a production SLO or external-adapter benchmark",
        "status": "observed",
    }
    write_json(RECEIPTS / "local-performance-receipt.json", performance_receipt)
    checks.append({"check": "local-cold-warm-performance-receipt", "status": "pass"})

    payload_files = tree_files(ROOT, {"receipts", "implementation-manifest.json", "implementation-closeout.json", "repair-round-1.json", "repair-round-2.json"})
    payload_inventory = {path.relative_to(ROOT).as_posix(): sha256_file(path) for path in payload_files}
    manifest = {
        "schema_version": "paishu-neutral-runtime/implementation-manifest-v1",
        "artifact_type": "project-level-runtime-core",
        "is_skill": False,
        "is_route": False,
        "active_route_preserved": "PAISHU Source Route",
        "candidate_skill_targets": [],
        "payload_file_count": len(payload_inventory),
        "payload_tree_sha256": tree_digest(ROOT, payload_files),
        "payload_files": payload_inventory,
        "receipts": sorted(path.name for path in RECEIPTS.glob("*.json")),
        "runtime_mutation_performed": False,
    }
    write_json(ROOT / "implementation-manifest.json", manifest)
    candidate_manifest_path=CANDIDATE_ROOT / "candidate-manifest.json"
    candidate_manifest=json.loads(candidate_manifest_path.read_text(encoding="utf-8"))
    candidate_manifest["implementation_payload_tree_sha256"]=manifest["payload_tree_sha256"]
    candidate_manifest["frozen_bindings"].update({"round2_review_sha256":"25d22d65c2dbef78b655a355357b7d140f80e1c584295cf61e0d7e704311bc59","round2_security_sha256":"20870819900b194bd245a7c57f4654482e4521fbd6fc947d7956da38cd697705","round2_probe_sha256":"73c0f7f67e59f6804739752c23688ac9d692cfc19730193de44a36e18ce26d6f"})
    write_json(candidate_manifest_path,candidate_manifest)
    candidate_files = tree_files(CANDIDATE_ROOT)
    write_json(RECEIPTS / "candidate-tree-receipt.json", {
        "schema_version": "paishu-neutral-runtime/candidate-tree-receipt-v1",
        "file_count": len(candidate_files),
        "tree_sha256": tree_digest(CANDIDATE_ROOT, candidate_files),
        "files": {path.relative_to(CANDIDATE_ROOT).as_posix(): sha256_file(path) for path in candidate_files},
        "candidate_skill_targets": [],
        "status": "pass",
    })
    write_json(RECEIPTS / "skill-trigger-overlap-receipt.json", {
        "schema_version": "paishu-neutral-runtime/skill-trigger-overlap-receipt-v1",
        "candidate_skill_count": 0,
        "candidate_skill_targets": [],
        "trigger_check": "not_applicable",
        "overlap_check": "not_applicable",
        "reason": "no Skill candidate was staged; all proven gaps are project-level core mechanisms",
        "status": "pass",
    })

    failed = [item for item in checks if item["status"] != "pass"]
    summary = {
        "schema_version": "paishu-neutral-runtime/verification-summary-v1",
        "status": "pass" if not failed else "fail",
        "checks": checks,
        "failed_checks": failed,
        "manual_checks": [
            "BACKING_STORE_ADAPTER_UNSELECTED",
            "TELEMETRY_SINK_ADAPTER_UNSELECTED",
            "EXTERNAL_RELAY_CONTRACT_UNSELECTED",
            "CAPABILITY_SPECIFIC_EXECUTION_OUTSIDE_SHARED_CORE"
        ],
    }
    write_json(RECEIPTS / "verification-summary.json", summary)
    closeout = {
        "schema_version": "paishu-neutral-runtime/implementation-closeout-v1",
        "status": "partial" if not failed else "blocked",
        "implemented": [
            "closed request and response contracts",
            "trusted identity and tenant enforcement",
            "default-deny scope authorization",
            "model gateway with budget privacy cache and bounded timeout",
            "user tenant global budget accounting",
            "privacy-safe tenant cache",
            "localization registry and feature flags",
            "PII redaction and egress gate",
            "opt-in telemetry interface",
            "audit and recovery",
            "disabled-by-default provider and store interfaces",
            "38-capability registry and ownership map"
            ,"atomic idempotency, rate limiting, circuit breaking, trusted authority and late-result quarantine"
        ],
        "tested": [
            "unit", "contract", "integration", "end-to-end", "security", "load", "recovery", "scope absence", "automated contamination", "local cold and warm timing"
        ],
        "specified": ["LLM golden-set and judge-calibration design with no model results","38 capability-specific workflows remain mapped to existing owners and are not claimed as executed by this shared core"],
        "manual_check": summary["manual_checks"],
        "candidate_skill_targets": [],
        "new_skill_count": 0,
        "portable_write_performed": False,
        "live_write_performed": False,
        "current_write_performed": False,
        "provider_call_performed": False,
        "runtime_mutation_performed": False,
        "validation_summary_sha256": sha256_file(RECEIPTS / "verification-summary.json"),
        "implementation_payload_tree_sha256": manifest["payload_tree_sha256"],
    }
    write_json(ROOT / "implementation-closeout.json", closeout)
    repair={"schema_version":"paishu-neutral-runtime/repair-round-1-v1","status":"candidate_ready_for_cqo_re_review" if not failed else "blocked","old_payload_tree_sha256":"14e7294c0bf54e7417623be392a7146f3ebf7f4bdc974f11499456aa5816dccb","new_payload_tree_sha256":manifest["payload_tree_sha256"],"finding_ids":[f"SEC-BLOCKER-{i:03d}" for i in range(1,8)]+[f"SEC-HIGH-{i:03d}" for i in range(1,6)],"focused_result":{"count":focused_count,"status":"pass" if focused_process.returncode==0 else "fail","receipt_sha256":sha256_file(RECEIPTS / "cqo-security-repair-receipt.json")},"full_result":{"count":test_count,"status":"pass" if test_process.returncode==0 else "fail","receipt_sha256":sha256_file(RECEIPTS / "test-receipt.json")},"verification_summary_sha256":sha256_file(RECEIPTS / "verification-summary.json"),"candidate_manifest_sha256":sha256_file(candidate_manifest_path),"promotion_performed":False,"next_safe_action":"independent CQO re-review"}
    write_json(ROOT / "repair-round-1.json",repair)
    repair2={"schema_version":"paishu-neutral-runtime/repair-round-2-v1","status":"candidate_ready_for_independent_cqo_round3" if not failed else "blocked","old_payload_tree_sha256":"5e8c6b2eef8c1221df6f282b37b79b17774abc728ac687e745736d422609a412","new_payload_tree_sha256":manifest["payload_tree_sha256"],"finding_ids":["SEC-BLOCKER-004-R2","SEC-BLOCKER-TELEMETRY-METADATA-R2","SEC-BLOCKER-TELEMETRY-TIMEOUT-R2","SEC-HIGH-005-R2","SEC-HIGH-RETRY-R2"],"focused_result":{"count":r2_count,"status":"pass" if r2_process.returncode==0 else "fail","receipt_sha256":sha256_file(RECEIPTS / "cqo-round2-repair-receipt.json")},"full_result":{"count":test_count,"status":"pass" if test_process.returncode==0 else "fail","receipt_sha256":sha256_file(RECEIPTS / "test-receipt.json")},"retry_manual_check":"closed_by_retryable-only bounded controller; production adapter taxonomy remains adapter validation work","verification_summary_sha256":sha256_file(RECEIPTS / "verification-summary.json"),"candidate_manifest_sha256":sha256_file(candidate_manifest_path),"promotion_performed":False,"next_safe_action":"independent CQO Round 3"}
    write_json(ROOT / "repair-round-2.json",repair2)
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())

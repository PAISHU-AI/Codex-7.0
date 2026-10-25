#!/usr/bin/env python3
"""Validate the bounded PAISHU PAI-zong-NB technical Skill completion.

This validator is deliberately local and read-only. It verifies the frozen
source snapshot, the 50-row clean-room absorption matrix, the three new
explicit-only owners, the five extended owners, and the focused unit tests.
It does not install packages, import vendor frameworks, call providers, or
mutate either the source tree or a runtime mirror.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True


PROJECT = Path(__file__).resolve().parents[1]
PORTABLE = PROJECT / "portable-runtime/.codex/skills"
MATRIX = PROJECT / "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_ABSORPTION_MATRIX.json"
EVALUATION = PROJECT / "00_RUNTIME_GOVERNANCE/evals/pai-zong-nb-technical-skill-completion/evaluation-manifest.json"
INDEX = PORTABLE / "yonghu-preferences/user-skills/installed-professional-skills-index.md"
DEFAULT_SOURCE = Path("/Users/hinchamtsang/Desktop/PAI-zong-NB")
EXPECTED_SOURCE_HASH = "sha256:56b4ef88a35271dcfae145479982136dfcd5b09842ae6f37d69a73b6f2771f63"
EXPECTED_NEW_OWNERS = {
    "llm-training-workbench": "validate_llm_training_plan.py",
    "structured-output-workbench": "validate_structured_output_plan.py",
    "vector-retrieval-workbench": "validate_vector_retrieval_plan.py",
}
EXPECTED_EXTENSIONS = {
    "latency-critical-systems": "references/llm-inference-performance.md",
    "cloud-foundation-workbench": "references/gpu-compute-adapters.md",
    "multimodal-architecture-analyst": "references/model-evidence-recipes.md",
    "auto-video-editing": "references/local-asr-adapter.md",
    "agent-product-delivery-lead": "references/dspy-optimization-evaluation.md",
}
EXPECTED_REJECTS = {"obliteratus", "stable-diffusion-image-generation"}
EXPECTED_TECHNICAL = {
    "axolotl",
    "chroma",
    "clip",
    "distributed-llm-pretraining-torchtitan",
    "dspy",
    "faiss",
    "fine-tuning-with-trl",
    "guidance",
    "huggingface-accelerate",
    "huggingface-tokenizers",
    "instructor",
    "lambda-labs-gpu-cloud",
    "llava",
    "llm-training",
    "modal-serverless-gpu",
    "obliteratus",
    "optimizing-attention-flash",
    "outlines",
    "peft-fine-tuning",
    "pinecone",
    "pytorch-fsdp",
    "pytorch-lightning",
    "qdrant-vector-search",
    "simpo-training",
    "slime-rl-training",
    "sparse-autoencoder-training",
    "stable-diffusion-image-generation",
    "tensorrt-llm",
    "unsloth",
    "whisper",
}


def load_json(path: Path, errors: list[str]) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        errors.append(f"invalid-json:{path.relative_to(PROJECT)}:{exc}")
        return {}


def normalized_source_hash(root: Path) -> tuple[str, int]:
    """Hash a path-sorted per-file SHA-256 manifest without touching source."""
    rows: list[tuple[str, str]] = []
    for path in root.rglob("*"):
        if not path.is_file() or path.name == ".DS_Store":
            continue
        relative = path.relative_to(root).as_posix()
        file_hash = hashlib.sha256(path.read_bytes()).hexdigest()
        rows.append((relative, f"{file_hash}  ./{relative}\n"))
    payload = "".join(line for _, line in sorted(rows)).encode("utf-8")
    return "sha256:" + hashlib.sha256(payload).hexdigest(), len(rows)


def validate_matrix(errors: list[str]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    data = load_json(MATRIX, errors)
    rows = data.get("rows", []) if isinstance(data, dict) else []
    if not isinstance(rows, list):
        errors.append("matrix-rows-not-list")
        rows = []
    if data.get("schema_version") != "paishu-ceo-agent/pai-zong-nb-absorption-matrix-v1":
        errors.append("matrix-schema-mismatch")
    if data.get("active_route") != "PAISHU Source Route":
        errors.append("matrix-route-mismatch")
    if data.get("source_bytes_copied") is not False:
        errors.append("matrix-must-confirm-no-source-bytes-copied")
    if len(rows) != 50 or data.get("entry_count") != 50:
        errors.append(f"matrix-entry-count:{len(rows)}")
    batches = Counter(str(row.get("batch")) for row in rows if isinstance(row, dict))
    if batches != Counter({"technical-30": 30, "prior-absorbed": 19, "governed-knowledge": 1}):
        errors.append(f"matrix-batch-counts:{dict(batches)}")

    ids = [str(row.get("id")) for row in rows if isinstance(row, dict)]
    if len(ids) != len(set(ids)):
        errors.append("matrix-duplicate-id")
    technical = [row for row in rows if isinstance(row, dict) and row.get("batch") == "technical-30"]
    names = [str(row.get("source_name")) for row in technical]
    if set(names) != EXPECTED_TECHNICAL or len(names) != len(set(names)):
        errors.append("technical-source-name-accounting-mismatch")
    dispositions = Counter(
        "reject" if str(row.get("final_disposition", "")).startswith("rejected") else str(row.get("final_disposition"))
        for row in technical
    )
    expected_dispositions = Counter({"absorbed": 25, "installed-owner-authorized": 3, "reject": 2})
    if dispositions != expected_dispositions:
        errors.append(f"technical-dispositions:{dict(dispositions)}")
    rejected = {
        str(row.get("source_name"))
        for row in technical
        if str(row.get("final_disposition", "")).startswith("rejected")
    }
    if rejected != EXPECTED_REJECTS:
        errors.append(f"technical-reject-set:{sorted(rejected)}")

    for row in rows:
        if not isinstance(row, dict):
            errors.append("matrix-row-not-object")
            continue
        for field in ("source_name", "owner", "reference_path", "executable_artifact_or_test", "final_disposition"):
            if not isinstance(row.get(field), str) or not row[field]:
                errors.append(f"matrix-missing-field:{row.get('id')}:{field}")
        for field in ("reference_path", "executable_artifact_or_test"):
            value = row.get(field)
            if isinstance(value, str) and not (PROJECT / value).is_file():
                errors.append(f"matrix-artifact-missing:{row.get('id')}:{value}")
    return data if isinstance(data, dict) else {}, technical


def validate_evaluation(errors: list[str], technical: list[dict[str, Any]]) -> dict[str, Any]:
    data = load_json(EVALUATION, errors)
    if data.get("schema_version") != "paishu-ceo-agent/direct-skill-intake-evaluation-v1":
        errors.append("evaluation-schema-mismatch")
    if data.get("candidate_basis") != "explicit-user-requested-bounded-intake":
        errors.append("evaluation-candidate-basis-mismatch")
    if data.get("repetition_status") != "not-applicable":
        errors.append("evaluation-repetition-status-must-be-honest")
    if data.get("automated_candidate_count_observed") != 0:
        errors.append("evaluation-automated-candidate-count-mismatch")
    source = data.get("source", {})
    if source.get("normalized_manifest_sha256") != EXPECTED_SOURCE_HASH:
        errors.append("evaluation-source-hash-mismatch")
    names = source.get("names", [])
    if set(names) != EXPECTED_TECHNICAL or len(names) != 30:
        errors.append("evaluation-source-name-set-mismatch")
    architecture = data.get("candidate_architecture", {})
    if set(architecture.get("new_explicit_only_owners", [])) != set(EXPECTED_NEW_OWNERS):
        errors.append("evaluation-new-owner-set-mismatch")
    if not EXPECTED_REJECTS.issubset(
        {str(row.get("source_name")) for row in technical if str(row.get("final_disposition", "")).startswith("rejected")}
    ):
        errors.append("evaluation-reject-boundary-mismatch")
    if data.get("frozen_before_candidate_edit") is not True:
        errors.append("evaluation-was-not-frozen-before-edit")
    scoring = data.get("scoring", {})
    if scoring.get("baseline_score") != 8 or scoring.get("candidate_required_score") != 44:
        errors.append("evaluation-score-contract-mismatch")
    cases = data.get("cases", [])
    if not isinstance(cases, list) or len(cases) != 44:
        errors.append(f"frozen-case-count:{len(cases) if isinstance(cases, list) else 'invalid'}")
    case_ids = [case.get("id") for case in cases if isinstance(case, dict)]
    if len(case_ids) != len(set(case_ids)):
        errors.append("duplicate-frozen-case-id")
    return data if isinstance(data, dict) else {}


def validate_new_owners(errors: list[str]) -> dict[str, dict[str, int]]:
    summaries: dict[str, dict[str, int]] = {}
    for owner, validator_name in sorted(EXPECTED_NEW_OWNERS.items()):
        root = PORTABLE / owner
        required = [
            root / "SKILL.md",
            root / "LICENSE",
            root / "agents/openai.yaml",
            root / "evals/cases.json",
            root / "references/source-attribution.md",
            root / "references/output-contract.md",
            root / f"scripts/{validator_name}",
        ]
        for path in required:
            if not path.is_file():
                errors.append(f"new-owner-required-file-missing:{owner}:{path.relative_to(root)}")
        tests = sorted((root / "tests").glob("test_*.py")) if (root / "tests").is_dir() else []
        if not tests:
            errors.append(f"new-owner-tests-missing:{owner}")
        skill_text = (root / "SKILL.md").read_text(encoding="utf-8", errors="ignore") if (root / "SKILL.md").is_file() else ""
        if not re.search(rf"^name:\s*{re.escape(owner)}\s*$", skill_text, re.MULTILINE):
            errors.append(f"new-owner-frontmatter-name:{owner}")
        if not re.search(r"^\s*active_route:\s*[\"']?PAISHU Source Route[\"']?\s*$", skill_text, re.MULTILINE):
            errors.append(f"new-owner-route:{owner}")
        yaml_text = (root / "agents/openai.yaml").read_text(encoding="utf-8", errors="ignore") if (root / "agents/openai.yaml").is_file() else ""
        if not re.search(r"^\s*allow_implicit_invocation:\s*false\s*$", yaml_text, re.MULTILINE):
            errors.append(f"new-owner-not-explicit-only:{owner}")
        if f"${owner}" not in yaml_text:
            errors.append(f"new-owner-default-prompt-missing-token:{owner}")

        evals = load_json(root / "evals/cases.json", errors)
        if not isinstance(evals, list):
            evals = []
        risk_cases = sum(
            1 for case in evals if isinstance(case, dict) and case.get("type") in {"negative", "adversarial"}
        )
        if len(evals) < 6 or risk_cases < 3:
            errors.append(f"new-owner-eval-floor:{owner}:{len(evals)}:{risk_cases}")
        summaries[owner] = {"eval_cases": len(evals), "risk_cases": risk_cases, "test_files": len(tests)}
    return summaries


def validate_extensions(errors: list[str]) -> None:
    for owner, reference in EXPECTED_EXTENSIONS.items():
        root = PORTABLE / owner
        reference_path = root / reference
        if not reference_path.is_file():
            errors.append(f"extension-reference-missing:{owner}:{reference}")
            continue
        skill_path = root / "SKILL.md"
        text = skill_path.read_text(encoding="utf-8", errors="ignore") if skill_path.is_file() else ""
        if Path(reference).name not in text:
            errors.append(f"extension-link-missing:{owner}:{Path(reference).name}")

    semantic_markers = {
        PORTABLE / "design-review/SKILL.md": "novice-resistance hypothesis",
        PORTABLE / "18-desktop-app/SKILL.md": "native-module ABI",
    }
    for path, marker in semantic_markers.items():
        text = path.read_text(encoding="utf-8", errors="ignore") if path.is_file() else ""
        if marker.lower() not in text.lower():
            errors.append(f"prior-absorption-marker-missing:{path.relative_to(PROJECT)}:{marker}")


def validate_index_and_rejects(errors: list[str]) -> None:
    index = INDEX.read_text(encoding="utf-8", errors="ignore") if INDEX.is_file() else ""
    for owner in EXPECTED_NEW_OWNERS:
        if f"`{owner}`" not in index:
            errors.append(f"installed-index-missing:{owner}")
    for rejected in EXPECTED_REJECTS:
        if (PORTABLE / rejected).exists():
            errors.append(f"rejected-owner-present:{rejected}")
        for skill_md in PORTABLE.glob("*/SKILL.md"):
            text = skill_md.read_text(encoding="utf-8", errors="ignore")
            if re.search(rf"^name:\s*[\"']?{re.escape(rejected)}[\"']?\s*$", text, re.MULTILINE):
                errors.append(f"rejected-skill-active:{rejected}:{skill_md.parent.name}")


def run_focused_tests(errors: list[str]) -> dict[str, Any]:
    suites: dict[str, Any] = {}
    total = 0
    for owner in sorted(EXPECTED_NEW_OWNERS):
        root = PORTABLE / owner
        command = [sys.executable, "-m", "unittest", "discover", "-s", str(root / "tests"), "-p", "test_*.py"]
        environment = os.environ.copy()
        environment["PYTHONDONTWRITEBYTECODE"] = "1"
        completed = subprocess.run(command, cwd=root, env=environment, text=True, capture_output=True, check=False)
        combined = completed.stdout + completed.stderr
        match = re.search(r"Ran\s+(\d+)\s+tests?", combined)
        count = int(match.group(1)) if match else 0
        total += count
        suites[owner] = {"ok": completed.returncode == 0, "tests": count}
        if completed.returncode != 0:
            errors.append(f"focused-tests-failed:{owner}:{combined[-500:].strip()}")
        if count < 6:
            errors.append(f"focused-test-floor:{owner}:{count}")
    suites["total"] = total
    if total < 18:
        errors.append(f"focused-test-total:{total}")
    return suites


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--skip-tests", action="store_true", help="Only for structural diagnostics; release validation must not use it.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    errors: list[str] = []
    matrix, technical = validate_matrix(errors)
    evaluation = validate_evaluation(errors, technical)
    owners = validate_new_owners(errors)
    validate_extensions(errors)
    validate_index_and_rejects(errors)

    source_hash = "unavailable"
    source_file_count = 0
    if not args.source_root.is_dir():
        errors.append(f"source-root-missing:{args.source_root}")
    else:
        source_hash, source_file_count = normalized_source_hash(args.source_root)
        if source_hash != EXPECTED_SOURCE_HASH:
            errors.append(f"source-hash-drift:{source_hash}")
        source_skill_count = sum(1 for path in args.source_root.rglob("SKILL.md") if path.is_file())
        if source_skill_count != 364:
            errors.append(f"source-skill-count:{source_skill_count}")

    tests: dict[str, Any] = {"skipped": True}
    if not args.skip_tests:
        tests = run_focused_tests(errors)

    result = {
        "ok": not errors,
        "source": {
            "read_only": True,
            "normalized_manifest_sha256": source_hash,
            "file_count": source_file_count,
        },
        "matrix": {
            "entry_count": matrix.get("entry_count"),
            "technical_batch_count": len(technical),
            "source_bytes_copied": matrix.get("source_bytes_copied"),
        },
        "evaluation": {
            "id": evaluation.get("evaluation_id"),
            "candidate_basis": evaluation.get("candidate_basis"),
            "automated_candidate_count_observed": evaluation.get("automated_candidate_count_observed"),
        },
        "new_owners": owners,
        "focused_tests": tests,
        "external_actions_executed": False,
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())

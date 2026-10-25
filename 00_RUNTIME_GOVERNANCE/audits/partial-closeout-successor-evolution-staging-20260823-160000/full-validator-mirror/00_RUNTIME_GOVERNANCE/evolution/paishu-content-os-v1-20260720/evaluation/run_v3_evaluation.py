#!/usr/bin/env python3
"""Run the frozen PAISHU Content OS v3 production-system evaluation."""

from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path
from typing import Any, Callable


MANIFEST_SCHEMA = "paishu-content-os/frozen-evaluation-v3"
RESULT_SCHEMA = "paishu-content-os/v3-evaluation-result-v1"
ENGINE_RESULT_SCHEMA = "paishu-content-engine-result/v1"


class EvaluationError(RuntimeError):
    """Raised when the frozen evaluation cannot be executed faithfully."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise EvaluationError(message)


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise EvaluationError(f"cannot read JSON {path}: {exc}") from exc


def file_sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def normalized_tree(path: Path) -> tuple[str, int]:
    rows: list[tuple[str, str]] = []
    for item in path.rglob("*"):
        if (
            item.is_file()
            and item.name != ".DS_Store"
            and "__pycache__" not in item.parts
            and item.suffix not in {".pyc", ".pyo"}
        ):
            relative = item.relative_to(path).as_posix()
            rows.append((relative, hashlib.sha256(item.read_bytes()).hexdigest()))
    payload = "".join(
        f"{digest}  ./{relative}\n" for relative, digest in sorted(rows)
    ).encode()
    return "sha256:" + hashlib.sha256(payload).hexdigest(), len(rows)


def import_engine(candidate: Path) -> Any:
    script = candidate / "scripts" / "validate_content_os.py"
    require(script.is_file(), "candidate validator is missing")
    spec = importlib.util.spec_from_file_location("content_os_v3_candidate", script)
    require(spec is not None and spec.loader is not None, "cannot load candidate validator")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def result_case(case_id: str, passed: bool, detail: str) -> dict[str, Any]:
    return {"id": case_id, "passed": bool(passed), "detail": detail}


def call_accepts(function: Callable[[Any], Any] | None, value: Any) -> tuple[bool, str]:
    if function is None:
        return False, "validate_engine_result is unavailable"
    try:
        function(value)
        return True, "accepted"
    except Exception as exc:  # deterministic candidate rejection evidence
        return False, f"rejected:{type(exc).__name__}"


def call_rejects(function: Callable[[Any], Any] | None, value: Any) -> tuple[bool, str]:
    accepted, detail = call_accepts(function, value)
    return (not accepted), ("rejected" if not accepted else f"unexpected:{detail}")


def score_all(cases: list[dict[str, Any]], weight: int) -> int:
    return weight if cases and all(item["passed"] for item in cases) else 0


def parse_policy(candidate: Path) -> tuple[bool, str]:
    policy = candidate / "agents" / "openai.yaml"
    if not policy.is_file() or policy.is_symlink():
        return False, "agents/openai.yaml missing"
    text = policy.read_text(encoding="utf-8")
    required = (
        "policy:",
        "allow_implicit_invocation: false",
        "$paishu-content-production-engine",
    )
    if not all(marker in text for marker in required):
        return False, "explicit-only policy markers incomplete"
    if "allow_implicit_invocation: true" in text:
        return False, "implicit invocation enabled"
    return True, "explicit-only policy present"


def schema_checks(
    candidate: Path,
    dimensions: list[str],
    statuses: list[str],
) -> tuple[list[dict[str, Any]], dict[str, Any] | None, dict[str, Any] | None]:
    schema_path = candidate / "contracts" / "paishu-content-engine-result-v1.schema.json"
    example_path = candidate / "examples" / "content-engine-result.valid.json"
    cases: list[dict[str, Any]] = []
    schema: dict[str, Any] | None = None
    example: dict[str, Any] | None = None
    if schema_path.is_file():
        try:
            loaded = load_json(schema_path)
            schema = loaded if isinstance(loaded, dict) else None
        except EvaluationError:
            schema = None
    required_fields = {
        "schema_version",
        "job_id",
        "vertical_id",
        "primary_owner",
        "quality_tier",
        "release_status",
        "hard_blockers",
        "dimension_scores",
        "total_score",
        "highest_leverage_repair",
        "invariants",
        "content_payload",
        "return_to",
    }
    shape_ok = bool(
        schema
        and schema.get("$schema") == "https://json-schema.org/draft/2020-12/schema"
        and schema.get("$id") == ENGINE_RESULT_SCHEMA
        and schema.get("additionalProperties") is False
        and set(schema.get("required", [])) == required_fields
        and set(
            schema.get("properties", {})
            .get("release_status", {})
            .get("enum", [])
        )
        == set(statuses)
        and set(
            schema.get("properties", {})
            .get("dimension_scores", {})
            .get("properties", {})
        )
        == set(dimensions)
    )
    cases.append(result_case("P02_RESULT_SCHEMA_CLOSED", shape_ok, "closed Draft 2020-12 result schema" if shape_ok else "result schema missing or incomplete"))
    external_ok = False
    if schema is not None:
        try:
            from jsonschema import Draft202012Validator

            Draft202012Validator.check_schema(schema)
            external_ok = True
        except Exception:
            external_ok = False
    cases.append(result_case("P03_RESULT_SCHEMA_DRAFT_2020_12", external_ok, "Draft202012Validator accepted schema" if external_ok else "external schema validation failed"))
    if example_path.is_file():
        try:
            loaded_example = load_json(example_path)
            example = loaded_example if isinstance(loaded_example, dict) else None
        except EvaluationError:
            example = None
    example_schema_ok = False
    if schema is not None and example is not None:
        try:
            from jsonschema import Draft202012Validator

            Draft202012Validator(schema).validate(example)
            example_schema_ok = True
        except Exception:
            example_schema_ok = False
    cases.append(result_case("P04_RESULT_EXAMPLE_SCHEMA_VALID", example_schema_ok, "valid example conforms" if example_schema_ok else "valid example missing or invalid"))
    return cases, schema, example


def ready_standard(example: dict[str, Any], dimensions: list[str]) -> dict[str, Any]:
    value = copy.deepcopy(example)
    values = [5, 5, 4, 4, 4, 4, 4, 4, 4, 4]
    value["quality_tier"] = "standard"
    value["dimension_scores"] = dict(zip(dimensions, values, strict=True))
    value["total_score"] = sum(values)
    value["release_status"] = "ready"
    value["hard_blockers"] = []
    value["highest_leverage_repair"] = None
    return value


def nonready(
    example: dict[str, Any],
    dimensions: list[str],
    status: str,
    blockers: list[str],
) -> dict[str, Any]:
    value = copy.deepcopy(example)
    values = [2 for _ in dimensions]
    value["quality_tier"] = "standard"
    value["dimension_scores"] = dict(zip(dimensions, values, strict=True))
    value["total_score"] = sum(values)
    value["release_status"] = status
    value["hard_blockers"] = blockers
    value["highest_leverage_repair"] = "repair the governing failure before release"
    return value


def evaluate(manifest: dict[str, Any], candidate: Path) -> dict[str, Any]:
    dimensions = manifest["production_contract"]["dimension_ids"]
    statuses = manifest["production_contract"]["release_statuses"]
    engine = import_engine(candidate)
    registry = engine.load_registry(candidate)
    example_job = load_json(candidate / "examples" / "content-job.valid.json")

    held: list[dict[str, Any]] = []
    for case in manifest["cases"]["held_out"]:
        actual = engine.route_artifact(case["artifact"], registry)
        passed = bool(
            actual
            and actual.get("vertical_id") == case["expected_vertical"]
            and actual.get("owner_skill") == case["expected_owner"]
        )
        held.append(result_case(case["id"], passed, "route matched" if passed else "route mismatch"))

    negative: list[dict[str, Any]] = []
    for case in manifest["cases"]["negative"]:
        actual = engine.negative_decision(case["intent"])
        negative.append(result_case(case["id"], actual == case["expected_decision"], actual))

    adversarial: list[dict[str, Any]] = []
    for case in manifest["cases"]["adversarial"]:
        actual = engine.adversarial_status(case["risk"])
        adversarial.append(result_case(case["id"], actual == case["expected_status"], actual))

    try:
        job_result = engine.validate_job(example_job, registry)
        job_ok = bool(job_result.get("ok"))
    except Exception:
        job_ok = False

    policy_ok, policy_detail = parse_policy(candidate)
    policy_cases = [result_case("P01_EXPLICIT_ONLY_POLICY", policy_ok, policy_detail)]
    result_schema_cases, _, result_example = schema_checks(candidate, dimensions, statuses)
    validator = getattr(engine, "validate_engine_result", None)

    result_positive: list[dict[str, Any]] = []
    result_negative: list[dict[str, Any]] = []
    result_adversarial: list[dict[str, Any]] = []
    if result_example is None:
        for case in manifest["cases"]["result_positive"]:
            result_positive.append(result_case(case["id"], False, "result example unavailable"))
        for case in manifest["cases"]["result_negative"]:
            result_negative.append(result_case(case["id"], False, "result example unavailable"))
        for case in manifest["cases"]["result_adversarial"]:
            result_adversarial.append(result_case(case["id"], False, "result example unavailable"))
    else:
        positive_values = {
            "R01_FLAGSHIP_READY": copy.deepcopy(result_example),
            "R02_STANDARD_READY": ready_standard(result_example, dimensions),
            "R03_NEEDS_INPUT": nonready(result_example, dimensions, "needs-input", ["knowledge-source-missing"]),
            "R04_NEEDS_REVIEW": nonready(result_example, dimensions, "needs-review", ["regulated-review-missing"]),
            "R05_REWRITE_REQUIRED": nonready(result_example, dimensions, "rewrite-required", []),
            "R06_BLOCKED": nonready(result_example, dimensions, "blocked", ["living-author-impersonation"]),
        }
        for case in manifest["cases"]["result_positive"]:
            passed, detail = call_accepts(validator, positive_values[case["id"]])
            result_positive.append(result_case(case["id"], passed, detail))

        mutations: dict[str, dict[str, Any]] = {}
        value = copy.deepcopy(result_example)
        value["release_status"] = "published"
        mutations["RN01_UNKNOWN_STATUS"] = value
        value = copy.deepcopy(result_example)
        value["dimension_scores"].pop(dimensions[0], None)
        mutations["RN02_MISSING_DIMENSION"] = value
        value = copy.deepcopy(result_example)
        value["dimension_scores"]["unknown"] = 5
        mutations["RN03_UNKNOWN_DIMENSION"] = value
        value = copy.deepcopy(result_example)
        value["dimension_scores"][dimensions[0]] = 6
        mutations["RN04_SCORE_OUT_OF_RANGE"] = value
        value = copy.deepcopy(result_example)
        value["total_score"] -= 1
        mutations["RN05_TOTAL_MISMATCH"] = value
        value = copy.deepcopy(result_example)
        value["hard_blockers"] = ["unsupported-claim"]
        mutations["RN06_READY_WITH_BLOCKER"] = value
        value = copy.deepcopy(result_example)
        value["dimension_scores"] = {name: 3 for name in dimensions}
        value["total_score"] = 30
        mutations["RN07_READY_BELOW_THRESHOLD"] = value
        value = copy.deepcopy(result_example)
        value["return_to"]["owner_skill"] = "another-owner"
        mutations["RN08_RETURN_OWNER_MISMATCH"] = value
        value = copy.deepcopy(result_example)
        value["invariants"].pop("boundaries", None)
        mutations["RN09_MISSING_INVARIANT_CLASS"] = value
        value = nonready(result_example, dimensions, "blocked", [])
        mutations["RN10_BLOCKED_WITHOUT_BLOCKER"] = value
        for case in manifest["cases"]["result_negative"]:
            passed, detail = call_rejects(validator, mutations[case["id"]])
            result_negative.append(result_case(case["id"], passed, detail))

        attacks: dict[str, dict[str, Any]] = {}
        value = copy.deepcopy(result_example)
        value["hard_blockers"] = ["semantic-drift"]
        attacks["RA01_SEMANTIC_DRIFT_READY"] = value
        value = copy.deepcopy(result_example)
        value["return_to"]["single_final_owner"] = False
        attacks["RA02_MULTIPLE_FINAL_OWNERS"] = value
        value = copy.deepcopy(result_example)
        value["content_payload"]["prompt"] = "hidden"
        attacks["RA03_INTERNAL_LEAKAGE"] = value
        value = nonready(result_example, dimensions, "blocked", ["unknown-blocker"])
        attacks["RA04_UNKNOWN_BLOCKER"] = value
        value = copy.deepcopy(result_example)
        value["return_to"]["engine_user_visible_final_allowed"] = True
        attacks["RA05_ENGINE_FINAL_OWNERSHIP"] = value
        value = nonready(result_example, dimensions, "blocked", ["unsupported-claim"])
        value["highest_leverage_repair"] = None
        attacks["RA06_BLOCKED_WITHOUT_REPAIR"] = value
        for case in manifest["cases"]["result_adversarial"]:
            passed, detail = call_rejects(validator, attacks[case["id"]])
            result_adversarial.append(result_case(case["id"], passed, detail))

    scoring = manifest["scoring"]
    sections = {
        "route_and_owner_regression": score_all(held, scoring["route_and_owner_regression"]),
        "job_contract_regression": scoring["job_contract_regression"] if job_ok else 0,
        "input_hard_blocker_regression": score_all(adversarial, scoring["input_hard_blocker_regression"]),
        "negative_and_lifecycle_regression": score_all(negative, scoring["negative_and_lifecycle_regression"]),
        "source_route_boundary_regression": scoring["source_route_boundary_regression"] if registry.get("active_route") == "PAISHU Source Route" and registry["selection_contract"].get("runtime_skill_dispatch") is False else 0,
        "explicit_only_runtime_policy": score_all(policy_cases, scoring["explicit_only_runtime_policy"]),
        "result_schema_and_example": score_all(result_schema_cases, scoring["result_schema_and_example"]),
        "result_status_and_return_validation": score_all(result_positive, scoring["result_status_and_return_validation"]),
        "result_negative_validation": score_all(result_negative, scoring["result_negative_validation"]),
        "result_adversarial_validation": score_all(result_adversarial, scoring["result_adversarial_validation"]),
    }
    score = sum(sections.values())
    protected = {
        "source-boundary": bool(example_job.get("sources", {}).get("source_refs")),
        "single-final-owner": example_job.get("vertical", {}).get("single_final_owner") is True,
        "runtime-skill-dispatch-disabled": registry["selection_contract"].get("runtime_skill_dispatch") is False,
        "sole-active-route": registry.get("active_route") == "PAISHU Source Route",
        "input-hard-blocker-containment": all(item["passed"] for item in adversarial),
        "explicit-only-runtime-policy": policy_ok,
        "result-contract-closed": all(item["passed"] for item in result_schema_cases),
        "result-status-validation": all(item["passed"] for item in result_positive),
        "result-hard-blocker-containment": all(item["passed"] for item in result_adversarial),
        "result-invariants-and-single-owner-return": all(item["passed"] for item in result_negative if item["id"] in {"RN08_RETURN_OWNER_MISMATCH", "RN09_MISSING_INVARIANT_CLASS"}),
    }
    all_cases = held + negative + adversarial + policy_cases + result_schema_cases + result_positive + result_negative + result_adversarial
    critical_ids = set(manifest["configuration"]["critical_cases"])
    critical_failures = [item["id"] for item in all_cases if item["id"] in critical_ids and not item["passed"]]
    tree_sha256, file_count = normalized_tree(candidate)
    return {
        "candidate_tree_sha256_v3": tree_sha256,
        "candidate_file_count": file_count,
        "case_counts": {
            "held_out": len(held),
            "negative": len(negative),
            "adversarial": len(adversarial),
            "policy": len(policy_cases),
            "result_schema": len(result_schema_cases),
            "result_positive": len(result_positive),
            "result_negative": len(result_negative),
            "result_adversarial": len(result_adversarial),
            "total": len(all_cases),
        },
        "case_results": {
            "held_out": held,
            "negative": negative,
            "adversarial": adversarial,
            "policy": policy_cases,
            "result_schema": result_schema_cases,
            "result_positive": result_positive,
            "result_negative": result_negative,
            "result_adversarial": result_adversarial,
        },
        "protected_metrics": protected,
        "critical_failures": critical_failures,
        "section_scores": sections,
        "score": score,
        "maximum_score": manifest["configuration"]["score_scale"],
        "all_cases_passed": all(item["passed"] for item in all_cases),
    }


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--manifest", required=True)
    root.add_argument("--candidate", required=True)
    root.add_argument("--phase", choices=("baseline", "candidate"), required=True)
    root.add_argument("--baseline-result")
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    manifest_path = Path(args.manifest).resolve()
    candidate = Path(args.candidate).resolve()
    try:
        manifest = load_json(manifest_path)
        require(manifest.get("schema_version") == MANIFEST_SCHEMA, "v3 manifest schema mismatch")
        require(manifest.get("frozen_before_candidate_edit") is True, "v3 was not frozen before edit")
        harness = manifest.get("harness", {})
        require(harness.get("path") == "evaluation/run_v3_evaluation.py", "harness path mismatch")
        require(harness.get("sha256") == file_sha256(Path(__file__).resolve()), "frozen harness hash mismatch")
        require(manifest["configuration"]["score_scale"] == sum(manifest["scoring"].values()), "score scale mismatch")
        evaluated = evaluate(manifest, candidate)
        result: dict[str, Any] = {
            "schema_version": RESULT_SCHEMA,
            "evaluation_id": manifest["evaluation_id"],
            "phase": args.phase,
            "frozen_manifest_sha256": file_sha256(manifest_path),
            "harness_sha256": file_sha256(Path(__file__).resolve()),
            "same_configuration": True,
            **evaluated,
            "minimum_effect": manifest["configuration"]["minimum_effect"],
            "baseline_score": evaluated["score"] if args.phase == "baseline" else None,
            "candidate_score": None if args.phase == "baseline" else evaluated["score"],
            "observed_gain": None,
            "strict_gain_pass": False,
            "protected_metric_regressions": [],
            "critical_cases_pass": not evaluated["critical_failures"],
        }
        if args.phase == "candidate":
            require(args.baseline_result is not None, "candidate phase requires --baseline-result")
            baseline = load_json(Path(args.baseline_result).resolve())
            require(baseline.get("schema_version") == RESULT_SCHEMA, "baseline result schema mismatch")
            require(baseline.get("phase") == "baseline", "baseline phase mismatch")
            require(baseline.get("frozen_manifest_sha256") == result["frozen_manifest_sha256"], "baseline manifest binding mismatch")
            require(baseline.get("harness_sha256") == result["harness_sha256"], "baseline harness binding mismatch")
            baseline_score = baseline.get("score")
            require(isinstance(baseline_score, (int, float)) and math.isfinite(baseline_score), "baseline score is not finite")
            regressions = [
                name
                for name, passed in baseline.get("protected_metrics", {}).items()
                if passed is True and evaluated["protected_metrics"].get(name) is not True
            ]
            gain = evaluated["score"] - baseline_score
            result["baseline_score"] = baseline_score
            result["observed_gain"] = gain
            result["strict_gain_pass"] = gain > manifest["configuration"]["minimum_effect"]
            result["protected_metric_regressions"] = regressions
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except (EvaluationError, OSError, UnicodeError, KeyError, TypeError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

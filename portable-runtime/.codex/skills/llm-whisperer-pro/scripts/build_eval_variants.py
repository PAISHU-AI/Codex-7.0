#!/usr/bin/env python3
"""Build T0-T4 paired experiment plans offline; never calls a model.

Run: python scripts/build_eval_variants.py spec.json --output-dir new-plan
Creates plan.json and scoring-only.json in a NEW directory. No overwrite.
Gold/scoring material is excluded from every model-facing prompt and plan.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import random
import re
import shutil
import sys
import tempfile
from typing import Any

VERSION = "Pro-Max"
GROUPS = ("T0", "T1", "T2", "T3", "T4")
SECRET_KEYS = {"api_key", "apikey", "password", "authorization", "secret", "access_token", "refresh_token"}


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key: " + key)
        obj[key] = value
    return obj


def reject_constant(value: str) -> Any:
    raise ValueError("non-JSON constant: " + value)


def no_secrets(value: Any) -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            if key.casefold() in SECRET_KEYS:
                raise ValueError("run_config must contain metadata only, not secret key: " + key)
            no_secrets(item)
    elif isinstance(value, list):
        for item in value:
            no_secrets(item)


def validate_spec(spec: Any) -> None:
    if not isinstance(spec, dict) or spec.get("schema_version") != "1.0":
        raise ValueError("schema_version must be the string '1.0'")
    allowed = {"schema_version", "seed", "repetitions", "run_config", "tasks"}
    if set(spec) - allowed:
        raise ValueError("unknown top-level fields: " + ", ".join(sorted(set(spec) - allowed)))
    for name, lower, upper in (("seed", 0, 2**32 - 1), ("repetitions", 1, 100)):
        value = spec.get(name)
        if type(value) is not int or not lower <= value <= upper:
            raise ValueError(f"{name} must be an integer in [{lower}, {upper}]")
    config = spec.get("run_config", {})
    if not isinstance(config, dict):
        raise ValueError("run_config must be an object")
    no_secrets(config)
    tasks = spec.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("tasks must be a nonempty array")
    if len(tasks) * spec["repetitions"] * len(GROUPS) > 50_000:
        raise ValueError("plan exceeds the 50,000-run construction limit")
    ids: set[str] = set()
    task_fields = {"task_id", "base_task", "framework", "materials", "common_contract", "scoring_only"}
    for task in tasks:
        if not isinstance(task, dict):
            raise ValueError("each task must be an object")
        if set(task) - task_fields:
            raise ValueError("unknown task fields: " + ", ".join(sorted(set(task) - task_fields)))
        task_id = task.get("task_id")
        if not isinstance(task_id, str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}", task_id):
            raise ValueError("task_id must be 1-80 ASCII letters/digits/dot/underscore/hyphen")
        if task_id in ids:
            raise ValueError("duplicate task_id: " + task_id)
        ids.add(task_id)
        for field in ("base_task", "framework", "materials", "common_contract"):
            if not isinstance(task.get(field), str) or not task[field].strip():
                raise ValueError(task_id + ": missing or empty " + field)
        if "scoring_only" in task and not isinstance(task["scoring_only"], dict):
            raise ValueError(task_id + ": scoring_only must be an object")


def build_plan(spec: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    validate_spec(spec)
    variants: list[dict[str, Any]] = []
    scoring: dict[str, Any] = {
        "warning": "SCORING_ONLY — keep this file out of every model-facing context, including system messages and retrieval.",
        "tasks": {},
    }
    for task in spec["tasks"]:
        base = "【任务】\n" + task["base_task"]
        framework = "【分析框架】\n" + task["framework"]
        materials = "【资料】\n" + task["materials"]
        common = "【共同输出与边界契约】\n" + task["common_contract"]
        blocks = {"T0": [], "T1": [framework], "T2": [materials],
                  "T3": [framework, materials], "T4": [materials, framework]}
        for group in GROUPS:
            prompt = "\n\n".join([base, *blocks[group], common])
            variants.append({
                "task_id": task["task_id"], "group": group,
                "variant_id": task["task_id"] + ":" + group,
                "prompt": prompt, "prompt_sha256": digest(prompt),
                "characters": len(prompt), "utf8_bytes": len(prompt.encode("utf-8")),
                "input_tokens": None,
                "framework_sha256": digest(framework) if framework in blocks[group] else None,
                "materials_sha256": digest(materials) if materials in blocks[group] else None,
                "source_fidelity_applicable": group in {"T2", "T3", "T4"},
            })
        scoring["tasks"][task["task_id"]] = task.get("scoring_only", {})
    rng = random.Random(spec["seed"])
    schedule: list[dict[str, Any]] = []
    # Randomize task order and group order within each paired repeat block.
    for repeat in range(1, spec["repetitions"] + 1):
        task_ids = [task["task_id"] for task in spec["tasks"]]
        rng.shuffle(task_ids)
        for task_id in task_ids:
            group_order = list(GROUPS)
            rng.shuffle(group_order)
            for group in group_order:
                schedule.append({
                    "run_id": f"{task_id}:r{repeat}:{group}", "task_id": task_id,
                    "repeat": repeat, "group": group, "variant_id": task_id + ":" + group,
                    "status": "NOT_RUN", "input_tokens": None, "output_tokens": None,
                    "elapsed_seconds": None, "actual_model_id": None,
                    "response_artifact": None, "task_success": None,
                    "register_score": None, "factual_accuracy": None,
                    "source_fidelity": None,
                    "source_fidelity_applicable": group in {"T2", "T3", "T4"},
                    "constraint_compliance": None,
                })
    plan = {
        "schema_version": "1.0", "builder_version": VERSION, "status": "NOT_RUN",
        "actual_model_calls": 0, "seed": spec["seed"], "repetitions": spec["repetitions"],
        "run_config": spec.get("run_config", {}),
        "notes": [
            "This is an experiment plan, not a result. No model call, timing or score has been measured.",
            "T3 and T4 reuse identical framework/material blocks; only their order changes within the same message role.",
            "Character/byte counts are not tokenizer-specific token counts. Measure tokens in the actual runtime.",
            "Freeze model version, tools, output limits and scoring rules before running. Reset conversation state between runs.",
            "Source fidelity is not applicable to T0/T1; do not replace not-applicable values with zero.",
        ],
        "variants": variants, "schedule": schedule,
    }
    return plan, scoring


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args(argv)
    staging: Path | None = None
    try:
        if args.output_dir.exists():
            raise ValueError("OUTPUT_EXISTS: choose a new directory; existing data is never overwritten")
        if not args.spec.is_file():
            raise ValueError("SPEC_NOT_FOUND_OR_NOT_REGULAR")
        with args.spec.open("rb") as source:
            raw = source.read(5_000_001)
        if len(raw) > 5_000_000:
            raise ValueError("SPEC_TOO_LARGE: maximum input is 5,000,000 bytes")
        spec = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object, parse_constant=reject_constant)
        # Reject parser overflow to Infinity as well as literal NaN/Infinity.
        json.dumps(spec, allow_nan=False)
        plan, scoring = build_plan(spec)
        args.output_dir.parent.mkdir(parents=True, exist_ok=True)
        staging = Path(tempfile.mkdtemp(prefix=".eval-plan-", dir=str(args.output_dir.parent)))
        for filename, data in (("plan.json", plan), ("scoring-only.json", scoring)):
            (staging / filename).write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        # mkdir is an exclusive reservation; it fails if another process created it.
        args.output_dir.mkdir(exist_ok=False)
        try:
            for filename in ("plan.json", "scoring-only.json"):
                (staging / filename).replace(args.output_dir / filename)
        except OSError:
            # Keep any partial output visible for diagnosis; never label it complete.
            raise
        print(f"PLAN_CREATED variants={len(plan['variants'])} scheduled_runs={len(plan['schedule'])} actual_model_calls=0 status=NOT_RUN")
        print("Scoring material is separate; do not supply scoring-only.json to the tested model.")
        return 0
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2
    finally:
        if staging is not None:
            shutil.rmtree(staging, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())

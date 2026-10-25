#!/usr/bin/env python3
"""Build component, formatting or multi-turn reanchor plans offline.

Never calls models, detects drift, scores outputs or executes prompt content.
Run: python scripts/build_ablation_plan.py input.json --family components
     --output-dir new-plan
Creates plan.json and separate scoring-only.json. Existing outputs are refused.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import random
import re
import shutil
import sys
import tempfile
from typing import Any

from build_eval_variants import digest, unique_object, reject_constant, no_secrets

VERSION = "Pro-Max"
FAMILIES = {
    "components": ("C0_FULL", "C1_NO_EXAMPLES", "C2_PLAIN_CONCEPTS"),
    "format": ("F0_BRACKETS", "F1_MARKDOWN"),
    "reanchor": ("R0_NO_REANCHOR", "R1_EVENT_REANCHOR"),
}
EVENTS = {"none", "user_update", "context_compacted", "handoff", "material_change", "violation_confirmed"}
TASK_FIELDS = {"task_id", "base_task", "concepts", "plain_concepts", "role_audience", "method", "materials", "examples", "common_contract", "turns", "scoring_only"}
CONFIG_FIELDS = {"model_id", "model_version", "tools", "sampling", "output_limit", "note", "temperature", "top_p", "max_output_tokens", "reasoning", "host"}
LABELS = {"base_task": "任务", "concepts": "概念", "role_audience": "角色与受众", "method": "方法与判据", "materials": "资料", "examples": "范例", "common_contract": "共同输出与边界契约"}
MAX_BYTES = 5_000_000
MAX_CALLS = 50_000
MAX_OUTPUT_BYTES = 64_000_000


def require_text(value: Any, label: str, allow_empty: bool = False) -> None:
    if not isinstance(value, str) or (not allow_empty and not value.strip()):
        raise ValueError(label + " must be a " + ("string" if allow_empty else "nonempty string"))
    if "\x00" in value:
        raise ValueError(label + " must not contain NUL")


def require_id(value: Any, label: str) -> None:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", value):
        raise ValueError(label + " must be 1-80 safe ASCII identifier characters")


def validate_spec(spec: Any, family: str) -> None:
    if family not in FAMILIES:
        raise ValueError("unknown experiment family")
    if not isinstance(spec, dict) or spec.get("schema_version") != "1.0":
        raise ValueError("schema_version must be the string '1.0'")
    extra = set(spec) - {"schema_version", "seed", "repetitions", "run_config", "tasks"}
    if extra:
        raise ValueError("unknown top-level fields: " + ", ".join(sorted(extra)))
    for key, low, high in (("seed", 0, 2**32 - 1), ("repetitions", 1, 100)):
        if type(spec.get(key)) is not int or not low <= spec[key] <= high:
            raise ValueError(f"{key} must be an integer in [{low}, {high}]")
    config = spec.get("run_config", {})
    if not isinstance(config, dict):
        raise ValueError("run_config must be an object")
    no_secrets(config)
    if set(config) - CONFIG_FIELDS:
        raise ValueError("unknown run_config fields; metadata only")
    # Check direct API callers as well as CLI parsing for NaN/overflow.
    json.dumps(spec, allow_nan=False)
    tasks = spec.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("tasks must be a nonempty array")
    ids: set[str] = set()
    planned_calls = 0
    for task in tasks:
        if not isinstance(task, dict) or set(task) - TASK_FIELDS:
            raise ValueError("task must be an object with known fields")
        task_id = task.get("task_id")
        require_id(task_id, "task_id")
        if task_id in ids:
            raise ValueError("duplicate task_id: " + task_id)
        ids.add(task_id)
        for key in ("base_task", "common_contract"):
            require_text(task.get(key), task_id + ": " + key)
        for key in ("concepts", "plain_concepts", "role_audience", "method", "materials"):
            require_text(task.get(key, ""), task_id + ": " + key, allow_empty=True)
        examples = task.get("examples", [])
        if not isinstance(examples, list):
            raise ValueError("examples must be an array of strings")
        for example in examples:
            require_text(example, "example")
        if not isinstance(task.get("scoring_only", {}), dict):
            raise ValueError("scoring_only must be an object")
        if family == "components":
            if not examples:
                raise ValueError("components comparison requires at least one example")
            require_text(task.get("concepts"), "concepts")
            require_text(task.get("plain_concepts"), "plain_concepts")
            if task["concepts"] == task["plain_concepts"]:
                raise ValueError("plain_concepts must differ; review meaning equivalence manually")
        turns = task.get("turns", [])
        if not isinstance(turns, list) or len(turns) > 100:
            raise ValueError("turns must be an array of at most 100 follow-up turns")
        turn_ids: set[str] = set()
        event_count = 0
        for turn in turns:
            if not isinstance(turn, dict) or set(turn) - {"turn_id", "event", "user_message", "reanchor_card"}:
                raise ValueError("turn must contain only known fields")
            require_id(turn.get("turn_id"), "turn_id")
            if turn["turn_id"] in turn_ids:
                raise ValueError("duplicate turn_id")
            turn_ids.add(turn["turn_id"])
            event = turn.get("event")
            if not isinstance(event, str) or event not in EVENTS:
                raise ValueError("unknown turn event")
            require_text(turn.get("user_message"), "user_message")
            card = turn.get("reanchor_card", "")
            require_text(card, "reanchor_card", allow_empty=True)
            if event == "none" and card.strip():
                raise ValueError("reanchor_card requires a declared event")
            if event != "none":
                require_text(card, "event reanchor_card")
                event_count += 1
        if family == "reanchor" and (not turns or not event_count):
            raise ValueError("reanchor requires turns and at least one declared event")
        calls_per_run = 1 + len(turns) if family == "reanchor" else 1
        planned_calls += calls_per_run * len(FAMILIES[family]) * spec["repetitions"]
        if planned_calls > MAX_CALLS:
            raise ValueError("plan exceeds the 50,000 planned-call construction limit")


def make_blocks(task: dict[str, Any], group: str) -> dict[str, str]:
    blocks: dict[str, str] = {"base_task": task["base_task"]}
    concepts = task.get("plain_concepts", "") if group == "C2_PLAIN_CONCEPTS" else task.get("concepts", "")
    if concepts.strip():
        blocks["concepts"] = concepts
    for field in ("role_audience", "method", "materials"):
        if task.get(field, "").strip():
            blocks[field] = task[field]
    if group != "C1_NO_EXAMPLES" and task.get("examples"):
        # Preserve every example verbatim; separators are identical across groups.
        blocks["examples"] = "\n\n".join(task["examples"])
    blocks["common_contract"] = task["common_contract"]
    return blocks


def make_variant(task: dict[str, Any], group: str, family: str) -> dict[str, Any]:
    blocks = make_blocks(task, group)
    is_markdown = group == "F1_MARKDOWN"
    prompt = "\n\n".join(("## " + LABELS[k] if is_markdown else "【" + LABELS[k] + "】") + "\n" + text for k, text in blocks.items())
    turns = []
    if family == "reanchor":
        for turn in task["turns"]:
            apply = group == "R1_EVENT_REANCHOR" and turn["event"] != "none"
            text = turn["user_message"]
            if apply:
                text += "\n\n【本轮任务状态提醒（不新增事实或授权）】\n" + turn["reanchor_card"]
            turns.append({"turn_id": turn["turn_id"], "event": turn["event"],
                          "source_user_message": turn["user_message"], "user_message": text,
                          "message_role": "user", "reanchor_applied": apply,
                          "characters": len(text), "user_message_sha256": digest(text)})
    model_inputs = {"prompt": prompt, "turns": turns}
    return {"task_id": task["task_id"], "group": group, "variant_id": task["task_id"] + ":" + group,
            "prompt": prompt, "prompt_sha256": digest(prompt),
            "variant_sha256": digest(json.dumps(model_inputs, ensure_ascii=False, sort_keys=True)),
            "message_role": "user", "characters": len(prompt), "utf8_bytes": len(prompt.encode("utf-8")),
            "input_tokens": None, "block_order": list(blocks),
            "block_sha256": {k: digest(v) for k, v in blocks.items()},
            "source_fidelity_applicable": bool(task.get("materials", "").strip()), "turns": turns}


def build_plan(spec: dict[str, Any], family: str) -> tuple[dict[str, Any], dict[str, Any]]:
    validate_spec(spec, family)
    groups = FAMILIES[family]
    variants = [make_variant(task, group, family) for task in spec["tasks"] for group in groups]
    by_id = {v["variant_id"]: v for v in variants}
    rng = random.Random(spec["seed"])
    schedule = []
    for repeat in range(1, spec["repetitions"] + 1):
        task_ids = [t["task_id"] for t in spec["tasks"]]
        rng.shuffle(task_ids)
        for task_id in task_ids:
            order = list(groups)
            rng.shuffle(order)
            for group in order:
                variant = by_id[task_id + ":" + group]
                schedule.append({"run_id": f"{task_id}:r{repeat}:{group}", "task_id": task_id,
                                 "group": group, "repeat": repeat, "variant_id": variant["variant_id"],
                                 "status": "NOT_RUN", "actual_model_id": None, "response_artifact": None,
                                 "input_tokens": None, "output_tokens": None, "elapsed_seconds": None,
                                 "register_score": None, "method_quality": None, "task_success": None,
                                 "factual_accuracy": None, "source_fidelity": None,
                                 "source_fidelity_applicable": variant["source_fidelity_applicable"],
                                 "constraint_compliance": None, "stale_constraint_restoration": None,
                                 "per_turn_results": None})
    factors = {"components": ("example_presence", "concept_wording"), "format": ("outer_markers",), "reanchor": ("event_reanchor_card",)}
    comparisons = [{"control": groups[0], "candidate": group, "factor": factor}
                   for group, factor in zip(groups[1:], factors[family])]
    planned_calls = sum((1 + len(t.get("turns", [])) if family == "reanchor" else 1) * len(groups) * spec["repetitions"] for t in spec["tasks"])
    plan = {"schema_version": "1.0", "builder_version": VERSION, "family": family,
            "status": "NOT_RUN", "actual_model_calls": 0, "planned_model_calls": planned_calls,
            "seed": spec["seed"], "repetitions": spec["repetitions"], "run_config": spec.get("run_config", {}),
            "semantic_equivalence_verified": False, "cards_source_verified": False,
            "event_detection": "PREDECLARED_NOT_RUNTIME_DETECTED" if family == "reanchor" else "NOT_APPLICABLE",
            "preflight": {"status": "NOT_RUN", "required_checks": [
                "Freeze actual model/version, sampling, tools and output limits for every arm.",
                "Keep scoring-only.json and the complete input spec outside all model contexts and retrieval.",
                "Verify concept replacements preserve meanings, quantities, scope and audience.",
                "Check examples contain no unique rules or facts whose removal confounds the intended factor.",
                "Verify state cards use only facts and authorized constraints already available to both arms.",
                "Run each arm in an independent conversation; retain only that arm's actual prior outputs."]},
            "notes": [
                "Construction is not a model experiment. All scores, tokens and measured timings are unfilled.",
                "C groups test component changes; they do not replace the T3/T4 equal-content order control.",
                "F groups preserve payloads and ordering; only outer markers differ. Token costs still need measurement.",
                "R groups replay fixed user turns. Events/cards are supplied and must be reviewed, not detected or verified by this builder.",
                "Do not send the whole plan to a model. Send prompt, then the selected turn's user_message, at the same user role.",
                "For R, keep live per-arm assistant history. Never copy one arm's answer into another or treat a missing response as completed.",
                "context_compacted and handoff are scenario labels only: this builder does not compress context or switch agents.",
                "Repetitions are samples within tasks, not independent task counts. Planned calls exclude retries and evaluator calls."],
            "comparisons": comparisons, "variants": variants, "schedule": schedule}
    scoring = {"warning": "SCORING_ONLY: do not supply to the tested model, its tools, summaries or retrieval.",
               "tasks": {t["task_id"]: t.get("scoring_only", {}) for t in spec["tasks"]}}
    return plan, scoring


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--family", choices=tuple(FAMILIES), required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    staging: Path | None = None
    try:
        if args.output_dir.exists() or args.output_dir.is_symlink():
            raise ValueError("OUTPUT_EXISTS: choose a new directory; no overwrite")
        if not args.spec.is_file():
            raise ValueError("SPEC_NOT_FOUND_OR_NOT_REGULAR")
        with args.spec.open("rb") as source:
            raw = source.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("SPEC_TOO_LARGE: maximum input is 5,000,000 bytes")
        spec = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object, parse_constant=reject_constant)
        plan, scoring = build_plan(spec, args.family)
        rendered = {"plan.json": json.dumps(plan, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    "scoring-only.json": json.dumps(scoring, ensure_ascii=False, indent=2, allow_nan=False) + "\n"}
        if sum(len(s.encode("utf-8")) for s in rendered.values()) > MAX_OUTPUT_BYTES:
            raise ValueError("OUTPUT_TOO_LARGE: maximum serialized output is 64,000,000 bytes")
        args.output_dir.parent.mkdir(parents=True, exist_ok=True)
        staging = Path(tempfile.mkdtemp(prefix=".ablation-plan-", dir=str(args.output_dir.parent)))
        for name, text in rendered.items():
            (staging / name).write_text(text, encoding="utf-8")
        args.output_dir.mkdir(exist_ok=False)
        for name in rendered:
            (staging / name).replace(args.output_dir / name)
        print(f"PLAN_CREATED family={args.family} variants={len(plan['variants'])} scheduled_runs={len(plan['schedule'])} actual_model_calls=0 status=NOT_RUN")
        print("Review preflight requirements; scoring-only.json must remain separate.")
        return 0
    except (OSError, UnicodeError, ValueError, RecursionError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 2
    finally:
        if staging is not None:
            shutil.rmtree(staging, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())

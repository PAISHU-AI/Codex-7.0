#!/usr/bin/env python3
"""Validate the static contracts and forward-eval schema for this Skill."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def require(text: str, markers: list[str], label: str, failures: list[str]) -> None:
    for marker in markers:
        if marker not in text:
            failures.append(f"{label}:missing:{marker}")


def main() -> int:
    failures: list[str] = []
    skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    corpus = (ROOT / "references/corpus-gate.md").read_text(encoding="utf-8")
    bgm = (ROOT / "references/bgm-deconstruction.md").read_text(encoding="utf-8")
    director = (ROOT / "references/director-principles.md").read_text(encoding="utf-8")
    seedance = (ROOT / "references/script-to-seedance.md").read_text(encoding="utf-8")
    output = (ROOT / "references/output-contract.md").read_text(encoding="utf-8")
    agent = (ROOT / "agents/openai.yaml").read_text(encoding="utf-8")

    require(
        skill,
        [
            "Mandatory Input Modality Router",
            "COPY_VIDEO_GENERATION",
            "CREATIVE_VIDEO_GENERATION",
            "REPLICA",
            "PSEUDO_ORIGINAL",
            "ORIGINAL",
            "HYBRID",
            "PERSONAL_STYLE_ONLY",
            "BGM=0",
            "Reference Cardinality Lock And Semantic @ Alias Rule",
            "Director Principle Gate",
            "exactly N unique semantic `@` asset aliases",
            "@主角",
            "@产品",
            "@素材",
            "audio never chooses the route",
        ],
        "SKILL.md",
        failures,
    )
    require(
        corpus,
        ["camera-facing distance", "music-edit map", "## Fail-Closed Rules", "PERSONAL_STYLE_ONLY", "PSEUDO_ORIGINAL"],
        "corpus-gate",
        failures,
    )
    require(
        director,
        [
            "摄影机是观众的眼睛",
            "每个镜头都必须",
            "情感第一",
            "最好的特效就是精彩的表演",
            "约束孕育创造力",
            "剪辑是魔法诞生之处",
            "深入了解规则",
            "导演是碰巧使用摄影机的讲故事的人",
            "Shot Value Test",
            "【导演原则检查】",
        ],
        "director-principles",
        failures,
    )
    require(
        bgm,
        ["BGM/sound fingerprint", "tempo", "energy curve", "edit sync map", "mix hierarchy", "BGM=0"],
        "bgm-deconstruction",
        failures,
    )
    require(
        seedance,
        [
            "Input-to-Generation Routing",
            "COPY_VIDEO_GENERATION",
            "CREATIVE_VIDEO_GENERATION",
            "Multi-Reference Registry",
            "Uploaded-Asset Cardinality Lock And Semantic Alias Rule",
            "本次上传素材数",
            "原始上传 -> 语义@",
            "@主角",
            "@产品1",
            "@素材1",
            "导演原则",
            "主运动轴",
            "PSEUDO_ORIGINAL",
        ],
        "script-to-seedance",
        failures,
    )
    require(
        output,
        [
            "生成路线与模式",
            "导演原则检查",
            "COPY_VIDEO_GENERATION",
            "CREATIVE_VIDEO_GENERATION",
            "PSEUDO_ORIGINAL",
            "原始上传 -> 语义@",
            "@主角",
            "@产品",
            "@素材",
            "本次上传素材数=N",
            "extra synthetic `@` asset",
            "semantic aliases",
            "missing BGM/sound pass",
            "time does not close",
            "missing director principle check",
            "audio reference selects or overrides the route",
        ],
        "output-contract",
        failures,
    )
    require(agent, ["allow_implicit_invocation: false", "$taoagou-creative-video-director"], "openai.yaml", failures)

    eval_path = ROOT / "evals/forward-cases.json"
    payload = json.loads(eval_path.read_text(encoding="utf-8"))
    cases = payload.get("cases", [])
    if payload.get("schema") != "taoagou-creative-video-director-forward-evals/v6":
        failures.append("evals:invalid-schema")
    if len(cases) < 10:
        failures.append("evals:fewer-than-ten-cases")
    ids = [case.get("id") for case in cases]
    if len(set(ids)) != len(ids):
        failures.append("evals:duplicate-case-id")
    for case in cases:
        case_id = case.get("id", "unknown")
        if not case.get("input") or not case.get("expected_route") or not case.get("expected_mode"):
            failures.append(f"evals:{case_id}:missing-input-route-or-mode")
        if not isinstance(case.get("must_include"), list) or not isinstance(case.get("must_not_include"), list):
            failures.append(f"evals:{case_id}:invalid-expectation-list")

    expected_routes = {case.get("expected_route") for case in cases}
    for required_route in {"COPY_VIDEO_GENERATION", "CREATIVE_VIDEO_GENERATION", "NO_GENERATION_ROUTE"}:
        if required_route not in expected_routes:
            failures.append(f"evals:missing-route-coverage:{required_route}")

    expected_modes = {case.get("expected_mode") for case in cases}
    for required_mode in {"REPLICA", "PSEUDO_ORIGINAL", "ORIGINAL", "HYBRID", "BLOCK_DERIVED_CREATIVE_MECHANISM"}:
        if required_mode not in expected_modes:
            failures.append(f"evals:missing-mode-coverage:{required_mode}")

    result = {
        "ok": not failures,
        "skill": ROOT.name,
        "static_contracts_checked": 7,
        "forward_cases": len(cases),
        "generation_routes_checked": sorted(expected_routes),
        "failures": failures,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())

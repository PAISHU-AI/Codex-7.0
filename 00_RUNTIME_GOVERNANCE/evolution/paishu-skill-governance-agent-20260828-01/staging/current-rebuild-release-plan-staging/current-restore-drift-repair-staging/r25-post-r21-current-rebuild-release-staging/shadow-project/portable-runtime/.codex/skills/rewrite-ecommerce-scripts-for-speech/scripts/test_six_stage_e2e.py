#!/usr/bin/env python3
"""One real six-stage contract fixture for the Ecommerce Six Blades chain."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import sys
import unittest
from pathlib import Path
from types import ModuleType


SKILLS_ROOT = Path(__file__).resolve().parents[2]
STAGES = (
    "extract-ecommerce-review-pains",
    "identify-ecommerce-niche-angles",
    "map-ecommerce-content-whitespace",
    "compile-ecommerce-knowledge-base",
    "forge-ecommerce-hook-scripts",
    "rewrite-ecommerce-scripts-for-speech",
)


def _load_module(path: Path, module_name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(module_name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load_test_helper(skill_name: str) -> ModuleType:
    """Load a sibling fixture without leaking its local validate_artifact import."""

    scripts = SKILLS_ROOT / skill_name / "scripts"
    previous_path = list(sys.path)
    previous_validator = sys.modules.pop("validate_artifact", None)
    try:
        sys.path.insert(0, str(scripts))
        return _load_module(
            scripts / "test_validate_artifact.py",
            "fixture_" + skill_name.replace("-", "_"),
        )
    finally:
        sys.path[:] = previous_path
        sys.modules.pop("validate_artifact", None)
        if previous_validator is not None:
            sys.modules["validate_artifact"] = previous_validator


def _load_validator(skill_name: str) -> ModuleType:
    return _load_module(
        SKILLS_ROOT / skill_name / "scripts" / "validate_artifact.py",
        "e2e_validator_" + skill_name.replace("-", "_"),
    )


def six_stage_fixture() -> tuple[list[dict], list[ModuleType]]:
    """Build six artifacts whose handoff IDs and source snapshots truly connect."""

    helpers = {name: _load_test_helper(name) for name in STAGES}
    validators = [_load_validator(name) for name in STAGES]

    stage_1 = helpers[STAGES[0]].valid_artifact()

    stage_2 = helpers[STAGES[1]].valid_artifact()
    theme = stage_1["payload"]["themes"][0]
    concentration = stage_2["payload"]["pain_concentration"][0]
    concentration["frequency"] = theme["frequency"]
    concentration["source_refs"] = copy.deepcopy(theme["source_refs"])
    for source_ref in theme["source_refs"]:
        if source_ref not in stage_2["source_refs"]:
            stage_2["source_refs"].append(source_ref)
    evidence = theme["evidence_quotes"][0]
    entry = stage_2["payload"]["entries"][0]
    entry["evidence_quotes"][0]["quote"] = evidence["quote"]
    entry["evidence_quotes"][0]["source_ref"] = evidence["source_ref"]

    stage_3 = helpers[STAGES[2]].valid_artifact()
    stage_3["payload"]["candidate_validations"] = [
        helpers[STAGES[2]]._validation(
            entry["entry_id"],
            entry["target_segment"],
            entry["core_pain"],
            "validated",
        )
    ]
    stage_3["payload"]["priority_count"] = 1
    stage_3["payload"]["priority_directions"][0]["entry_id"] = entry[
        "entry_id"
    ]

    stage_4 = helpers[STAGES[3]].valid_composed_artifact()
    stage_4["artifact_id"] = "commerce-kb-001"
    facts = {fact["fact_id"]: fact for fact in stage_4["payload"]["facts"]}
    facts["fact-005"]["statement"] = "上游差评痛点：" + theme["pain"]
    stage_4["payload"]["upstream_evidence_projection"]["review_themes"][0][
        "pain"
    ] = theme["pain"]
    facts["fact-002"]["statement"] = "The supplied audience term is 新手买家"
    facts["fact-003"]["statement"] = "The supplied pain term is 黑眼圈"
    facts["fact-004"]["statement"] = "The supplied category term is 眼霜"
    stage_4["payload"]["audience_terms"][0]["term"] = "新手买家"
    stage_4["payload"]["pain_terms"][0]["term"] = "黑眼圈"
    stage_4["payload"]["category_terms"][0]["term"] = "眼霜"
    raw_source_text = "\n".join(
        (
            "Current price is 199 CNY",
            "The supplied audience term is 新手买家",
            "The supplied pain term is 黑眼圈",
            "The supplied category term is 眼霜",
        )
    )
    raw_registry = next(
        item
        for item in stage_4["payload"]["source_registry"]
        if item["source_ref"] == "source-001"
    )
    raw_registry["content_sha256"] = hashlib.sha256(
        raw_source_text.encode("utf-8")
    ).hexdigest()
    raw_registry["evidence_excerpt"] = raw_source_text

    stage_5 = helpers[STAGES[4]].valid_artifact()
    stage_6 = helpers[STAGES[5]].valid_composed_artifact()

    return [stage_1, stage_2, stage_3, stage_4, stage_5, stage_6], validators


class SixStageEndToEndFixtureTests(unittest.TestCase):
    def test_all_six_handoffs_validate_as_one_chain(self) -> None:
        artifacts, validators = six_stage_fixture()
        stage_1, stage_2, stage_3, stage_4, stage_5, stage_6 = artifacts
        source_documents = {
            "source-001": next(
                item["evidence_excerpt"]
                for item in stage_4["payload"]["source_registry"]
                if item["source_ref"] == "source-001"
            )
        }
        results = (
            validators[0].validate_document(stage_1),
            validators[1].validate_document(stage_2, stage_1),
            validators[2].validate_document(stage_3, stage_2),
            validators[3].validate(
                stage_4,
                [stage_1, stage_2, stage_3],
                source_documents,
            ),
            validators[4].validate(stage_5, stage_4),
            validators[5].validate(stage_6, stage_5),
        )
        for stage_number, errors in enumerate(results, 1):
            with self.subTest(stage=stage_number):
                self.assertEqual(errors, [])

    def test_coordinated_number_tampering_stops_at_stage_four(self) -> None:
        artifacts, validators = six_stage_fixture()
        stage_1, stage_2, stage_3, stage_4, stage_5, stage_6 = artifacts
        original_source = next(
            item["evidence_excerpt"]
            for item in stage_4["payload"]["source_registry"]
            if item["source_ref"] == "source-001"
        )

        def replace_number(value: object) -> object:
            if isinstance(value, dict):
                return {key: replace_number(item) for key, item in value.items()}
            if isinstance(value, list):
                return [replace_number(item) for item in value]
            if isinstance(value, str):
                return value.replace("199", "999")
            if value == 199:
                return 999
            return value

        stage_4 = replace_number(stage_4)
        stage_5 = replace_number(stage_5)
        stage_6 = replace_number(stage_6)
        assert isinstance(stage_4, dict)
        assert isinstance(stage_5, dict)
        assert isinstance(stage_6, dict)
        forged_excerpt = next(
            item["evidence_excerpt"]
            for item in stage_4["payload"]["source_registry"]
            if item["source_ref"] == "source-001"
        )
        next(
            item
            for item in stage_4["payload"]["source_registry"]
            if item["source_ref"] == "source-001"
        )["content_sha256"] = hashlib.sha256(
            forged_excerpt.encode("utf-8")
        ).hexdigest()

        stage_4_errors = validators[3].validate(
            stage_4,
            [stage_1, stage_2, stage_3],
            {"source-001": original_source},
        )
        self.assertTrue(stage_4_errors)
        self.assertTrue(
            any(
                "source document" in error or "exact substring" in error
                for error in stage_4_errors
            )
        )


if __name__ == "__main__":
    unittest.main()

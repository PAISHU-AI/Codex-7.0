#!/usr/bin/env python3

from __future__ import annotations

import copy
import importlib.util
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("validate_artifact.py")
SPEC = importlib.util.spec_from_file_location("review_pain_validator", MODULE_PATH)
assert SPEC and SPEC.loader
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


def valid_artifact() -> dict:
    return {
        "schema_version": "commerce-content-pipeline/v1",
        "artifact_type": "review-pain-map",
        "artifact_id": "review-map-001",
        "source_refs": ["reviews.csv#row-2", "reviews.csv#row-3"],
        "assumptions": [],
        "unknowns": [],
        "warnings": [],
        "status": "ready",
        "payload": {
            "input_record_count": 2,
            "unique_review_unit_count": 2,
            "theme_count": 1,
            "themes": [
                {
                    "theme_id": "theme-001",
                    "pain": "到货时间超过预期",
                    "frequency": 2,
                    "evidence_quotes": [
                        {
                            "quote": "等了很久还没收到",
                            "review_unit_id": "unit-a",
                            "source_ref": "reviews.csv#row-2",
                        },
                        {
                            "quote": "等了很久还没收到",
                            "review_unit_id": "unit-b",
                            "source_ref": "reviews.csv#row-3",
                        },
                    ],
                    "source_refs": ["reviews.csv#row-2", "reviews.csv#row-3"],
                    "content_direction": "说明发货节点、预计时效和异常查询入口",
                    "keywords": ["等了很久", "没收到", "到货"],
                }
            ],
        },
    }


class ReviewPainValidatorTests(unittest.TestCase):
    def test_accepts_same_complaint_from_distinct_review_units(self) -> None:
        self.assertEqual(VALIDATOR.validate_document(valid_artifact()), [])

    def test_rejects_duplicate_count_within_one_submission(self) -> None:
        artifact = copy.deepcopy(valid_artifact())
        evidence = artifact["payload"]["themes"][0]["evidence_quotes"]
        evidence[1]["review_unit_id"] = "unit-a"
        errors = VALIDATOR.validate_document(artifact)
        self.assertTrue(any("repeats review_unit_id" in error for error in errors))
        self.assertTrue(any("frequency must equal" in error for error in errors))

    def test_rejects_theme_count_drift(self) -> None:
        artifact = copy.deepcopy(valid_artifact())
        artifact["payload"]["theme_count"] = 2
        errors = VALIDATOR.validate_document(artifact)
        self.assertIn(
            "payload.theme_count must equal len(payload.themes)", errors
        )

    def test_rejects_untraceable_evidence(self) -> None:
        artifact = copy.deepcopy(valid_artifact())
        artifact["payload"]["themes"][0]["evidence_quotes"][0][
            "source_ref"
        ] = "missing-source"
        errors = VALIDATOR.validate_document(artifact)
        self.assertTrue(any("must cover all evidence" in error for error in errors))

    def test_rejects_noncanonical_artifact_id(self) -> None:
        artifact = copy.deepcopy(valid_artifact())
        artifact["artifact_id"] = "review_map_001"
        errors = VALIDATOR.validate_document(artifact)
        self.assertTrue(any("kebab-case or RFC 4122 UUID" in error for error in errors))


if __name__ == "__main__":
    unittest.main()

#!/usr/bin/env python3

from __future__ import annotations

import copy
import importlib.util
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("validate_artifact.py")
SPEC = importlib.util.spec_from_file_location("niche_entry_validator", MODULE_PATH)
assert SPEC and SPEC.loader
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


def upstream_artifact() -> dict:
    return {
        "schema_version": "commerce-content-pipeline/v1",
        "artifact_type": "review-pain-map",
        "artifact_id": "review-map-001",
        "source_refs": ["reviews.csv#row-2"],
        "assumptions": [],
        "unknowns": [],
        "warnings": [],
        "status": "ready",
        "payload": {
            "themes": [
                {
                    "theme_id": "theme-001",
                    "frequency": 1,
                    "evidence_quotes": [
                        {
                            "quote": "午后很快又饿",
                            "review_unit_id": "unit-a",
                            "source_ref": "reviews.csv#row-2",
                        }
                    ],
                    "source_refs": ["reviews.csv#row-2"],
                }
            ]
        },
    }


def valid_artifact(*, composed: bool = True) -> dict:
    source_refs = [
        "product-brief.md#product",
        "audience-notes.md#scope",
        "competitor-notes.md#scene-1",
        "reviews.csv#row-2",
    ]
    if composed:
        source_refs.append("artifact:review-pain-map:review-map-001")
        theme_id = "theme-001"
        frequency = 1
        warnings = []
    else:
        theme_id = "local-evidence-001"
        frequency = None
        warnings = ["独立定性材料无法可靠计算提交频次，frequency 保留 null"]
    return {
        "schema_version": "commerce-content-pipeline/v1",
        "artifact_type": "niche-entry-map",
        "artifact_id": "niche-map-001",
        "source_refs": source_refs,
        "assumptions": [],
        "unknowns": [],
        "warnings": warnings,
        "status": "ready",
        "payload": {
            "product_name": "用户提供的代餐产品",
            "audience_scope": "用户提供的通勤减脂人群",
            "pain_concentration": [
                {
                    "theme_id": theme_id,
                    "frequency": frequency,
                    "observation": (
                        "该痛点继承上游可追溯频次"
                        if composed
                        else "定性材料支持痛点存在，但无法可靠计算提交频次"
                    ),
                    "source_refs": ["reviews.csv#row-2"],
                }
            ],
            "emotion_evidence": [],
            "competitor_scenes": [
                {
                    "competitor_ref": "竞品组A",
                    "scene": "低卡饮食",
                    "source_refs": ["competitor-notes.md#scene-1"],
                }
            ],
            "candidate_count": 1,
            "entries": [
                {
                    "entry_id": "entry-001",
                    "target_segment": "午餐后无法补餐且通勤时间长的人群",
                    "segment_dimensions": ["午后无法补餐", "通勤时间长"],
                    "core_pain": "午后很快又饿",
                    "evidence_theme_ids": [theme_id],
                    "evidence_quotes": [
                        {
                            "quote": "午后很快又饿",
                            "theme_id": theme_id,
                            "source_ref": "reviews.csv#row-2",
                        }
                    ],
                    "competitor_reference": {
                        "scene": "低卡饮食",
                        "coverage_gap": "材料未显示对午后补餐限制的重点覆盖",
                        "source_refs": ["competitor-notes.md#scene-1"],
                    },
                    "differentiation": "把宽泛低卡场景收窄到午后无法补餐的使用限制",
                    "source_refs": [
                        "reviews.csv#row-2",
                        "competitor-notes.md#scene-1",
                    ],
                    "confidence": "supported",
                }
            ],
        },
    }


class NicheEntryValidatorTests(unittest.TestCase):
    def test_accepts_standalone_raw_evidence(self) -> None:
        self.assertEqual(VALIDATOR.validate_document(valid_artifact(composed=False)), [])

    def test_accepts_standalone_counted_frequency(self) -> None:
        artifact = valid_artifact(composed=False)
        artifact["payload"]["pain_concentration"][0]["frequency"] = 2
        artifact["warnings"] = []
        self.assertEqual(VALIDATOR.validate_document(artifact), [])

    def test_accepts_composed_artifact_with_valid_upstream(self) -> None:
        self.assertEqual(
            VALIDATOR.validate_document(valid_artifact(), upstream_artifact()), []
        )

    def test_requires_upstream_file_when_artifact_ref_is_present(self) -> None:
        errors = VALIDATOR.validate_document(valid_artifact())
        self.assertTrue(any("requires --upstream" in error for error in errors))

    def test_rejects_unknown_upstream_theme(self) -> None:
        artifact = copy.deepcopy(valid_artifact())
        entry = artifact["payload"]["entries"][0]
        entry["evidence_theme_ids"] = ["theme-missing"]
        entry["evidence_quotes"][0]["theme_id"] = "theme-missing"
        errors = VALIDATOR.validate_document(artifact, upstream_artifact())
        self.assertTrue(any("must exist in upstream themes" in error for error in errors))

    def test_rejects_composed_null_frequency(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["pain_concentration"][0]["frequency"] = None
        errors = VALIDATOR.validate_document(artifact, upstream_artifact())
        self.assertTrue(any("positive integer in composed mode" in error for error in errors))

    def test_rejects_composed_frequency_not_inherited(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["pain_concentration"][0]["frequency"] = 2
        errors = VALIDATOR.validate_document(artifact, upstream_artifact())
        self.assertTrue(any("must match upstream" in error for error in errors))

    def test_rejects_invalid_upstream_frequency_even_if_copied(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["pain_concentration"][0]["frequency"] = 2
        upstream = upstream_artifact()
        upstream["payload"]["themes"][0]["frequency"] = 2
        errors = VALIDATOR.validate_document(artifact, upstream)
        self.assertTrue(
            any(
                "frequency must equal unique evidence review_unit_id count" in error
                for error in errors
            )
        )

    def test_rejects_composed_theme_sources_not_inherited(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["pain_concentration"][0]["source_refs"] = [
            "reviews.csv#row-99"
        ]
        artifact["source_refs"].append("reviews.csv#row-99")
        errors = VALIDATOR.validate_document(artifact, upstream_artifact())
        self.assertTrue(
            any("must exactly match upstream theme sources" in error for error in errors)
        )

    def test_rejects_composed_forged_quote(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["entries"][0]["evidence_quotes"][0]["quote"] = (
            "午后完全不会饿"
        )
        errors = VALIDATOR.validate_document(artifact, upstream_artifact())
        self.assertTrue(
            any("must exactly match upstream evidence" in error for error in errors)
        )

    def test_rejects_composed_forged_quote_source(self) -> None:
        artifact = valid_artifact()
        quote = artifact["payload"]["entries"][0]["evidence_quotes"][0]
        quote["source_ref"] = "reviews.csv#row-99"
        artifact["payload"]["entries"][0]["source_refs"].append(
            "reviews.csv#row-99"
        )
        artifact["source_refs"].append("reviews.csv#row-99")
        errors = VALIDATOR.validate_document(artifact, upstream_artifact())
        self.assertTrue(
            any("must exactly match upstream evidence" in error for error in errors)
        )

    def test_rejects_composed_forged_emotion_evidence(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["emotion_evidence"] = [
            {
                "theme_id": "theme-001",
                "quote": "气得我睡不着",
                "signal": "包含强烈负面措辞",
                "source_ref": "reviews.csv#row-2",
            }
        ]
        errors = VALIDATOR.validate_document(artifact, upstream_artifact())
        self.assertTrue(
            any("must exactly match upstream evidence" in error for error in errors)
        )

    def test_rejects_undisclosed_standalone_unknown_frequency(self) -> None:
        artifact = valid_artifact(composed=False)
        artifact["warnings"] = []
        errors = VALIDATOR.validate_document(artifact)
        self.assertIn(
            "standalone null frequency must be disclosed in unknowns or warnings",
            errors,
        )

    def test_rejects_unrelated_warning_for_unknown_frequency(self) -> None:
        artifact = valid_artifact(composed=False)
        artifact["warnings"] = ["样本仅为用户当前提供材料"]
        errors = VALIDATOR.validate_document(artifact)
        self.assertIn(
            "standalone null frequency must be disclosed in unknowns or warnings",
            errors,
        )

    def test_rejects_invalid_standalone_frequency(self) -> None:
        artifact = valid_artifact(composed=False)
        artifact["payload"]["pain_concentration"][0]["frequency"] = "unknown"
        errors = VALIDATOR.validate_document(artifact)
        self.assertTrue(
            any("null or a positive integer in standalone mode" in error for error in errors)
        )

    def test_rejects_missing_standalone_frequency_key(self) -> None:
        artifact = valid_artifact(composed=False)
        del artifact["payload"]["pain_concentration"][0]["frequency"]
        errors = VALIDATOR.validate_document(artifact)
        self.assertTrue(any("missing keys: frequency" in error for error in errors))

    def test_rejects_extra_envelope_field(self) -> None:
        artifact = valid_artifact(composed=False)
        artifact["mode"] = "standalone"
        errors = VALIDATOR.validate_document(artifact)
        self.assertIn("unexpected envelope keys: mode", errors)

    def test_rejects_noncanonical_artifact_id(self) -> None:
        artifact = copy.deepcopy(valid_artifact(composed=False))
        artifact["artifact_id"] = "niche_map_001"
        errors = VALIDATOR.validate_document(artifact)
        self.assertTrue(any("kebab-case or RFC 4122 UUID" in error for error in errors))


if __name__ == "__main__":
    unittest.main()

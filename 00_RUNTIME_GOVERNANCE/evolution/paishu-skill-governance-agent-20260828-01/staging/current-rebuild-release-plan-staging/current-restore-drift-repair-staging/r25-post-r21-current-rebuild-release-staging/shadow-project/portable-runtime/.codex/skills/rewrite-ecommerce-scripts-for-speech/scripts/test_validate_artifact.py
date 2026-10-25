#!/usr/bin/env python3
"""Regression tests for spoken-script-batch validation."""

from __future__ import annotations

import copy
import unittest

from validate_artifact import validate


POSITIONS = [
    {"segment": "hook", "sentence_index": 1, "second": 1},
    {"segment": "sell-point", "sentence_index": 1, "second": 8},
    {"segment": "sell-point", "sentence_index": 1, "second": 18},
    {"segment": "reason-cta", "sentence_index": 1, "second": 35},
]
AFTER_POSITIONS = [
    {"segment": "hook", "sentence_index": 1, "second": 2},
    {"segment": "sell-point", "sentence_index": 1, "second": 9},
    {"segment": "sell-point", "sentence_index": 1, "second": 17},
    {"segment": "reason-cta", "sentence_index": 1, "second": 34},
]


def valid_artifact() -> dict:
    return {
        "schema_version": "commerce-content-pipeline/v1",
        "artifact_type": "spoken-script-batch",
        "artifact_id": "spoken-batch-001",
        "source_refs": ["user-file:hook-script-batch", "source-001"],
        "assumptions": [],
        "unknowns": [],
        "warnings": ["Current official and platform review remains required before publication"],
        "status": "ready",
        "payload": {
            "source_hook_artifact_id": "hook-batch-001",
            "script_count": 1,
            "compliance_check": {
                "checked_at": "2026-07-17T12:00:00+08:00",
                "jurisdiction": "CN",
                "platform": "test-platform",
                "reviewer": "content-compliance-owner",
                "account_type": "merchant-account",
                "content_type": "short-video",
                "product_category": "cosmetics",
                "commercial_attributes": ["organic-product-promotion"],
                "review_targets": ["fact-001", "spoken-script-001"],
                "rule_refs": ["official-rule:test-fixture"],
                "static_prescreen_only": True,
                "decision": "reviewed-with-sources",
            },
            "fact_index": [
                {
                    "fact_id": "fact-001",
                    "source_ref": "source-001",
                    "kind": "verified-number",
                    "statement": "Current price is 199 CNY",
                }
            ],
            "scripts": [
                {
                    "script_id": "spoken-script-001",
                    "source_script_id": "hook-script-001",
                    "ordinal": 1,
                    "hook_category": "pain",
                    "core_term": "黑眼圈",
                    "source_segments": {
                        "hook": {"time_range": "0-5s", "text": "黑眼圈的人先停一下。"},
                        "sell-point": {"time_range": "5-30s", "text": "资料写的是黑眼圈这款当前售价199元，先把黑眼圈对应的信息看清。"},
                        "reason-cta": {"time_range": "30-60s", "text": "需要核对黑眼圈资料，再决定下一步。"},
                    },
                    "rewritten_segments": {
                        "hook": {"time_range": "0-5s", "text": "黑眼圈的，先停一下。"},
                        "sell-point": {"time_range": "5-30s", "text": "资料里写着黑眼圈这款现在价格是199元，先看清黑眼圈的信息。"},
                        "reason-cta": {"time_range": "30-60s", "text": "先核对黑眼圈资料，再决定。"},
                    },
                    "protected_terms": [
                        {
                            "text": "黑眼圈",
                            "before_count": 4,
                            "after_count": 4,
                            "before_positions": POSITIONS,
                            "after_positions": [dict(item) for item in AFTER_POSITIONS],
                        }
                    ],
                    "source_fact_mentions": [
                        {
                            "surface": "当前售价199元",
                            "fact_id": "fact-001",
                            "source_ref": "source-001",
                            "kind": "product-fact",
                        }
                    ],
                    "rewritten_fact_mentions": [
                        {
                            "surface": "价格是199元",
                            "fact_id": "fact-001",
                            "source_ref": "source-001",
                            "kind": "product-fact",
                        }
                    ],
                    "source_number_mentions": [
                        {"surface": "199元", "fact_id": "fact-001", "source_ref": "source-001"}
                    ],
                    "rewritten_number_mentions": [
                        {"surface": "199元", "fact_id": "fact-001", "source_ref": "source-001"}
                    ],
                    "modification_log": {
                        "colloquial_changes": ["shortened written phrasing"],
                        "number_changes": [],
                        "scene_changes": [],
                    },
                    "structure_unchanged": True,
                    "new_experience_claims": [],
                    "unsupported_scene_additions": [],
                    "risk_review": {
                        "input_flags": [],
                        "output_flags": [],
                        "risk_not_increased": True,
                        "official_check_required": True,
                        "platform_check_required": True,
                        "note": "Static screening does not replace current official and platform review",
                    },
                    "readiness": "shooting-draft",
                }
            ],
        },
    }


def valid_upstream() -> dict:
    artifact = valid_artifact()
    script = artifact["payload"]["scripts"][0]
    return {
        "schema_version": "commerce-content-pipeline/v1",
        "artifact_type": "hook-script-batch",
        "artifact_id": "hook-batch-001",
        "source_refs": [
            "artifact:commerce-master-kb:commerce-kb-001",
            "source-001",
        ],
        "assumptions": [],
        "unknowns": [],
        "warnings": [],
        "status": "ready",
        "payload": {
            "source_kb_artifact_id": "commerce-kb-001",
            "requested_count": 1,
            "category_targets": {"audience": 0, "pain": 1, "category": 0},
            "compliance_check": copy.deepcopy(
                artifact["payload"]["compliance_check"]
            ),
            "fact_index": copy.deepcopy(artifact["payload"]["fact_index"]),
            "scripts": [
                {
                    "script_id": script["source_script_id"],
                    "ordinal": script["ordinal"],
                    "hook_category": script["hook_category"],
                    "core_term": script["core_term"],
                    "segments": copy.deepcopy(script["source_segments"]),
                    "core_term_occurrences": copy.deepcopy(
                        script["protected_terms"][0]["before_positions"]
                    ),
                    "fact_mentions": copy.deepcopy(script["source_fact_mentions"]),
                    "number_mentions": copy.deepcopy(
                        script["source_number_mentions"]
                    ),
                    "risk_review": {
                        "static_flags": [],
                        "official_check_required": True,
                        "platform_check_required": True,
                        "note": "Static screening does not replace current review",
                    },
                }
            ],
        },
    }


def valid_composed_artifact() -> dict:
    artifact = valid_artifact()
    artifact["source_refs"][0] = "artifact:hook-script-batch:hook-batch-001"
    return artifact


class ValidateArtifactTests(unittest.TestCase):
    def test_accepts_valid_artifact(self) -> None:
        self.assertEqual(validate(valid_artifact()), [])

    def test_accepts_batch_range_one_to_fifteen(self) -> None:
        artifact = valid_artifact()
        template = artifact["payload"]["scripts"][0]
        scripts = []
        for ordinal in range(1, 16):
            script = {
                **template,
                "script_id": f"spoken-script-{ordinal:03d}",
                "source_script_id": f"hook-script-{ordinal:03d}",
                "ordinal": ordinal,
            }
            scripts.append(script)
        artifact["payload"]["scripts"] = scripts
        artifact["payload"]["script_count"] = 15
        self.assertEqual(validate(artifact), [])

    def test_rejects_changed_core_term_frequency(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["scripts"][0]["rewritten_segments"]["reason-cta"]["text"] = "先核对资料，再决定。"
        self.assertTrue(any("rewritten text count" in error for error in validate(artifact)))

    def test_allows_reestimated_seconds_when_sentence_anchor_is_unchanged(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["scripts"][0]["protected_terms"][0]["after_positions"][0]["second"] = 4
        self.assertEqual(validate(artifact), [])

    def test_rejects_changed_core_term_sentence_anchor(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["scripts"][0]["protected_terms"][0]["after_positions"][
            0
        ]["sentence_index"] = 2
        self.assertTrue(
            any("segment/sentence anchors" in error for error in validate(artifact))
        )

    def test_rejects_untraced_new_number(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["scripts"][0]["rewritten_segments"]["reason-cta"]["text"] += " 7天。"
        self.assertTrue(any("untraced Arabic digit" in error for error in validate(artifact)))

    def test_rejects_unsupported_scene_or_experience(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["scripts"][0]["unsupported_scene_additions"] = ["invented office scene"]
        artifact["payload"]["scripts"][0]["new_experience_claims"] = ["I used it personally"]
        errors = validate(artifact)
        self.assertTrue(any("unsupported_scene_additions must be empty" in error for error in errors))
        self.assertTrue(any("new_experience_claims must be empty" in error for error in errors))

    def test_new_risk_requires_review(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["scripts"][0]["risk_review"]["output_flags"] = ["new-absolute-claim"]
        self.assertTrue(any("new risk flags require needs-review" in error for error in validate(artifact)))

    def test_rejects_number_tampered_from_199_to_999(self) -> None:
        artifact = valid_artifact()
        script = artifact["payload"]["scripts"][0]
        script["rewritten_segments"]["sell-point"]["text"] = script[
            "rewritten_segments"
        ]["sell-point"]["text"].replace("199", "999")
        script["rewritten_fact_mentions"][0]["surface"] = "价格是999元"
        script["rewritten_number_mentions"][0]["surface"] = "999元"
        errors = validate(artifact)
        self.assertTrue(any("numeric value must match" in error for error in errors))
        self.assertTrue(any("number mention set changed" in error for error in errors))

    def test_composed_input_flags_must_inherit_upstream_static_flags(self) -> None:
        artifact = valid_composed_artifact()
        upstream = valid_upstream()
        upstream["payload"]["scripts"][0]["risk_review"]["static_flags"] = [
            "source-risk"
        ]
        errors = validate(artifact, upstream)
        self.assertTrue(
            any("must exactly inherit upstream static_flags" in error for error in errors)
        )
        artifact["payload"]["scripts"][0]["risk_review"]["input_flags"] = [
            "source-risk"
        ]
        self.assertEqual(validate(artifact, upstream), [])

    def test_compliance_schema_requires_commercial_scope(self) -> None:
        artifact = valid_artifact()
        del artifact["payload"]["compliance_check"]["commercial_attributes"]
        errors = validate(artifact)
        self.assertTrue(any("missing or unsupported fields" in error for error in errors))

    def test_unconfirmed_rules_require_review_status_and_readiness(self) -> None:
        artifact = valid_artifact()
        check = artifact["payload"]["compliance_check"]
        check["checked_at"] = ""
        check["reviewer"] = ""
        check["rule_refs"] = []
        check["decision"] = "needs-current-review"
        errors = validate(artifact)
        self.assertTrue(any("top-level status=needs-review" in error for error in errors))
        artifact["status"] = "needs-review"
        artifact["payload"]["scripts"][0]["readiness"] = "needs-review"
        self.assertEqual(validate(artifact), [])

    def test_accepts_composed_artifact_with_verified_upstream(self) -> None:
        self.assertEqual(
            validate(valid_composed_artifact(), valid_upstream()),
            [],
        )

    def test_rejects_upstream_reference_without_upstream_file(self) -> None:
        errors = validate(valid_composed_artifact())
        self.assertTrue(any("requires --upstream" in error for error in errors))

    def test_rejects_source_snapshot_changed_from_upstream(self) -> None:
        artifact = valid_composed_artifact()
        artifact["payload"]["scripts"][0]["source_segments"]["hook"][
            "text"
        ] = "黑眼圈用户先停一下。"
        errors = validate(artifact, valid_upstream())
        self.assertTrue(any("exactly equal upstream segments" in error for error in errors))

    def test_rejects_fact_projection_changed_from_upstream(self) -> None:
        artifact = valid_composed_artifact()
        artifact["payload"]["fact_index"][0]["statement"] = "Changed statement"
        errors = validate(artifact, valid_upstream())
        self.assertTrue(any("exactly project" in error for error in errors))

    def test_rejects_falsified_protected_term_segment(self) -> None:
        artifact = valid_artifact()
        script = artifact["payload"]["scripts"][0]
        script["source_segments"]["hook"]["text"] = "先停一下。"
        script["rewritten_segments"]["hook"]["text"] = "先停一下。"
        script["source_segments"]["sell-point"]["text"] += " 黑眼圈。"
        script["rewritten_segments"]["sell-point"]["text"] += " 黑眼圈。"
        errors = validate(artifact)
        self.assertTrue(any("position segment counts" in error for error in errors))

    def test_accepts_empty_needs_input_without_invented_upstream(self) -> None:
        artifact = valid_artifact()
        artifact["status"] = "needs-input"
        artifact["source_refs"] = []
        artifact["unknowns"] = ["需要 hook-script-batch 与核心词基线"]
        artifact["payload"]["source_hook_artifact_id"] = ""
        artifact["payload"]["script_count"] = 0
        artifact["payload"]["fact_index"] = []
        artifact["payload"]["scripts"] = []
        self.assertEqual(validate(artifact), [])


if __name__ == "__main__":
    unittest.main()

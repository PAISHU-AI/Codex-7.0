#!/usr/bin/env python3
"""Regression tests for hook-script-batch validation."""

from __future__ import annotations

import copy
import unittest

from validate_artifact import validate


def valid_upstream() -> dict:
    return {
        "schema_version": "commerce-content-pipeline/v1",
        "artifact_type": "commerce-master-kb",
        "artifact_id": "commerce-kb-001",
        "source_refs": ["source-001"],
        "assumptions": [],
        "unknowns": [],
        "warnings": [],
        "status": "ready",
        "payload": {
            "facts": [
                {
                    "fact_id": "fact-001",
                    "source_ref": "source-001",
                    "statement": "Current price is 199 CNY",
                    "kind": "price",
                    "verified": True,
                },
                {
                    "fact_id": "fact-002",
                    "source_ref": "source-001",
                    "statement": "The supplied pain term is 黑眼圈",
                    "kind": "pain-term",
                    "verified": True,
                },
            ],
            "audience_terms": [
                {
                    "term": "新手买家",
                    "fact_id": "fact-002",
                    "source_ref": "source-001",
                }
            ],
            "pain_terms": [
                {
                    "term": "黑眼圈",
                    "fact_id": "fact-002",
                    "source_ref": "source-001",
                }
            ],
            "category_terms": [
                {
                    "term": "眼霜",
                    "fact_id": "fact-002",
                    "source_ref": "source-001",
                }
            ],
            "verified_numbers": [
                {
                    "surface": "199 CNY",
                    "value": 199,
                    "unit": "CNY",
                    "meaning": "current price",
                    "fact_id": "fact-001",
                    "source_ref": "source-001",
                }
            ],
        },
    }


def valid_artifact() -> dict:
    return {
        "schema_version": "commerce-content-pipeline/v1",
        "artifact_type": "hook-script-batch",
        "artifact_id": "hook-batch-001",
        "source_refs": ["artifact:commerce-master-kb:commerce-kb-001", "source-001"],
        "assumptions": [],
        "unknowns": [],
        "warnings": ["Official and platform review is still required"],
        "status": "ready",
        "payload": {
            "source_kb_artifact_id": "commerce-kb-001",
            "requested_count": 1,
            "category_targets": {"audience": 0, "pain": 1, "category": 0},
            "compliance_check": {
                "checked_at": "2026-07-17T12:00:00+08:00",
                "jurisdiction": "CN",
                "platform": "test-platform",
                "reviewer": "content-compliance-owner",
                "account_type": "merchant-account",
                "content_type": "short-video",
                "product_category": "cosmetics",
                "commercial_attributes": ["organic-product-promotion"],
                "review_targets": ["fact-001", "hook-script-001"],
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
                    "script_id": "hook-script-001",
                    "ordinal": 1,
                    "hook_category": "pain",
                    "core_term": "黑眼圈",
                    "segments": {
                        "hook": {"time_range": "0-5s", "text": "黑眼圈的人先停一下。"},
                        "sell-point": {"time_range": "5-30s", "text": "资料写的是黑眼圈这款当前售价199元，先把黑眼圈对应的信息看清。"},
                        "reason-cta": {"time_range": "30-60s", "text": "需要核对黑眼圈资料，再决定下一步。"},
                    },
                    "core_term_occurrences": [
                        {"segment": "hook", "sentence_index": 1, "second": 1},
                        {"segment": "sell-point", "sentence_index": 1, "second": 8},
                        {"segment": "sell-point", "sentence_index": 1, "second": 18},
                        {"segment": "reason-cta", "sentence_index": 1, "second": 35},
                    ],
                    "fact_mentions": [
                        {
                            "surface": "当前售价199元",
                            "fact_id": "fact-001",
                            "source_ref": "source-001",
                            "kind": "product-fact",
                        }
                    ],
                    "number_mentions": [
                        {"surface": "199元", "fact_id": "fact-001", "source_ref": "source-001"}
                    ],
                    "risk_review": {
                        "static_flags": [],
                        "official_check_required": True,
                        "platform_check_required": True,
                        "note": "Static screening does not replace current official and platform review",
                    },
                    "readiness": "review-required",
                }
            ],
        },
    }


class ValidateArtifactTests(unittest.TestCase):
    def test_accepts_valid_artifact(self) -> None:
        self.assertEqual(validate(valid_artifact(), valid_upstream()), [])

    def test_rejects_untraced_number(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["scripts"][0]["segments"]["reason-cta"]["text"] += " 7天。"
        self.assertTrue(
            any(
                "not covered by number_mentions" in error
                for error in validate(artifact, valid_upstream())
            )
        )

    def test_rejects_ready_without_verified_number(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["fact_index"][0]["kind"] = "product-fact"
        self.assertTrue(
            any(
                "verified-number" in error
                for error in validate(artifact, valid_upstream())
            )
        )

    def test_requires_current_rule_review_flags(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["scripts"][0]["risk_review"]["platform_check_required"] = False
        self.assertTrue(
            any(
                "platform_check_required" in error
                for error in validate(artifact, valid_upstream())
            )
        )

    def test_completed_compliance_review_requires_sources(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["compliance_check"]["rule_refs"] = []
        self.assertTrue(
            any(
                "required after current review" in error
                for error in validate(artifact, valid_upstream())
            )
        )

    def test_compliance_schema_requires_scope_fields(self) -> None:
        artifact = valid_artifact()
        del artifact["payload"]["compliance_check"]["account_type"]
        errors = validate(artifact, valid_upstream())
        self.assertTrue(any("missing or unsupported fields" in error for error in errors))

    def test_unconfirmed_current_rules_require_top_level_review(self) -> None:
        artifact = valid_artifact()
        check = artifact["payload"]["compliance_check"]
        check["checked_at"] = ""
        check["reviewer"] = ""
        check["rule_refs"] = []
        check["decision"] = "needs-current-review"
        errors = validate(artifact, valid_upstream())
        self.assertTrue(
            any("top-level status=needs-review" in error for error in errors)
        )
        artifact["status"] = "needs-review"
        self.assertEqual(validate(artifact, valid_upstream()), [])

    def test_rejects_number_surface_tampered_away_from_fact(self) -> None:
        artifact = valid_artifact()
        script = artifact["payload"]["scripts"][0]
        script["segments"]["sell-point"]["text"] = script["segments"][
            "sell-point"
        ]["text"].replace("199", "999")
        script["fact_mentions"][0]["surface"] = "当前售价999元"
        script["number_mentions"][0]["surface"] = "999元"
        errors = validate(artifact, valid_upstream())
        self.assertTrue(any("numeric value must match" in error for error in errors))

    def test_static_risk_flag_cannot_pass_as_ready(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["scripts"][0]["risk_review"]["static_flags"] = [
            "absolute-claim"
        ]
        errors = validate(artifact, valid_upstream())
        self.assertTrue(any("static_flags require needs-review" in error for error in errors))

    def test_rejects_falsified_sentence_anchor(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["scripts"][0]["core_term_occurrences"][1][
            "sentence_index"
        ] = 2
        errors = validate(artifact, valid_upstream())
        self.assertTrue(any("segment/sentence anchors" in error for error in errors))

    def test_accepts_empty_needs_input_when_kb_is_missing(self) -> None:
        artifact = valid_artifact()
        artifact["status"] = "needs-input"
        artifact["unknowns"] = ["commerce-master-kb is missing"]
        artifact["source_refs"] = ["user-message:current-request"]
        artifact["payload"]["source_kb_artifact_id"] = ""
        artifact["payload"]["fact_index"] = []
        artifact["payload"]["scripts"] = []
        self.assertEqual(validate(artifact), [])

    def test_accepts_empty_sources_when_kb_is_missing(self) -> None:
        artifact = valid_artifact()
        artifact["status"] = "needs-input"
        artifact["unknowns"] = ["commerce-master-kb is missing"]
        artifact["source_refs"] = []
        artifact["payload"]["source_kb_artifact_id"] = ""
        artifact["payload"]["fact_index"] = []
        artifact["payload"]["scripts"] = []
        self.assertEqual(validate(artifact), [])

    def test_rejects_direct_shoot_readiness(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["scripts"][0]["readiness"] = "ready-to-shoot"
        self.assertTrue(
            any(
                "review-required or needs-input" in error
                for error in validate(artifact, valid_upstream())
            )
        )

    def test_accepts_default_five_five_five_distribution(self) -> None:
        artifact = valid_artifact()
        template = artifact["payload"]["scripts"][0]
        scripts = []
        categories = ["audience"] * 5 + ["pain"] * 5 + ["category"] * 5
        for ordinal, category in enumerate(categories, 1):
            script = copy.deepcopy(template)
            script["script_id"] = f"hook-script-{ordinal:03d}"
            script["ordinal"] = ordinal
            script["hook_category"] = category
            matching_term = {
                "audience": "新手买家",
                "pain": "黑眼圈",
                "category": "眼霜",
            }[category]
            script["core_term"] = matching_term
            for segment in script["segments"].values():
                segment["text"] = segment["text"].replace("黑眼圈", matching_term)
            scripts.append(script)
        artifact["payload"]["requested_count"] = 15
        artifact["payload"]["category_targets"] = {
            "audience": 5,
            "pain": 5,
            "category": 5,
        }
        artifact["payload"]["scripts"] = scripts
        self.assertEqual(validate(artifact, valid_upstream()), [])

    def test_rejects_falsified_category_distribution(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["category_targets"] = {
            "audience": 1,
            "pain": 0,
            "category": 0,
        }
        self.assertTrue(
            any(
                "actual hook_category counts" in error
                for error in validate(artifact, valid_upstream())
            )
        )

    def test_rejects_falsified_core_term_segment(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["scripts"][0]["segments"]["hook"]["text"] = "先停一下。"
        artifact["payload"]["scripts"][0]["segments"]["sell-point"]["text"] += " 黑眼圈。"
        self.assertTrue(
            any(
                "occurrence segment counts" in error
                for error in validate(artifact, valid_upstream())
            )
        )

    def test_rejects_declared_upstream_without_upstream_argument(self) -> None:
        errors = validate(valid_artifact())
        self.assertTrue(any("--upstream was not provided" in error for error in errors))

    def test_accepts_independent_artifact_without_upstream_reference(self) -> None:
        artifact = valid_artifact()
        artifact["source_refs"].remove("artifact:commerce-master-kb:commerce-kb-001")
        self.assertEqual(validate(artifact), [])

    def test_rejects_non_ready_or_mismatched_upstream(self) -> None:
        mutations = (
            ("schema_version", "commerce-content-pipeline/v2", "upstream.schema_version"),
            ("artifact_type", "wrong-type", "upstream.artifact_type"),
            ("artifact_id", "another-kb", "source_kb_artifact_id"),
            ("status", "needs-input", "upstream.status"),
        )
        for key, value, expected in mutations:
            with self.subTest(key=key):
                upstream = valid_upstream()
                upstream[key] = value
                self.assertTrue(
                    any(expected in error for error in validate(valid_artifact(), upstream))
                )

    def test_rejects_fabricated_fact_projection(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["fact_index"][0]["statement"] = "Invented price statement"
        self.assertTrue(
            any(
                "statement must match upstream fact" in error
                for error in validate(artifact, valid_upstream())
            )
        )

    def test_rejects_verified_number_absent_from_upstream_verified_numbers(self) -> None:
        upstream = valid_upstream()
        upstream["payload"]["verified_numbers"] = []
        self.assertTrue(
            any(
                "must come from upstream verified_numbers" in error
                for error in validate(valid_artifact(), upstream)
            )
        )

    def test_rejects_core_term_outside_matching_upstream_bucket(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["scripts"][0]["core_term"] = "眼霜"
        for segment in artifact["payload"]["scripts"][0]["segments"].values():
            segment["text"] = segment["text"].replace("黑眼圈", "眼霜")
        self.assertTrue(
            any(
                "core_term must exist in upstream pain_terms" in error
                for error in validate(artifact, valid_upstream())
            )
        )

    def test_missing_kb_state_rejects_fabricated_facts_or_scripts(self) -> None:
        base = valid_artifact()
        base["status"] = "needs-input"
        base["unknowns"] = ["commerce-master-kb is missing"]
        base["source_refs"] = []
        base["payload"]["source_kb_artifact_id"] = ""
        for field in ("fact_index", "scripts"):
            with self.subTest(field=field):
                artifact = copy.deepcopy(base)
                artifact["payload"]["fact_index"] = []
                artifact["payload"]["scripts"] = []
                artifact["payload"][field] = [
                    copy.deepcopy(valid_artifact()["payload"][field][0])
                ]
                self.assertTrue(
                    any(
                        f"requires {field}=[]" in error
                        for error in validate(artifact)
                    )
                )


if __name__ == "__main__":
    unittest.main()

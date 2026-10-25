#!/usr/bin/env python3
"""Regression tests for commerce-master-kb validation."""

from __future__ import annotations

import copy
import hashlib
import unittest

from validate_artifact import validate


MODULE_NAMES = (
    "basic_info",
    "customer_profile",
    "competitor_comparison",
    "transaction_cases",
    "sales_faq",
    "content_materials",
)
HOOK_BUCKETS = (
    "audience_terms",
    "pain_terms",
    "category_terms",
    "verified_numbers",
    "claims",
)
RAW_SOURCE_TEXT = "\n".join(
    (
        "Current price is 199 CNY",
        "The supplied audience term is first-time buyers",
        "The supplied pain term is hard to compare",
        "The supplied category term is demo product",
    )
)
RAW_SOURCE_SHA256 = hashlib.sha256(RAW_SOURCE_TEXT.encode("utf-8")).hexdigest()


def valid_source_documents() -> dict[str, str]:
    return {"source-001": RAW_SOURCE_TEXT}


def validate_with_sources(
    artifact: dict, upstreams: list[dict] | None = None
) -> list[str]:
    return validate(
        artifact,
        upstreams,
        source_documents=valid_source_documents(),
    )


def valid_artifact() -> dict:
    modules = {}
    diagnosis = []
    for name in MODULE_NAMES:
        status = "partial" if name == "basic_info" else "missing"
        missing = ["delivery method"] if name == "basic_info" else ["detail"]
        modules[name] = {"status": status, "items": [], "missing_fields": missing}
        diagnosis.append(
            {
                "module": name,
                "status": status,
                "missing": missing,
                "acquisition_action": f"collect current {name} source",
                "priority": "medium",
                "reason": "needed for audited knowledge use",
            }
        )
    modules["basic_info"]["items"] = [
        {"label": "price", "value": "199 CNY", "fact_ids": ["fact-001"]}
    ]
    return {
        "schema_version": "commerce-content-pipeline/v1",
        "artifact_type": "commerce-master-kb",
        "artifact_id": "commerce-kb-demo-001",
        "source_refs": ["source-001"],
        "assumptions": [],
        "unknowns": [],
        "warnings": [],
        "status": "ready",
        "payload": {
            "product_or_service_name": "Demo",
            "source_registry": [
                {
                    "source_ref": "source-001",
                    "label": "price sheet",
                    "source_type": "document",
                    "content_sha256": RAW_SOURCE_SHA256,
                    "evidence_excerpt": RAW_SOURCE_TEXT,
                }
            ],
            "facts": [
                {
                    "fact_id": "fact-001",
                    "statement": "Current price is 199 CNY",
                    "kind": "price",
                    "source_ref": "source-001",
                    "verified": True,
                },
                {
                    "fact_id": "fact-002",
                    "statement": "The supplied audience term is first-time buyers",
                    "kind": "audience-term",
                    "source_ref": "source-001",
                    "verified": True,
                },
                {
                    "fact_id": "fact-003",
                    "statement": "The supplied pain term is hard to compare",
                    "kind": "pain-term",
                    "source_ref": "source-001",
                    "verified": True,
                },
                {
                    "fact_id": "fact-004",
                    "statement": "The supplied category term is demo product",
                    "kind": "category-term",
                    "source_ref": "source-001",
                    "verified": True,
                },
            ],
            "modules": modules,
            "audience_terms": [
                {
                    "term": "first-time buyers",
                    "source_ref": "source-001",
                    "fact_id": "fact-002",
                }
            ],
            "pain_terms": [
                {
                    "term": "hard to compare",
                    "source_ref": "source-001",
                    "fact_id": "fact-003",
                }
            ],
            "category_terms": [
                {
                    "term": "demo product",
                    "source_ref": "source-001",
                    "fact_id": "fact-004",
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
            "claims": [
                {
                    "claim": "Current price is 199 CNY",
                    "fact_id": "fact-001",
                    "source_ref": "source-001",
                    "allowed_use": "price statement",
                }
            ],
            "diagnosis": diagnosis,
            "downstream_readiness": {
                "hook_script_forge": {
                    "status": "ready",
                    "blocking_fields": [],
                    "reason": "all five required script input buckets are available",
                }
            },
            "upstream_evidence_projection": {
                "review_themes": [],
                "niche_entries": [],
                "whitespace_candidates": [],
                "priority_directions": [],
            },
        },
    }


def valid_upstreams() -> list[dict]:
    review = {
        "schema_version": "commerce-content-pipeline/v1",
        "artifact_type": "review-pain-map",
        "artifact_id": "review-map-001",
        "source_refs": ["reviews.csv#row-2"],
        "assumptions": [],
        "unknowns": [],
        "warnings": [],
        "status": "ready",
        "payload": {
            "input_record_count": 1,
            "unique_review_unit_count": 1,
            "theme_count": 1,
            "themes": [
                {
                    "theme_id": "theme-001",
                    "pain": "午后很快又饿",
                    "frequency": 1,
                    "evidence_quotes": [
                        {
                            "quote": "午后很快又饿",
                            "review_unit_id": "unit-a",
                            "source_ref": "reviews.csv#row-2",
                        }
                    ],
                    "source_refs": ["reviews.csv#row-2"],
                    "content_direction": "解释午后补餐受限时的选择方法",
                    "keywords": ["午后", "很快", "又饿"],
                }
            ],
        },
    }
    niche = {
        "schema_version": "commerce-content-pipeline/v1",
        "artifact_type": "niche-entry-map",
        "artifact_id": "niche-map-001",
        "source_refs": [
            "product-brief.md#product",
            "audience-notes.md#scope",
            "competitor-notes.md#scene-1",
            "reviews.csv#row-2",
            "artifact:review-pain-map:review-map-001",
        ],
        "assumptions": [],
        "unknowns": [],
        "warnings": [],
        "status": "ready",
        "payload": {
            "product_name": "用户提供的代餐产品",
            "audience_scope": "用户提供的通勤减脂人群",
            "pain_concentration": [
                {
                    "theme_id": "theme-001",
                    "frequency": 1,
                    "observation": "该痛点在当前可追溯样本中出现一次",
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
                    "evidence_theme_ids": ["theme-001"],
                    "evidence_quotes": [
                        {
                            "quote": "午后很快又饿",
                            "theme_id": "theme-001",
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
    niche_ref = "artifact:niche-entry-map:niche-map-001"
    competitor_ref = "competitor-analysis.md#direction-a"
    demand_ref = "competitor-analysis.md#comment-signal-a"
    target = niche["payload"]["entries"][0]["target_segment"]
    pain = niche["payload"]["entries"][0]["core_pain"]
    whitespace = {
        "schema_version": "commerce-content-pipeline/v1",
        "artifact_type": "content-whitespace-map",
        "artifact_id": "whitespace-map-001",
        "source_refs": [niche_ref, competitor_ref, demand_ref],
        "assumptions": [],
        "unknowns": [],
        "warnings": [],
        "status": "ready",
        "payload": {
            "competitor_content_scope": "用户提供的竞品内容分析范围",
            "competitor_scene_matrix": [
                {
                    "direction_id": "direction-001",
                    "direction": "限制条件下的具体处理方法",
                    "coverage_level": "limited",
                    "competitor_refs": ["竞品样本组"],
                    "coverage_evidence": [
                        {"observation": "样本中仅有零散覆盖", "source_ref": competitor_ref}
                    ],
                    "source_refs": [competitor_ref],
                }
            ],
            "candidate_validations": [
                {
                    "entry_id": "entry-001",
                    "target_segment": target,
                    "core_pain": pain,
                    "matrix_direction_ids": ["direction-001"],
                    "coverage_level": "limited",
                    "coverage_evidence": [
                        {"observation": "样本中仅有零散覆盖", "source_ref": competitor_ref}
                    ],
                    "pseudo_gap_checks": [
                        {
                            "check": "sample-coverage",
                            "result": "cleared",
                            "evidence": "材料列出了纳入本次分析的竞品范围",
                            "source_refs": [competitor_ref],
                        }
                    ],
                    "demand_evidence_level": "direct-evidence",
                    "demand_evidence": [
                        {
                            "observation": "材料保留了针对该方向的明确用户请求",
                            "source_ref": demand_ref,
                        }
                    ],
                    "verdict": "validated",
                    "rationale": "根据覆盖观察、伪空白检查和需求证据形成结论",
                    "source_refs": [niche_ref, competitor_ref, demand_ref],
                }
            ],
            "priority_count": 1,
            "priority_directions": [
                {
                    "rank": 1,
                    "entry_id": "entry-001",
                    "direction": "限制条件下的具体处理方法",
                    "demand_evidence_level": "direct-evidence",
                    "why_competitors_miss": "当前样本仅有零散覆盖",
                    "why_users_need": "材料保留了针对该方向的明确请求",
                    "source_refs": [competitor_ref, demand_ref],
                }
            ],
        },
    }
    return [review, niche, whitespace]


def valid_composed_artifact() -> dict:
    artifact = copy.deepcopy(valid_artifact())
    review, niche, whitespace = valid_upstreams()
    refs = {
        "review": f"artifact:review-pain-map:{review['artifact_id']}",
        "niche": f"artifact:niche-entry-map:{niche['artifact_id']}",
        "whitespace": f"artifact:content-whitespace-map:{whitespace['artifact_id']}",
    }
    for key, ref in refs.items():
        artifact["source_refs"].append(ref)
        artifact["payload"]["source_registry"].append(
            {"source_ref": ref, "label": key, "source_type": "pipeline-artifact"}
        )
    projected_facts = [
        {
            "fact_id": "fact-005",
            "statement": "上游差评痛点：午后很快又饿",
            "kind": "review-pain",
            "source_ref": refs["review"],
            "verified": True,
        },
        {
            "fact_id": "fact-006",
            "statement": "上游切入口目标人群：午餐后无法补餐且通勤时间长的人群",
            "kind": "target-segment",
            "source_ref": refs["niche"],
            "verified": True,
        },
        {
            "fact_id": "fact-007",
            "statement": "上游切入口核心痛点：午后很快又饿",
            "kind": "core-pain",
            "source_ref": refs["niche"],
            "verified": True,
        },
        {
            "fact_id": "fact-008",
            "statement": "上游空位结论 validated：根据覆盖观察、伪空白检查和需求证据形成结论",
            "kind": "whitespace-verdict",
            "source_ref": refs["whitespace"],
            "verified": True,
        },
        {
            "fact_id": "fact-009",
            "statement": "上游优先方向：限制条件下的具体处理方法",
            "kind": "priority-direction",
            "source_ref": refs["whitespace"],
            "verified": True,
        },
    ]
    artifact["payload"]["facts"].extend(projected_facts)
    artifact["payload"]["upstream_evidence_projection"] = {
        "review_themes": [
            {"theme_id": "theme-001", "pain": "午后很快又饿", "fact_id": "fact-005"}
        ],
        "niche_entries": [
            {
                "entry_id": "entry-001",
                "target_segment": "午餐后无法补餐且通勤时间长的人群",
                "core_pain": "午后很快又饿",
                "target_segment_fact_id": "fact-006",
                "core_pain_fact_id": "fact-007",
            }
        ],
        "whitespace_candidates": [
            {
                "entry_id": "entry-001",
                "verdict": "validated",
                "rationale": "根据覆盖观察、伪空白检查和需求证据形成结论",
                "fact_id": "fact-008",
            }
        ],
        "priority_directions": [
            {
                "rank": 1,
                "entry_id": "entry-001",
                "direction": "限制条件下的具体处理方法",
                "fact_id": "fact-009",
            }
        ],
    }
    return artifact


class ValidateArtifactTests(unittest.TestCase):
    def test_accepts_valid_independent_knowledge_base(self) -> None:
        self.assertEqual(validate_with_sources(valid_artifact()), [])

    def test_rejects_claim_with_unresolved_fact(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["claims"][0]["fact_id"] = "fact-missing"
        self.assertTrue(
            any("fact_id/source_ref" in error for error in validate_with_sources(artifact))
        )

    def test_rejects_missing_module(self) -> None:
        artifact = valid_artifact()
        del artifact["payload"]["modules"]["sales_faq"]
        self.assertTrue(
            any("modules missing" in error for error in validate_with_sources(artifact))
        )

    def test_rejects_extra_envelope_field(self) -> None:
        artifact = valid_artifact()
        artifact["mode"] = "composed"
        self.assertTrue(
            any("unsupported envelope" in error for error in validate_with_sources(artifact))
        )

    def test_general_kb_ready_does_not_require_hook_inputs(self) -> None:
        artifact = valid_artifact()
        for bucket in HOOK_BUCKETS:
            artifact["payload"][bucket] = []
        artifact["payload"]["downstream_readiness"]["hook_script_forge"] = {
            "status": "needs-input",
            "blocking_fields": list(HOOK_BUCKETS),
            "reason": "knowledge base is usable but hook-script inputs remain incomplete",
        }
        self.assertEqual(validate_with_sources(artifact), [])

    def test_hook_ready_requires_all_five_input_buckets(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["verified_numbers"] = []
        errors = validate_with_sources(artifact)
        self.assertTrue(any("hook_script_forge ready requires" in error for error in errors))

    def test_rejects_number_value_surface_drift(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["verified_numbers"][0]["surface"] = "299 CNY"
        errors = validate_with_sources(artifact)
        self.assertTrue(any("value must exactly match" in error for error in errors))
        self.assertTrue(any("surface must be preserved" in error for error in errors))

    def test_rejects_number_unit_drift(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["verified_numbers"][0]["unit"] = "USD"
        errors = validate_with_sources(artifact)
        self.assertTrue(any("unit must be expressed" in error for error in errors))

    def test_rejects_ready_raw_fact_without_source_document(self) -> None:
        errors = validate(valid_artifact())
        self.assertTrue(any("requires a matching source document" in error for error in errors))

    def test_rejects_coordinated_price_tampering_against_real_source(self) -> None:
        cases = (
            ("independent", valid_artifact(), None),
            ("composed", valid_composed_artifact(), valid_upstreams()),
        )
        for label, artifact, upstreams in cases:
            with self.subTest(mode=label):
                price_fact = artifact["payload"]["facts"][0]
                price_fact["statement"] = "Current price is 999 CNY"
                artifact["payload"]["modules"]["basic_info"]["items"][0][
                    "value"
                ] = "999 CNY"
                artifact["payload"]["verified_numbers"][0].update(
                    {"surface": "999 CNY", "value": 999}
                )
                artifact["payload"]["claims"][0][
                    "claim"
                ] = "Current price is 999 CNY"
                errors = validate_with_sources(artifact, upstreams)
                self.assertTrue(any("exact substring" in error for error in errors))

    def test_rejects_forged_raw_source_hash(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["source_registry"][0]["content_sha256"] = "0" * 64
        errors = validate_with_sources(artifact)
        self.assertTrue(any("does not match source document" in error for error in errors))

    def test_rejects_forged_raw_evidence_excerpt(self) -> None:
        artifact = valid_artifact()
        forged = RAW_SOURCE_TEXT.replace("199 CNY", "999 CNY")
        artifact["payload"]["source_registry"][0]["evidence_excerpt"] = forged
        errors = validate_with_sources(artifact)
        self.assertTrue(any("not an exact substring" in error for error in errors))

    def test_accepts_localized_number_surface(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["facts"][0]["statement"] = "当前售价为 ￥1,999.50"
        artifact["payload"]["modules"]["basic_info"]["items"][0]["value"] = "￥1,999.50"
        artifact["payload"]["verified_numbers"][0].update(
            {"surface": "￥1,999.50", "value": 1999.5, "unit": "CNY"}
        )
        artifact["payload"]["claims"][0]["claim"] = "当前售价为 ￥1,999.50"
        localized_source = "\n".join(
            (
                "当前售价为 ￥1,999.50",
                "The supplied audience term is first-time buyers",
                "The supplied pain term is hard to compare",
                "The supplied category term is demo product",
            )
        )
        artifact["payload"]["source_registry"][0]["content_sha256"] = hashlib.sha256(
            localized_source.encode("utf-8")
        ).hexdigest()
        artifact["payload"]["source_registry"][0]["evidence_excerpt"] = localized_source
        self.assertEqual(
            validate(artifact, source_documents={"source-001": localized_source}), []
        )

    def test_rejects_partial_module_without_declared_gap(self) -> None:
        artifact = valid_artifact()
        artifact["payload"]["modules"]["basic_info"]["missing_fields"] = []
        artifact["payload"]["diagnosis"][0]["missing"] = []
        errors = validate_with_sources(artifact)
        self.assertTrue(any("partial requires both" in error for error in errors))

    def test_accepts_complete_upstream_chain_and_projection(self) -> None:
        self.assertEqual(
            validate_with_sources(valid_composed_artifact(), valid_upstreams()), []
        )

    def test_rejects_upstream_shell_even_when_arrays_are_nonempty(self) -> None:
        upstreams = valid_upstreams()
        del upstreams[0]["payload"]["input_record_count"]
        errors = validate_with_sources(valid_composed_artifact(), upstreams)
        self.assertTrue(any("upstream review-pain-map" in error for error in errors))

    def test_rejects_upstream_references_without_upstream_files(self) -> None:
        errors = validate_with_sources(valid_composed_artifact())
        self.assertTrue(any("require --upstream" in error for error in errors))

    def test_rejects_incomplete_composed_upstream_set(self) -> None:
        errors = validate_with_sources(
            valid_composed_artifact(), valid_upstreams()[:2]
        )
        self.assertTrue(any("requires all three" in error for error in errors))

    def test_rejects_upstream_ref_missing_from_source_registry(self) -> None:
        artifact = valid_composed_artifact()
        missing_ref = next(
            ref for ref in artifact["source_refs"] if ref.startswith("artifact:")
        )
        artifact["payload"]["source_registry"] = [
            item
            for item in artifact["payload"]["source_registry"]
            if item["source_ref"] != missing_ref
        ]
        errors = validate_with_sources(artifact, valid_upstreams())
        self.assertTrue(any("register every envelope" in error for error in errors))

    def test_rejects_upstream_snapshot_drift_in_projection(self) -> None:
        artifact = valid_composed_artifact()
        artifact["payload"]["upstream_evidence_projection"]["niche_entries"][0][
            "target_segment"
        ] = "被改写的人群"
        errors = validate_with_sources(artifact, valid_upstreams())
        self.assertTrue(any("exactly preserve upstream target_segment" in error for error in errors))

    def test_rejects_projection_fact_without_upstream_text(self) -> None:
        artifact = valid_composed_artifact()
        projected_fact = next(
            fact for fact in artifact["payload"]["facts"] if fact["fact_id"] == "fact-009"
        )
        projected_fact["statement"] = "一个没有证据原文的方向"
        errors = validate_with_sources(artifact, valid_upstreams())
        self.assertTrue(any("must preserve upstream text" in error for error in errors))

    def test_accepts_empty_needs_input_without_invented_sources(self) -> None:
        artifact = valid_artifact()
        artifact["status"] = "needs-input"
        artifact["source_refs"] = []
        artifact["unknowns"] = ["需要产品或服务原始资料"]
        artifact["payload"]["product_or_service_name"] = ""
        artifact["payload"]["source_registry"] = []
        artifact["payload"]["facts"] = []
        for bucket in HOOK_BUCKETS:
            artifact["payload"][bucket] = []
        artifact["payload"]["downstream_readiness"]["hook_script_forge"] = {
            "status": "needs-input",
            "blocking_fields": list(HOOK_BUCKETS),
            "reason": "no verified inputs are available",
        }
        for module_name, module in artifact["payload"]["modules"].items():
            module["status"] = "missing"
            module["items"] = []
            diagnosis = next(
                row
                for row in artifact["payload"]["diagnosis"]
                if row["module"] == module_name
            )
            diagnosis["status"] = "missing"
            diagnosis["missing"] = module["missing_fields"]
        self.assertEqual(validate(artifact), [])


if __name__ == "__main__":
    unittest.main()

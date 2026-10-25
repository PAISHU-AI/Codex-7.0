#!/usr/bin/env python3

from __future__ import annotations

import copy
import importlib.util
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("validate_artifact.py")
SPEC = importlib.util.spec_from_file_location("whitespace_validator", MODULE_PATH)
assert SPEC and SPEC.loader
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


UPSTREAM_REF = "artifact:niche-entry-map:niche-map-001"
COMPETITOR_REF = "competitor-analysis.md#direction-a"
DEMAND_REF = "competitor-analysis.md#comment-signal-a"


def upstream_artifact() -> dict:
    return {
        "schema_version": "commerce-content-pipeline/v1",
        "artifact_type": "niche-entry-map",
        "artifact_id": "niche-map-001",
        "source_refs": ["source-a", "source-b"],
        "assumptions": [],
        "unknowns": [],
        "warnings": [],
        "status": "ready",
        "payload": {
            "candidate_count": 2,
            "entries": [
                {
                    "entry_id": "entry-001",
                    "target_segment": "受场景限制且需要快速完成任务的人群",
                    "core_pain": "现有内容没有解释该限制下的处理方法",
                    "source_refs": ["source-a"],
                },
                {
                    "entry_id": "entry-002",
                    "target_segment": "需要提前判断适配条件的人群",
                    "core_pain": "购买前无法确认是否适配自己的条件",
                    "source_refs": ["source-b"],
                },
            ],
        },
    }


def _validation(entry_id: str, target: str, pain: str, verdict: str) -> dict:
    demand_level = "direct-evidence" if verdict == "validated" else "insufficient-evidence"
    return {
        "entry_id": entry_id,
        "target_segment": target,
        "core_pain": pain,
        "matrix_direction_ids": ["direction-001"],
        "coverage_level": "limited",
        "coverage_evidence": [
            {"observation": "样本中仅有零散覆盖", "source_ref": COMPETITOR_REF}
        ],
        "pseudo_gap_checks": [
            {
                "check": "sample-coverage",
                "result": "cleared",
                "evidence": "材料列出了纳入本次分析的竞品范围",
                "source_refs": [COMPETITOR_REF],
            }
        ],
        "demand_evidence_level": demand_level,
        "demand_evidence": (
            [
                {
                    "observation": "材料保留了针对该方向的明确用户请求",
                    "source_ref": DEMAND_REF,
                }
            ]
            if verdict == "validated"
            else []
        ),
        "verdict": verdict,
        "rationale": "根据覆盖观察、伪空白检查和需求证据形成结论",
        "source_refs": [UPSTREAM_REF, COMPETITOR_REF]
        + ([DEMAND_REF] if verdict == "validated" else []),
    }


def valid_artifact() -> dict:
    return {
        "schema_version": "commerce-content-pipeline/v1",
        "artifact_type": "content-whitespace-map",
        "artifact_id": "whitespace-map-001",
        "source_refs": [UPSTREAM_REF, COMPETITOR_REF, DEMAND_REF],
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
                        {
                            "observation": "样本中仅有零散覆盖",
                            "source_ref": COMPETITOR_REF,
                        }
                    ],
                    "source_refs": [COMPETITOR_REF],
                }
            ],
            "candidate_validations": [
                _validation(
                    "entry-001",
                    "受场景限制且需要快速完成任务的人群",
                    "现有内容没有解释该限制下的处理方法",
                    "validated",
                ),
                _validation(
                    "entry-002",
                    "需要提前判断适配条件的人群",
                    "购买前无法确认是否适配自己的条件",
                    "rejected",
                ),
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
                    "source_refs": [COMPETITOR_REF, DEMAND_REF],
                }
            ],
        },
    }


def standalone_artifact() -> dict:
    artifact = valid_artifact()
    artifact["source_refs"].remove(UPSTREAM_REF)
    for candidate in artifact["payload"]["candidate_validations"]:
        candidate["source_refs"].remove(UPSTREAM_REF)
        candidate["entry_id"] = "local-" + candidate["entry_id"]
    artifact["payload"]["priority_directions"][0]["entry_id"] = "local-entry-001"
    return artifact


class WhitespaceValidatorTests(unittest.TestCase):
    def test_accepts_standalone_raw_material_analysis(self) -> None:
        self.assertEqual(VALIDATOR.validate_document(standalone_artifact()), [])

    def test_accepts_complete_upstream_candidate_validation(self) -> None:
        self.assertEqual(
            VALIDATOR.validate_document(valid_artifact(), upstream_artifact()), []
        )

    def test_requires_upstream_file_for_composed_reference(self) -> None:
        errors = VALIDATOR.validate_document(valid_artifact())
        self.assertTrue(any("requires --upstream" in error for error in errors))

    def test_rejects_omitted_stage_two_candidate(self) -> None:
        artifact = copy.deepcopy(valid_artifact())
        artifact["payload"]["candidate_validations"].pop()
        errors = VALIDATOR.validate_document(artifact, upstream_artifact())
        self.assertTrue(any("exactly match all upstream entries" in error for error in errors))

    def test_rejects_reanalysis_that_changes_upstream_candidate(self) -> None:
        artifact = copy.deepcopy(valid_artifact())
        artifact["payload"]["candidate_validations"][0]["target_segment"] = "新造人群"
        errors = VALIDATOR.validate_document(artifact, upstream_artifact())
        self.assertTrue(any("target_segment changed" in error for error in errors))

    def test_rejects_insufficient_evidence_in_priority_list(self) -> None:
        artifact = copy.deepcopy(valid_artifact())
        candidate = artifact["payload"]["candidate_validations"][0]
        candidate["demand_evidence_level"] = "insufficient-evidence"
        candidate["demand_evidence"] = []
        artifact["payload"]["priority_directions"][0][
            "demand_evidence_level"
        ] = "insufficient-evidence"
        errors = VALIDATOR.validate_document(artifact, upstream_artifact())
        self.assertTrue(any("cannot validate insufficient" in error for error in errors))
        self.assertTrue(any("not eligible" in error for error in errors))

    def test_rejects_noncanonical_artifact_id(self) -> None:
        artifact = copy.deepcopy(standalone_artifact())
        artifact["artifact_id"] = "whitespace_map_001"
        errors = VALIDATOR.validate_document(artifact)
        self.assertTrue(any("kebab-case or RFC 4122 UUID" in error for error in errors))


if __name__ == "__main__":
    unittest.main()

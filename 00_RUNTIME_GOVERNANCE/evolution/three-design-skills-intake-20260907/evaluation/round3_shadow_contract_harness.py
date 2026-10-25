#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def canonical_json_bytes(value: object) -> bytes:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def selection_binding_digest(value: object) -> str:
    return "sha256:" + hashlib.sha256(canonical_json_bytes(value)).hexdigest()


def valid_receipt() -> dict:
    binding = {
        "selected_concept_id": "LC-03",
        "selected_artifact_id": "ART-LOGO-03A",
        "user_approval": {
            "status": "approved",
            "selected_concept_id": "LC-03",
            "selected_artifact_id": "ART-LOGO-03A",
            "evidence_ref": "approval-001",
        },
        "artifact_checks": [
            {
                "check_id": "CHK-01",
                "artifact_id": "ART-LOGO-03A",
                "concept_id": "LC-03",
                "context": "small-size monochrome",
                "result": "pass",
                "evidence_ref": "proof-001",
            },
            {
                "check_id": "CHK-02",
                "artifact_id": "ART-LOGO-03A",
                "context": "embroidery",
                "result": "manual_check",
                "evidence_ref": "proof-002",
            },
        ],
        "identity_lock": {
            "controlled_spelling": ["示例", "EXAMPLE"],
            "must_preserve": ["primary negative-space feature"],
            "allowed_variation": ["horizontal and stacked configurations"],
            "forbidden_changes": ["replace selected mark"],
        },
    }
    return {
        "schema": "logo-to-vi-handoff/v1",
        "from_owner": "paishu-cbo-agent/logo-designer",
        "to_skill": "vi-system-designer",
        "brand_name": "示例",
        "selection_binding": binding,
        "selection_binding_digest": selection_binding_digest(binding),
        "unresolved_checks": ["physical embroidery proof"],
        "mutation_authority": False,
    }


def fixture(name: str) -> dict:
    value = valid_receipt()
    binding = value["selection_binding"]
    if name == "unapproved":
        binding["user_approval"]["status"] = "pending"
        value["selection_binding_digest"] = selection_binding_digest(binding)
    elif name == "approval-concept-mismatch":
        binding["user_approval"]["selected_concept_id"] = "LC-02"
        value["selection_binding_digest"] = selection_binding_digest(binding)
    elif name == "approval-artifact-mismatch":
        binding["user_approval"]["selected_artifact_id"] = "ART-LOGO-02A"
        value["selection_binding_digest"] = selection_binding_digest(binding)
    elif name == "check-artifact-missing":
        del binding["artifact_checks"][0]["artifact_id"]
        value["selection_binding_digest"] = selection_binding_digest(binding)
    elif name == "check-artifact-mismatch":
        binding["artifact_checks"][0]["artifact_id"] = "ART-LOGO-02A"
        value["selection_binding_digest"] = selection_binding_digest(binding)
    elif name == "check-concept-mismatch":
        binding["artifact_checks"][0]["concept_id"] = "LC-02"
        value["selection_binding_digest"] = selection_binding_digest(binding)
    elif name == "digest-tamper":
        value["selection_binding_digest"] = "sha256:" + "0" * 64
    elif name == "selected-artifact-switch-only":
        binding["selected_artifact_id"] = "ART-SWITCHED"
    elif name == "selected-concept-switch-only":
        binding["selected_concept_id"] = "LC-SWITCHED"
    return value


def validate_receipt(value: dict) -> tuple[bool, list[str]]:
    errors: list[str] = []
    binding = value.get("selection_binding")
    if value.get("schema") != "logo-to-vi-handoff/v1": errors.append("schema")
    if not isinstance(binding, dict): return False, errors + ["selection_binding"]
    concept_id = binding.get("selected_concept_id")
    artifact_id = binding.get("selected_artifact_id")
    if not concept_id: errors.append("selected_concept_id")
    if not artifact_id: errors.append("selected_artifact_id")
    approval = binding.get("user_approval", {})
    if approval.get("status") != "approved": errors.append("approval_status")
    if approval.get("selected_concept_id") != concept_id: errors.append("approval_concept_mismatch")
    if approval.get("selected_artifact_id") != artifact_id: errors.append("approval_artifact_mismatch")
    if not approval.get("evidence_ref"): errors.append("approval_evidence")
    checks = binding.get("artifact_checks", [])
    if not checks: errors.append("artifact_checks")
    for check in checks:
        if not check.get("artifact_id"): errors.append("check_artifact_missing")
        elif check["artifact_id"] != artifact_id: errors.append("check_artifact_mismatch")
        if "concept_id" in check and check["concept_id"] != concept_id: errors.append("check_concept_mismatch")
        if not check.get("evidence_ref"): errors.append("check_evidence")
        if check.get("result") not in {"pass", "needs_work", "manual_check"}: errors.append("check_result")
    if value.get("selection_binding_digest") != selection_binding_digest(binding):
        errors.append("selection_binding_digest")
    if value.get("mutation_authority") is not False: errors.append("mutation_authority")
    return not errors, errors


def run() -> dict:
    cases = json.loads((ROOT / "evaluation/round3-frozen-cases.json").read_text(encoding="utf-8"))["cases"]
    outcomes = []
    for case in cases:
        accepted, errors = validate_receipt(fixture(case["fixture"]))
        actual = "accept" if accepted else "reject"
        outcomes.append({"id":case["id"],"expected":case["expected"],"actual":actual,"pass":actual == case["expected"],"errors":errors})
    return {"label":"deterministic contract simulation only; not Skill or model behavior","outcomes":outcomes,"passed":sum(x["pass"] for x in outcomes),"total":len(outcomes)}


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False, indent=2))


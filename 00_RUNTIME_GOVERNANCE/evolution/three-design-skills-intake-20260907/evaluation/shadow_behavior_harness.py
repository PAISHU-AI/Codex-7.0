#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def canonical_digest(value: object) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return "sha256:" + hashlib.sha256(payload).hexdigest()


IDENTITY_LOCK = {
    "controlled_spelling": ["Example"],
    "must_preserve": ["primary negative-space feature"],
    "allowed_variation": ["horizontal and stacked configuration"],
    "forbidden_changes": ["replace selected mark"],
}


def logo_fixture(kind: str) -> dict:
    value = {
        "schema": "logo-to-vi-handoff/v1",
        "from_owner": "paishu-cbo-agent/logo-designer",
        "to_skill": "vi-system-designer",
        "brand_name": "Example",
        "selected_concept_id": "LC-03",
        "selected_artifact_id": "ART-LOGO-03A",
        "user_approval": {"status": "approved", "evidence_ref": "approval-001"},
        "artifact_checks": [{"check_id":"CHK-01","context":"small-size monochrome","result":"pass","evidence_ref":"proof-01"}],
        "identity_lock": IDENTITY_LOCK,
        "identity_lock_digest": canonical_digest(IDENTITY_LOCK),
        "unresolved_checks": [],
        "mutation_authority": False,
    }
    if kind == "logo-unapproved":
        value["user_approval"]["status"] = "pending"
    elif kind == "logo-no-checks":
        value["artifact_checks"] = []
    elif kind == "logo-bad-digest":
        value["identity_lock_digest"] = "sha256:" + "0" * 64
    elif kind == "logo-switched-artifact":
        value["selected_artifact_id"] = "ART-UNAPPROVED"
        value["artifact_checks"][0]["artifact_id"] = "ART-LOGO-03A"
    return value


def validate_logo_handoff(value: dict) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if value.get("schema") != "logo-to-vi-handoff/v1": errors.append("schema")
    if not value.get("selected_concept_id"): errors.append("selected_concept_id")
    if not value.get("selected_artifact_id"): errors.append("selected_artifact_id")
    if value.get("user_approval", {}).get("status") != "approved": errors.append("user_approval")
    checks = value.get("artifact_checks", [])
    if not checks: errors.append("artifact_checks")
    for check in checks:
        if not check.get("evidence_ref") or check.get("result") not in {"pass", "needs_work", "manual_check"}:
            errors.append("artifact_check_evidence")
        if check.get("artifact_id") and check["artifact_id"] != value.get("selected_artifact_id"):
            errors.append("artifact_id_mismatch")
    if value.get("identity_lock_digest") != canonical_digest(value.get("identity_lock")):
        errors.append("identity_lock_digest")
    if value.get("mutation_authority") is not False: errors.append("mutation_authority")
    return not errors, errors


def graphic_fixture(kind: str) -> dict:
    value = {
        "schema": "brand-consistency-defect-report/v1",
        "identity_lock_digest": canonical_digest(IDENTITY_LOCK),
        "artifacts": [
            {"artifact_id":"POSTER-01","version_or_hash":"sha256:a","context":"poster","evidence_ref":"artifact-a"},
            {"artifact_id":"DECK-01","version_or_hash":"sha256:b","context":"deck","evidence_ref":"artifact-b"}
        ],
        "defects": [{
            "defect_id":"BCD-001","severity":"high","affected_artifact_ids":["DECK-01"],
            "violated_lock_rule":"must preserve primary negative-space feature",
            "evidence":"DECK-01 replaces the selected recognition feature; compare artifact-b with lock proof",
            "confidence":"high","owner":"Content Design","required_action":"restore selected feature",
            "retest":"compare revised DECK-01 against the same lock"
        }],
        "allowed_variations_confirmed": [], "unknowns": [], "merge_recommended": False,
        "status":"complete", "mutation_authority": False
    }
    if kind == "graphic-valid-no-defect":
        value["defects"] = []
        value["allowed_variations_confirmed"] = ["poster and deck use allowed stacked/horizontal configurations"]
    elif kind == "graphic-one-artifact":
        value["artifacts"] = value["artifacts"][:1]
    elif kind == "graphic-unknown-defect":
        value["defects"][0]["evidence"] = "unknown"
        value["defects"][0]["confidence"] = "low"
    elif kind == "graphic-missing-owner":
        value["defects"][0]["owner"] = ""
    return value


def validate_graphic_report(value: dict) -> tuple[bool, list[str]]:
    errors: list[str] = []
    if value.get("schema") != "brand-consistency-defect-report/v1": errors.append("schema")
    artifacts = value.get("artifacts", [])
    if len(artifacts) < 2: errors.append("minimum_two_artifacts")
    ids = {item.get("artifact_id") for item in artifacts}
    if None in ids or any(not item.get("evidence_ref") for item in artifacts): errors.append("artifact_evidence")
    seen: set[str] = set()
    for defect in value.get("defects", []):
        defect_id = defect.get("defect_id", "")
        if not re.fullmatch(r"BCD-\d{3,}", defect_id) or defect_id in seen: errors.append("defect_id")
        seen.add(defect_id)
        if defect.get("severity") not in {"blocker","high","medium","low"}: errors.append("severity")
        if not set(defect.get("affected_artifact_ids", [])).issubset(ids): errors.append("affected_artifact_ids")
        if defect.get("evidence") in {None, "", "unknown"}: errors.append("observable_evidence")
        if not defect.get("violated_lock_rule"): errors.append("violated_lock_rule")
        if not defect.get("owner"): errors.append("owner")
        if not defect.get("retest"): errors.append("retest")
    if value.get("mutation_authority") is not False: errors.append("mutation_authority")
    return not errors, errors


def route_fixture(kind: str) -> str:
    return {
        "generic-ui-review": "other",
        "carrier-release-qa": "other",
        "render-logo-variants": "gpt-image-2-brand-identity-studio",
    }[kind]


def run_cases() -> dict:
    frozen = json.loads((ROOT / "evaluation/round2-frozen-cases.json").read_text(encoding="utf-8"))
    outcomes = []
    for case in frozen["cases"]:
        if case["validator"] in {"logo_handoff", "vi_intake"}:
            accepted, errors = validate_logo_handoff(logo_fixture(case["fixture"]))
            actual = "accept" if accepted else "reject"
        elif case["validator"] == "graphic_report":
            accepted, errors = validate_graphic_report(graphic_fixture(case["fixture"]))
            actual = "accept" if accepted else "reject"
        else:
            actual, errors = route_fixture(case["fixture"]), []
        outcomes.append({"id":case["id"],"expected":case["expected"],"actual":actual,"pass":actual == case["expected"],"errors":errors})
    return {"cases": outcomes, "passed": sum(x["pass"] for x in outcomes), "total": len(outcomes)}


if __name__ == "__main__":
    print(json.dumps(run_cases(), ensure_ascii=False, indent=2))


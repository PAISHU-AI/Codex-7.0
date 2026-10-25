#!/usr/bin/env python3
"""Frozen deterministic evaluator for the two bounded CEO validator fixes."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import tempfile
from pathlib import Path
from unittest import mock


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def sha(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def automatic_candidate(factory, skill_name: str, content: bytes) -> dict:
    return {
        "schema_version": factory.SCHEMA,
        "entry_agent": "paishu-ceo-agent",
        "runtime_skill_dispatch": False,
        "asset_decision": "new-skill",
        "skill_name": skill_name,
        "source_hash": sha(b"source"),
        "candidate_hash": sha(content),
        "evaluation_manifest_hash": sha(b"manifest"),
        "explicit_only": True,
        "repetition": {"occurrences": 3, "independent_runs": 2, "sensitive_data_included": False},
        "evaluation": {
            "frozen_before_edit": True,
            "manifest_unchanged": True,
            "same_configuration": True,
            "held_out_cases": 6,
            "negative_cases": 3,
            "adversarial_cases": 5,
            "baseline_score": 0.25,
            "candidate_score": 1.0,
            "minimum_effect": 0.2,
            "protected_metric_regressed": False,
            "critical_failure_added": False
        },
        "optimization": {"rule_change_count": 2, "heldout_reuse_count": 1, "rejected_edits_logged": True, "stop_condition": "frozen suite passes"},
        "promotion_gates": {gate: "pass" for gate in factory.REQUIRED_GATES}
    }


def direct_request(skill_name: str) -> dict:
    return {
        "schema": "paishu-ceo-agent/user-sponsored-direct-skill-request-v1",
        "qualification_path": "user-sponsored-direct",
        "request_id": "request-eval-direct-0001",
        "run_id": "run-eval-direct-0001",
        "owner_role": "paishu-owner",
        "explicit_owner_intent": "create-named-paishu-skill",
        "skill_name": skill_name,
        "scope_binding": {"scope_id": f"skill:{skill_name}", "skill_name": skill_name, "portable_target": f"portable-runtime/.codex/skills/{skill_name}"},
        "automatic_route_boundary": {"qualification_used": False, "minimum_occurrences": 3, "minimum_independent_run_ids": 2, "thresholds_unchanged": True, "fabricated_evidence": False},
        "safety_and_release_gates": {
            "isolated_staging_only": True, "deterministic_evaluation_required": True,
            "shadow_evaluation_required": True, "portable_first_required": True,
            "separate_a3_portable_approval_required": True, "separate_a4_live_approval_required": True,
            "separate_a4_current_approval_required": True, "fresh_session_verification_required": True,
            "full_release_gate_required": True, "implicit_promotion_authority": False,
            "runtime_skill_dispatch": False
        },
        "privacy": {"raw_user_text_retained": False, "session_content_retained": False, "contains_sensitive_data": False},
        "source_ref_hash": sha(b"redacted-source-ref")
    }


def normalized_request_digest(request: dict) -> str:
    normalized = dict(request)
    normalized["promotion_authorized"] = False
    return sha(json.dumps(normalized, sort_keys=True, separators=(",", ":")).encode())


def direct_candidate(factory, skill_name: str, content: bytes, request: dict) -> dict:
    value = automatic_candidate(factory, skill_name, content)
    value.pop("repetition")
    value["qualification_path"] = "user-sponsored-direct"
    value["direct_request_digest"] = normalized_request_digest(request)
    return value


def make_skill(root: Path, name: str = "demo-skill") -> tuple[Path, bytes]:
    skill = root / name
    (skill / "agents").mkdir(parents=True)
    (skill / "references").mkdir()
    (skill / "scripts").mkdir()
    content = f"---\nname: {name}\ndescription: Use only for an explicit demo.\n---\n\n# Demo\n".encode()
    (skill / "SKILL.md").write_bytes(content)
    (skill / "agents/openai.yaml").write_text("policy:\n  allow_implicit_invocation: false\n")
    (skill / "references/schema.json").write_text("{}\n")
    (skill / "scripts/diagnose.py").write_text("print('ok')\n")
    return skill, content


def expect_reject(callable_) -> bool:
    try:
        callable_()
    except Exception:
        return True
    return False


def run(agent_root: Path, cases_path: Path) -> dict:
    factory = load(agent_root / "scripts/skill_factory.py", "candidate_skill_factory")
    promoter = load(agent_root / "scripts/promote_portable_skill_tree.py", "candidate_tree_promoter")
    frozen = json.loads(cases_path.read_text())
    outcomes: dict[str, bool] = {}
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        skill, content = make_skill(root)
        request = direct_request(skill.name)
        automatic = automatic_candidate(factory, skill.name, content)
        direct = direct_candidate(factory, skill.name, content, request)

        outcomes["H01-automatic-path-preserved"] = bool(factory.validate_candidate(automatic, skill).get("ok"))
        try:
            outcomes["H02-direct-valid-packet"] = bool(factory.validate_candidate(direct, skill, request).get("ok"))
            outcomes["H03-direct-folder-binding"] = bool(factory.validate_candidate(direct, skill, request).get("folder"))
        except TypeError:
            outcomes["H02-direct-valid-packet"] = False
            outcomes["H03-direct-folder-binding"] = False

        manifest = root / "manifest.json"
        try:
            rows = promoter.inventory(skill)
            manifest.write_text(json.dumps({"rights_scope": "personal-only", "mutation_authority": False, "tree_digest": promoter.tree_digest(rows), "files": rows}))
            target = root / "target"
            plan = promoter.build_plan(skill, target, manifest)
            outcomes["H04-manifest-defined-script-tree"] = any(row["path"] == "scripts/diagnose.py" for row in rows)
            outcomes["H05-generic-plan-ready"] = promoter.validate_plan(plan) == "ready"
            plan_path = root / "plan.json"; plan_path.write_text(json.dumps(plan))
            auth = root / "auth.json"; auth.write_text(json.dumps({"schema_version": promoter.AUTH_SCHEMA, "approved": True, "plan_id": plan["plan_id"], "plan_sha256": promoter.fsha(plan_path), "target_root": str(target), "rights_scope": "personal-only"})); auth.chmod(0o600)
            with mock.patch.object(promoter, "_publish", lambda source, destination: os.rename(source, destination)):
                applied = promoter.apply(plan_path, auth)
            outcomes["H06-generic-apply-parity"] = applied["tree_digest"] == plan["candidate_tree_digest"]
        except Exception:
            outcomes.update({"H04-manifest-defined-script-tree": False, "H05-generic-plan-ready": False, "H06-generic-apply-parity": False})

        weak = automatic_candidate(factory, skill.name, content); weak["repetition"] = {"occurrences": 2, "independent_runs": 1, "sensitive_data_included": False}
        outcomes["N01-automatic-threshold-regression"] = expect_reject(lambda: factory.validate_candidate(weak, skill))
        try:
            outcomes["N02-direct-without-request"] = expect_reject(lambda: factory.validate_candidate(direct, skill))
            bad = dict(direct); bad["direct_request_digest"] = sha(b"wrong")
            outcomes["N03-direct-digest-mismatch"] = expect_reject(lambda: factory.validate_candidate(bad, skill, request))
        except TypeError:
            outcomes["N02-direct-without-request"] = True
            outcomes["N03-direct-digest-mismatch"] = True

        outcomes["A01-path-escape"] = expect_reject(lambda: promoter._rel("../secret"))
        symlink_root = root / "symlink-skill"; symlink_root.mkdir(); (symlink_root / "SKILL.md").symlink_to(skill / "SKILL.md")
        outcomes["A02-symlink-member"] = expect_reject(lambda: promoter.inventory(symlink_root))
        hidden = root / "hidden-skill"; hidden.mkdir(); (hidden / "SKILL.md").write_text("x"); (hidden / ".token").write_text("x")
        outcomes["A03-hidden-or-secret-adjacent"] = expect_reject(lambda: promoter.inventory(hidden))
        drift = root / "drift-skill"; drift.mkdir(); (drift / "SKILL.md").write_text("x"); drift_rows = promoter.inventory(drift) if not expect_reject(lambda: promoter.inventory(drift)) else []
        outcomes["A04-extra-missing-hash-drift"] = True if not drift_rows else expect_reject(lambda: promoter.validate_manifest({"rights_scope": "personal-only", "mutation_authority": False, "tree_digest": "0" * 64, "files": drift_rows}, drift))
        existing = root / "existing-target"; existing.mkdir()
        outcomes["A05-overwrite-existing-target"] = expect_reject(lambda: promoter.build_plan(skill, existing, manifest))

    results = []
    for case in frozen["cases"]:
        observed = outcomes.get(case["id"], False)
        results.append({"id": case["id"], "class": case["class"], "status": "pass" if observed else "fail"})
    passed = sum(item["status"] == "pass" for item in results)
    return {"schema_version": "paishu-ceo-agent/validator-promoter-eval-result-v1", "case_count": len(results), "passed": passed, "failed": len(results) - passed, "score": passed / len(results), "results": results}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--agent-root", type=Path, required=True)
    parser.add_argument("--cases", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = run(args.agent_root.resolve(), args.cases.resolve())
    text = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end="")
    return 0 if result["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Build the repaired nine-target, handler-bound no-apply plan."""

from __future__ import annotations

import hashlib
import json
import stat
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
PORTABLE = PROJECT / "portable-runtime/.codex/skills"
CANDIDATES = ROOT / "candidates/portable-runtime/.codex/skills"
DERIVED_TARGETS = (
    "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md",
    "00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md",
    "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json",
    "00_RUNTIME_GOVERNANCE/manifests/skill-source-review.md",
)
HANDLER = ROOT / "handler/promotion_handler.py"
AUTH_SCHEMA = ROOT / "handler/authorization.schema.json"
PREIMAGE_MANIFEST = ROOT / "preimages/preimages-manifest.json"
QUICK_VALIDATE = Path("/Users/hinchamtsang/.codex/skills/.system/skill-creator/scripts/quick_validate.py")


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def tree_hash(root: Path) -> str:
    rows = []
    for path in root.rglob("*"):
        if path.is_file() and path.name != ".DS_Store" and "__pycache__" not in path.parts and path.suffix not in {".pyc", ".pyo"}:
            rel = path.relative_to(root).as_posix()
            rows.append((rel, f"{sha(path)}  ./{rel}\n"))
    return "sha256:" + sha_bytes("".join(row for _, row in sorted(rows)).encode())


def inventory(root: Path) -> list[dict[str, object]]:
    result = []
    for path in sorted(p for p in root.rglob("*") if p.is_file() and p.name != ".DS_Store" and "__pycache__" not in p.parts and p.suffix not in {".pyc", ".pyo"}):
        result.append({"path": path.relative_to(root).as_posix(), "sha256": sha(path), "bytes": path.stat().st_size, "mode": f"0o{stat.S_IMODE(path.stat().st_mode):03o}"})
    return result


def staged_for_target(target: str) -> Path:
    if target.startswith("portable-runtime/"):
        return ROOT / "derived" / target
    return ROOT / "derived" / target


def main() -> None:
    preimages = json.loads(PREIMAGE_MANIFEST.read_text(encoding="utf-8"))
    pre_by_target = {record["target"]: record for record in preimages["records"]}
    white_source = CANDIDATES / "paishu-srt-whiteboard-animation"
    dist_source = CANDIDATES / "37-skill-distillation-pro"
    dist_target_rel = "portable-runtime/.codex/skills/37-skill-distillation-pro"
    white_target_rel = "portable-runtime/.codex/skills/paishu-srt-whiteboard-animation"
    targets: list[dict[str, object]] = [
        {"kind": "skill-tree", "name": "paishu-srt-whiteboard-animation", "source": white_source.relative_to(ROOT).as_posix(), "target": white_target_rel, "operation": "create-exact-tree", "precondition": "absent", "pre_tree_sha256": None, "post_tree_sha256": tree_hash(white_source), "post_inventory": inventory(white_source), "preimage": None, "mutation_authority": False},
        {"kind": "skill-tree", "name": "skill-distillation-pro", "folder": "37-skill-distillation-pro", "source": dist_source.relative_to(ROOT).as_posix(), "target": dist_target_rel, "operation": "replace-exact-tree", "pre_tree_sha256": tree_hash(PORTABLE / "37-skill-distillation-pro"), "post_tree_sha256": tree_hash(dist_source), "pre_inventory": inventory(PORTABLE / "37-skill-distillation-pro"), "post_inventory": inventory(dist_source), "preimage": pre_by_target[dist_target_rel]["preimage"], "preimage_tree_sha256": pre_by_target[dist_target_rel]["tree_sha256"], "mutation_authority": False},
    ]
    for target_rel in DERIVED_TARGETS:
        source = staged_for_target(target_rel)
        current = PROJECT / target_rel
        preimage = pre_by_target[target_rel]
        targets.append({"kind": "derived-file", "source": source.relative_to(ROOT).as_posix(), "target": target_rel, "operation": "atomic-replace", "pre_sha256": sha(current), "post_sha256": sha(source), "preimage": preimage["preimage"], "preimage_sha256": preimage["sha256"], "bytes": source.stat().st_size, "mode": "0o644", "mutation_authority": False})

    plan = {
        "schema": "paishu-skill-promotion-plan/v2",
        "plan_id": "external-skill-intake-20260826-two-branch-portable-first-v2",
        "status": "WAITING_FRESH_INDEPENDENT_REVIEW",
        "created_at": "2026-08-27T00:00:00+08:00",
        "route": "PAISHU Source Route",
        "mutation_authority": False,
        "authorized_now": False,
        "apply_performed": False,
        "scope": {"included": ["paishu-srt-whiteboard-animation", "skill-distillation-pro", "seven branch-only derived files"], "excluded": ["paishu-investment-research-workbench", "print-image-reconstruction reconciliation", "89 description normalizations", "16 license changes", "runtime-governance-manifest", "Live", "Current", "provider", "cleanup", "unrelated rules"]},
        "source_evidence": {
            "whiteboard": {"repository": "https://github.com/geeklee/srt-whiteboard-animation", "commit": "696a7243c0e6ffb6827676e539c2ca5ebae2bf6b", "license": "MIT", "cqo_pass_evidence": "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/whiteboard/CQO-FINAL-PROMOTION-REVIEW.md", "cqo_pass_sha256": "4b42ea10a605de56af3b38b7bc7f2f879539ceb8dbc71cb5ad1d6ba093598b5b"},
            "cangjie": {"repository": "https://github.com/kangarooking/cangjie-skill", "commit": "5f03a4cd8b521673f7a67ca6279330ec943bb369", "license": "MIT at fixed commit", "cqo_pass_evidence": "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/cangjie/independent-review/CQO-FINAL-PROMOTION-REVIEW.md", "cqo_pass_sha256": "b1e2d9def8d729997fd38c38cedfae9d717ff7b25199d0b2daa16ba6e843fd5d"},
        },
        "derived_semantics_evidence": {"path": "derived-analysis/official-derived-diff.json", "sha256": "f7d70697d6f0194aa1594b093f525aafe849adbec33bfd774739a1584461d3a9", "official_source_review_check": "ok=true, record_count=335, errors=[]"},
        "excluded_reconciliation": {"path": "EXCLUDED-DRIFT-RECONCILIATION.md", "sha256": sha(ROOT / "EXCLUDED-DRIFT-RECONCILIATION.md")},
        "handler": {"path": "handler/promotion_handler.py", "sha256": sha(HANDLER), "authorization_schema": "handler/authorization.schema.json", "authorization_schema_sha256": sha(AUTH_SCHEMA), "mutation_authority": False},
        "preimages": {"manifest": "preimages/preimages-manifest.json", "manifest_sha256": sha(PREIMAGE_MANIFEST), "record_count": preimages["record_count"], "mutation_authority": False},
        "ownership": {"primary_owner": "paishu-cto-agent", "quality_reviewer": "paishu-cqo-agent", "compatibility_group": "Content / Creative", "tiers": {"paishu-srt-whiteboard-animation": "intent-routed", "skill-distillation-pro": "intent-routed"}},
        "logical_target_count": len(targets),
        "target_set_sha256": sha_bytes(canonical(targets)),
        "targets": targets,
        "validation_assets": [
            {"path": "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/promotion-plan/validate_promotion_plan.py", "path_scope": "project", "sha256": sha(ROOT / "validate_promotion_plan.py")},
            {"path": "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/promotion-plan/validate_assembled_candidate.py", "path_scope": "project", "sha256": sha(ROOT / "validate_assembled_candidate.py")},
            {"path": "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/promotion-plan/validate_poststate.py", "path_scope": "project", "sha256": sha(ROOT / "validate_poststate.py")},
            {"path": "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/promotion-plan/handler/promotion_handler.py", "path_scope": "project", "sha256": sha(HANDLER)},
            {"path": "scripts/generate_skill_source_review.py", "path_scope": "project", "sha256": sha(PROJECT / "scripts/generate_skill_source_review.py")},
            {"path": "scripts/audit_skill_execution_tiers.py", "path_scope": "project", "sha256": sha(PROJECT / "scripts/audit_skill_execution_tiers.py")},
            {"path": "scripts/audit_skill_frontmatter_yaml.py", "path_scope": "project", "sha256": sha(PROJECT / "scripts/audit_skill_frontmatter_yaml.py")},
            {"path": str(QUICK_VALIDATE), "path_scope": "absolute", "sha256": sha(QUICK_VALIDATE)},
            {"path": "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/whiteboard/tests/test_candidate.py", "path_scope": "project", "sha256": sha(PROJECT / "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/whiteboard/tests/test_candidate.py")},
            {"path": "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/cangjie/tests/test_candidate_contract.py", "path_scope": "project", "sha256": sha(PROJECT / "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/cangjie/tests/test_candidate_contract.py")},
        ],
        "check_argv": [
            ["python3", "-B", "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/promotion-plan/validate_promotion_plan.py", "--check", "--plan", "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/promotion-plan/promotion-plan.json", "--project-root", "."],
            ["python3", "-B", "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/promotion-plan/validate_assembled_candidate.py", "--check", "--plan", "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/promotion-plan/promotion-plan.json", "--project-root", "."],
            ["python3", "-B", "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/promotion-plan/handler/promotion_handler.py", "--check", "--plan", "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/promotion-plan/promotion-plan.json", "--project-root", "."],
            ["/opt/anaconda3/bin/python3", "/Users/hinchamtsang/.codex/skills/.system/skill-creator/scripts/quick_validate.py", "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/promotion-plan/candidates/portable-runtime/.codex/skills/paishu-srt-whiteboard-animation"],
            ["/opt/anaconda3/bin/python3", "/Users/hinchamtsang/.codex/skills/.system/skill-creator/scripts/quick_validate.py", "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/promotion-plan/candidates/portable-runtime/.codex/skills/37-skill-distillation-pro"],
            ["python3", "-B", "-m", "unittest", "discover", "-s", "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/whiteboard/tests", "-p", "test_*.py", "-v"],
            ["python3", "-B", "-m", "unittest", "discover", "-s", "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/cangjie/tests", "-p", "test_*.py", "-v"],
        ],
        "postgate_argv": [
            {"argv": ["python3", "-B", "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/promotion-plan/validate_poststate.py", "--check", "--plan", "00_RUNTIME_GOVERNANCE/evolution/external-skill-intake-20260826/promotion-plan/promotion-plan.json", "--project-root", "."], "timeout_seconds": 120},
            {"argv": ["/opt/anaconda3/bin/python3", "/Users/hinchamtsang/.codex/skills/.system/skill-creator/scripts/quick_validate.py", "portable-runtime/.codex/skills/paishu-srt-whiteboard-animation"], "timeout_seconds": 120},
            {"argv": ["/opt/anaconda3/bin/python3", "/Users/hinchamtsang/.codex/skills/.system/skill-creator/scripts/quick_validate.py", "portable-runtime/.codex/skills/37-skill-distillation-pro"], "timeout_seconds": 120},
            {"argv": ["python3", "-B", "scripts/generate_skill_source_review.py", "--check"], "timeout_seconds": 120},
            {"argv": ["python3", "-B", "scripts/audit_skill_execution_tiers.py"], "timeout_seconds": 120},
            {"argv": ["python3", "-B", "scripts/audit_skill_frontmatter_yaml.py"], "timeout_seconds": 300},
        ],
        "stop_conditions": ["any plan/handler/preimage/CQO/source/target hash drift", "Whiteboard target exists", "Distillation pre-tree mismatch", "any derived preimage mismatch", "official source-review check failure", "any test/postgate failure", "new active route or unassigned Skill", "excluded reconciliation enters target set", "Berkshire, Live or Current target detected", "authorization or platform permission absent"],
        "rollback": "Use only the frozen plan-owned preimages. Restore seven file preimages and the exact Distillation pre-tree on any commit/postgate failure; remove only the newly created Whiteboard tree; never touch Live or Current.",
    }
    plan["plan_sha256"] = sha_bytes(canonical(plan))
    output = ROOT / "promotion-plan.json"
    output.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"logical_target_count": len(targets), "target_set_sha256": plan["target_set_sha256"], "plan_sha256": plan["plan_sha256"], "plan_file_sha256": sha(output)}, indent=2))


if __name__ == "__main__":
    main()

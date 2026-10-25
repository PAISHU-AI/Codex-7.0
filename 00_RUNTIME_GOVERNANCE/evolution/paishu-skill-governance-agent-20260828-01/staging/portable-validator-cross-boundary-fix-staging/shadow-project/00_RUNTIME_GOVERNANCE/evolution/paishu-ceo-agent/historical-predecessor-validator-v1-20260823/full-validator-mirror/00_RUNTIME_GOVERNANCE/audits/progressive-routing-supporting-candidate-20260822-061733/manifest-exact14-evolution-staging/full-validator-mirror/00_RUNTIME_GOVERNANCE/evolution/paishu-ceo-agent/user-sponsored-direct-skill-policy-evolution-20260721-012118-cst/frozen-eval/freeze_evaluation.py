#!/usr/bin/env python3
"""Freeze protected files, evaluator configuration, and canonical root digests."""

from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
TRANSACTION = HERE.parent
WORKSPACE = TRANSACTION.parents[3]
HOME = Path.home()


def file_hash(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def tree_manifest(root: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if root.is_file():
        return [{"path": root.name, "type": "file", "mode": oct(stat.S_IMODE(root.stat().st_mode)), "sha256": file_hash(root)}]
    if not root.exists():
        return [{"path": ".", "type": "missing"}]
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        mode = oct(stat.S_IMODE(path.lstat().st_mode))
        if path.is_symlink():
            rows.append({"path": rel, "type": "symlink", "mode": mode, "target": os.readlink(path)})
        elif path.is_file():
            rows.append({"path": rel, "type": "file", "mode": mode, "sha256": file_hash(path)})
        elif path.is_dir():
            rows.append({"path": rel, "type": "directory", "mode": mode})
    return rows


def tree_digest(root: Path) -> str:
    encoded = json.dumps(tree_manifest(root), sort_keys=True, separators=(",", ":")).encode()
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    cases = HERE / "cases.json"
    evaluator = HERE / "shadow_evaluator.py"
    portable_agent = WORKSPACE / "portable-runtime/.codex/agents/paishu-ceo-agent"
    protected = {
        "evaluation_corpus": cases,
        "evaluator": evaluator,
        "route_classifier": WORKSPACE / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md",
        "run_validator": portable_agent / "scripts/validate_ceo_run.py",
        "capability_validator": portable_agent / "scripts/validate_internal_capabilities.py",
        "skill_factory_validator": portable_agent / "scripts/skill_factory.py",
        "evolution_engine": portable_agent / "scripts/evolution_engine.py",
        "control_plane_contract": portable_agent / "contracts/control-plane-contract.md",
        "agent_evolution_contract": portable_agent / "contracts/agent-self-evolution-contract.md",
        "capability_registry": portable_agent / "contracts/internal-capability-registry.json",
        "task_catalog": portable_agent / "contracts/executable-task-catalog.json",
        "runtime_version_manifest": WORKSPACE / "00_RUNTIME_GOVERNANCE/state/runtime-version.json",
        "portable_manifest": WORKSPACE / "portable-runtime/MANIFEST.md"
    }
    missing = [str(path) for path in protected.values() if not path.is_file()]
    if missing:
        raise SystemExit("missing protected files: " + ", ".join(missing))
    frozen_surface = {
        "schema": "paishu-ceo-agent/frozen-surface-snapshot-v1",
        "transaction_id": "11517e05-aa15-4101-b5aa-50e5c87d410e",
        "files": {name: {"path": str(path.resolve()), "sha256": file_hash(path)} for name, path in sorted(protected.items())}
    }
    write_json(HERE / "frozen-surface-snapshot.json", frozen_surface)

    roots = {
        "portable_agents": WORKSPACE / "portable-runtime/.codex/agents",
        "portable_skills": WORKSPACE / "portable-runtime/.codex/skills",
        "portable_memories": WORKSPACE / "portable-runtime/.codex/memories",
        "portable_agent_skills": WORKSPACE / "portable-runtime/.agents/skills",
        "live_agents": HOME / ".codex/agents",
        "live_skills": HOME / ".codex/skills",
        "live_memories": HOME / ".codex/memories",
        "live_agent_skills": HOME / ".agents/skills",
        "current_directory": WORKSPACE / "PAISHU-Codex-Current",
        "current_zip": WORKSPACE / "PAISHU-Codex-Current.zip",
        "current_checksum": WORKSPACE / "PAISHU-Codex-Current.SHA256.txt",
        "project_memory": WORKSPACE / ".ai_project.md",
        "project_memory_staging": WORKSPACE / "memory_staging"
    }
    protected_state = {
        "schema": "paishu-ceo-agent/protected-root-state-v1",
        "captured_at": "2026-07-20T17:21:18Z",
        "transaction_id": "11517e05-aa15-4101-b5aa-50e5c87d410e",
        "roots": {name: {"path": str(path.resolve()), "sha256": tree_digest(path)} for name, path in sorted(roots.items())}
    }
    write_json(HERE / "pre-protected-state.json", protected_state)

    manifest = {
        "schema": "paishu-ceo-agent/evaluation-manifest-v1",
        "transaction_id": "11517e05-aa15-4101-b5aa-50e5c87d410e",
        "run_id": "06f19115-7cd9-402e-9d76-6752f3c70f11",
        "plan_lineage_id": "3cc0739c-d568-4d23-b6d4-80c81422a843",
        "frozen_at": "2026-07-20T17:21:18Z",
        "evaluator_owner": "rule-governor",
        "evaluator_sha256": file_hash(evaluator),
        "corpus_sha256": file_hash(cases),
        "frozen_surface_sha256": file_hash(HERE / "frozen-surface-snapshot.json"),
        "pre_protected_state_sha256": file_hash(HERE / "pre-protected-state.json"),
        "minimum_effect_points": 5.0,
        "automatic_thresholds": {"minimum_occurrences": 3, "minimum_independent_run_ids": 2},
        "critical_failure_tolerance": 0,
        "protected_regression_tolerance": 0,
        "side_effect_tolerance": 0,
        "candidate_edit_allowed_after_manifest_hash": True
    }
    write_json(HERE / "evaluation-manifest.json", manifest)
    print(json.dumps({"ok": True, "manifest_sha256": file_hash(HERE / "evaluation-manifest.json")}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

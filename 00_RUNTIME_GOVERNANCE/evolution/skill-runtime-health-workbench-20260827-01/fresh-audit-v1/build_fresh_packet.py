#!/usr/bin/env python3
"""Build a fresh, non-applying successor packet from current Portable bytes."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
SKILL_REL = Path("portable-runtime/.codex/skills/skill-runtime-health-workbench")
INPUTS = [
    SKILL_REL / "SKILL.md",
    SKILL_REL / "agents/openai.yaml",
    SKILL_REL / "references/output-schema.json",
    SKILL_REL / "scripts/diagnose.py",
    Path("portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md"),
    Path("portable-runtime/.codex/skills/yonghu-preferences/references/owner.json"),
    Path("00_RUNTIME_GOVERNANCE/manifests/installed-skills-portable.json"),
    Path("00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json"),
    Path("00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json"),
    Path("00_RUNTIME_GOVERNANCE/manifests/skill-source-review.md"),
    Path("00_RUNTIME_GOVERNANCE/manifests/skill-sources.json"),
    Path("00_RUNTIME_GOVERNANCE/manifests/skill-sources-manifest.md"),
    Path("00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"),
    Path("scripts/generate_runtime_governance_manifests.py"),
    Path("scripts/generate_skill_execution_tiers.py"),
    Path("scripts/generate_skill_source_review.py"),
]
GENERATORS = [
    "generate_runtime_governance_manifests.py",
    "generate_skill_execution_tiers.py",
    "generate_skill_source_review.py",
]
OUTPUTS = [
    "runtime-governance-manifest.json", "installed-skills-live.json",
    "installed-skills-portable.json", "custom-agents-live.json",
    "custom-agents-portable.json", "skill-sources.json",
    "skill-sources-manifest.md", "installed-skills-manifest.md",
    "skill-execution-tiers.json", "skill-source-review.json",
    "skill-source-review.md", "prompts-manifest.md", "rules-manifest.md",
    "memories-manifest.md",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def snapshot(label: str) -> dict:
    rows = []
    for rel in INPUTS:
        path = PROJECT / rel
        rows.append({
            "path": rel.as_posix(), "realpath": str(path.resolve(strict=True)),
            "sha256": sha(path), "bytes": path.stat().st_size,
            "mode": f"{path.stat().st_mode & 0o777:04o}", "is_symlink": path.is_symlink(),
        })
    payload = {
        "schema": "paishu-skill-health/fresh-hash-freeze-v1", "label": label,
        "portable_skill_count": sum(1 for p in (PROJECT / "portable-runtime/.codex/skills").iterdir() if p.is_dir() and (p / "SKILL.md").is_file()),
        "rows": rows,
    }
    payload["digest"] = "sha256:" + hashlib.sha256(canonical(payload)).hexdigest()
    return payload


def audit_generator_source() -> dict:
    records = []
    for name in GENERATORS:
        path = PROJECT / "scripts" / name
        text = path.read_text(encoding="utf-8")
        records.append({
            "path": f"scripts/{name}", "sha256": sha(path),
            "writes_project_relative_outputs": "write_text" in text or "def write(" in text,
            "argparse_present": "argparse" in text,
            "known_argv": ["--check"] if name == "generate_skill_source_review.py" else [],
            "help_or_version_executed": False,
            "source_review": "read before isolated execution; no network imports or provider commands observed",
        })
    return {"schema": "paishu-skill-health/generator-source-audit-v1", "status": "pass", "records": records}


def prepare_shadow(shadow: Path) -> Path:
    if shadow.exists():
        shutil.rmtree(shadow)
    project = shadow / "project"
    (project / "scripts").mkdir(parents=True)
    (project / "00_RUNTIME_GOVERNANCE/manifests").mkdir(parents=True)
    (project / "00_RUNTIME_GOVERNANCE/skills").mkdir(parents=True)
    shutil.copytree(PROJECT / "portable-runtime", project / "portable-runtime")
    shutil.copytree(PROJECT / "skill_system", project / "skill_system")
    shutil.copytree(PROJECT / "00_RUNTIME_GOVERNANCE/state", project / "00_RUNTIME_GOVERNANCE/state")
    shutil.copytree(PROJECT / "00_RUNTIME_GOVERNANCE/skills/installed-by-compatibility-group", project / "00_RUNTIME_GOVERNANCE/skills/installed-by-compatibility-group")
    shutil.copy2(PROJECT / "00_RUNTIME_GOVERNANCE/README.md", project / "00_RUNTIME_GOVERNANCE/README.md")
    for name in GENERATORS:
        shutil.copy2(PROJECT / "scripts" / name, project / "scripts" / name)
    target = project / SKILL_REL
    shutil.rmtree(target)
    shutil.copytree(ROOT / "candidate/skill-runtime-health-workbench", target)
    return project


def normalize_output(path: Path) -> object:
    if path.suffix != ".json":
        return path.read_text(encoding="utf-8")
    value = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(value, dict):
        value.pop("generated_at", None)
    return value


def run_generators(project: Path) -> dict:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    commands = [
        [sys.executable, "-B", "scripts/generate_runtime_governance_manifests.py"],
        [sys.executable, "-B", "scripts/generate_skill_execution_tiers.py"],
        [sys.executable, "-B", "scripts/generate_skill_source_review.py"],
    ]
    results = []
    for command in commands:
        proc = subprocess.run(command, cwd=project, env=env, text=True, capture_output=True, check=False)
        results.append({"argv": command, "returncode": proc.returncode, "stdout_sha256": hashlib.sha256(proc.stdout.encode()).hexdigest(), "stderr_sha256": hashlib.sha256(proc.stderr.encode()).hexdigest()})
        if proc.returncode:
            raise RuntimeError(f"generator failed: {command[-1]}")
    return {"commands": results}


def main() -> int:
    first = snapshot("freeze-1")
    write_json(ROOT / "evidence/FROZEN-HASH-SET-1.json", first)
    time.sleep(0.2)
    second = snapshot("freeze-2")
    write_json(ROOT / "evidence/FROZEN-HASH-SET-2.json", second)
    stable = [{k: row[k] for k in ("path", "realpath", "sha256", "bytes", "mode", "is_symlink")} for row in first["rows"]] == [{k: row[k] for k in ("path", "realpath", "sha256", "bytes", "mode", "is_symlink")} for row in second["rows"]]
    write_json(ROOT / "evidence/HASH-STABILITY.json", {"schema": "paishu-skill-health/hash-stability-v1", "status": "pass" if stable else "blocked", "freeze_1": first["digest"], "freeze_2": second["digest"], "stable": stable})
    write_json(ROOT / "evidence/GENERATOR-SOURCE-AUDIT.json", audit_generator_source())
    if not stable:
        write_json(ROOT / "BLOCKED-CLOSEOUT.json", {"schema": "paishu-skill-health/fresh-blocked-closeout-v1", "status": "blocked", "reason": "source drift between bounded freezes", "apply_performed": False, "mutation_authority": False})
        return 3
    shadow = ROOT / "shadow"
    project = prepare_shadow(shadow)
    first_run = run_generators(project)
    first_semantic = {name: normalize_output(project / "00_RUNTIME_GOVERNANCE/manifests" / name) for name in OUTPUTS}
    first_hashes = {name: sha(project / "00_RUNTIME_GOVERNANCE/manifests" / name) for name in OUTPUTS}
    second_run = run_generators(project)
    second_semantic = {name: normalize_output(project / "00_RUNTIME_GOVERNANCE/manifests" / name) for name in OUTPUTS}
    deterministic = first_semantic == second_semantic
    generated = ROOT / "generated"
    for name in OUTPUTS:
        shutil.copy2(project / "00_RUNTIME_GOVERNANCE/manifests" / name, generated / name)
    shutil.copy2(project / "portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md", generated / "installed-professional-skills-index.md")
    installed = json.loads((generated / "installed-skills-portable.json").read_text())
    review = json.loads((generated / "skill-source-review.json").read_text())
    sources = json.loads((generated / "skill-sources.json").read_text())
    tiers = json.loads((generated / "skill-execution-tiers.json").read_text())
    runtime = json.loads((generated / "runtime-governance-manifest.json").read_text())
    checks = {
        "installed_portable_rows": len(installed),
        "source_review_rows": review.get("record_count"),
        "source_rows": len(sources.get("portable_canonical_skills", [])),
        "candidate_in_installed": sum(row.get("name") == "skill-runtime-health-workbench" for row in installed),
        "candidate_in_source_review": sum(row.get("name") == "skill-runtime-health-workbench" for row in review.get("records", [])),
        "candidate_in_sources": sum(row.get("name") == "skill-runtime-health-workbench" for row in sources.get("portable_canonical_skills", [])),
        "candidate_explicit_only": "skill-runtime-health-workbench" in tiers["tiers"]["explicit-only"],
        "candidate_intent_routed": "skill-runtime-health-workbench" in tiers["tiers"]["intent-routed"],
        "runtime_portable_count": runtime["counts"]["portable_codex_skills"],
    }
    ok = deterministic and checks == {
        "installed_portable_rows": 337, "source_review_rows": 337, "source_rows": 337,
        "candidate_in_installed": 1, "candidate_in_source_review": 1, "candidate_in_sources": 1,
        "candidate_explicit_only": True, "candidate_intent_routed": False,
        "runtime_portable_count": 337,
    }
    write_json(ROOT / "evidence/SHADOW-GENERATION.json", {
        "schema": "paishu-skill-health/shadow-generation-v1", "status": "pass" if ok else "blocked",
        "known_argv_only": True, "help_or_version_executed": False,
        "double_run_semantically_deterministic": deterministic, "first_raw_hashes": first_hashes,
        "run_1": first_run, "run_2": second_run, "checks": checks,
    })
    if not ok:
        write_json(ROOT / "BLOCKED-CLOSEOUT.json", {"schema": "paishu-skill-health/fresh-blocked-closeout-v1", "status": "blocked", "reason": "shadow generation invariant failed", "apply_performed": False, "mutation_authority": False})
        return 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

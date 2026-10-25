#!/usr/bin/env python3
"""Validate non-secret gates for the frozen exact-six Current candidate."""

from __future__ import annotations

import hashlib
import json
import os
import stat
import subprocess
import zipfile
from pathlib import Path


PROJECT = Path("/Users/hinchamtsang/GPT Codex PAISHU HONE ")
ROOT = Path(__file__).resolve().parent
STAGE = ROOT / "exact6-candidates"
ZIP = STAGE / "PAISHU-Codex-Current.zip"
CURRENT = PROJECT / "输出/资产包工作区/Current"
NAMES = ["PAISHU-Codex-Current.zip", "PAISHU-Codex-Current.SHA256.txt", "PAISHU-Codex-Current.install.sh", "PAISHU-Codex-Current.install.sh.SHA256.txt", "PAISHU-Codex-Current.system-prompt-runtime.txt", "PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt"]
REVIEW = ROOT / "FINAL-SECRET-REVIEW-RECEIPT.json"
MEMORY_DIGEST = "98b527339b94c2038d582fef3dcdb316d84218e82920afced1fdf37e4310e681"


def sha_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha_file(path: Path) -> str:
    return sha_bytes(path.read_bytes())


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def write_private(path: Path, value: object) -> str:
    payload = json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode() + b"\n"
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(payload); handle.flush(); os.fsync(handle.fileno())
    return sha_bytes(payload)


def memory_inventory(root: Path) -> dict[str, str]:
    return {path.relative_to(root).as_posix(): sha_file(path) for path in root.rglob("*") if path.is_file() and not path.is_symlink() and ".git" not in path.parts}


def main() -> None:
    review = json.loads(REVIEW.read_text(encoding="utf-8"))
    if review.get("status") != "PASS" or review.get("secret_unresolved_count") != 0 or review.get("zip_sha256") != sha_file(ZIP):
        raise SystemExit("final secret receipt drift")
    if sorted(path.name for path in STAGE.iterdir() if path.is_file()) != sorted(NAMES):
        raise SystemExit("exact6 surface drift")
    for sidecar, target in ((NAMES[1], NAMES[0]), (NAMES[3], NAMES[2]), (NAMES[5], NAMES[4])):
        if (STAGE / sidecar).read_text(encoding="utf-8").split()[0] != sha_file(STAGE / target):
            raise SystemExit("checksum pair drift")
    if subprocess.run(["bash", "-n", str(STAGE / NAMES[2])], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        raise SystemExit("installer syntax")
    portable_memory = memory_inventory(PROJECT / "portable-runtime/.codex/memories")
    live_memory = memory_inventory(Path("/Users/hinchamtsang/.codex/memories"))
    if len(portable_memory) != 324 or portable_memory != live_memory:
        raise SystemExit("Memory diff0 drift")

    skill_names = set(); agent_tomls = set(); agent_skill_names = set(); private = []; print_members = []; white = []; manifest_checks = {}
    with zipfile.ZipFile(ZIP) as bundle:
        if bundle.testzip() is not None or len(bundle.namelist()) != len(set(bundle.namelist())):
            raise SystemExit("ZIP integrity")
        for info in bundle.infolist():
            name = info.filename
            if name.startswith("PAISHU-Codex-Current/portable-runtime/.codex/skills/") and name.endswith("/SKILL.md"):
                skill_names.add(name)
            agent_marker = "PAISHU-Codex-Current/portable-runtime/.codex/agents/"
            if name.endswith(".toml") and name.startswith(agent_marker) and "/" not in name[len(agent_marker):]:
                agent_tomls.add(name)
            if name.startswith("PAISHU-Codex-Current/portable-runtime/.agents/skills/") and name.endswith("/SKILL.md"):
                agent_skill_names.add(name)
            if "raw_variant_preservation" in name or name.endswith("/raw_memories.md"):
                private.append(sha_bytes(name.encode()))
            if "/print-image-reconstruction/" in name:
                print_members.append(sha_bytes(name.encode()))
            if any(token in name for token in ("SHENLAN", "shenlan", "深澜")):
                white.append(sha_bytes(name.encode()))
            for relative in ("00_RUNTIME_GOVERNANCE/state/runtime-version.json", "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json", "00_RUNTIME_GOVERNANCE/manifests/skill-execution-tiers.json"):
                if name.endswith("/" + relative):
                    manifest_checks[relative] = sha_bytes(bundle.read(info)) == sha_file(PROJECT / relative)
        runtime_prompt_member = next((name for name in bundle.namelist() if name.endswith("/Current.system-prompt-runtime.md")), None)
        if not runtime_prompt_member or bundle.read(runtime_prompt_member) != (PROJECT / "skill_system/codex-v5/codex-prompt-v6.0-runtime.md").read_bytes():
            raise SystemExit("runtime prompt member drift")
    if private or print_members or white:
        raise SystemExit("package exclusion/white-label gate")
    if not all(manifest_checks.values()) or len(manifest_checks) != 3:
        raise SystemExit("Manifest/runtime parity")
    portable_skills = len(list((PROJECT / "portable-runtime/.codex/skills").glob("*/SKILL.md")))
    portable_agents = len(list((PROJECT / "portable-runtime/.codex/agents").glob("*.toml")))
    portable_agent_skills = len(list((PROJECT / "portable-runtime/.agents/skills").glob("*/SKILL.md")))
    # The personal/private print-image Skill is the one intentional Skill-tree
    # exclusion from Current; Agents and Agent Skills remain complete.
    if (len(skill_names), len(agent_tomls), len(agent_skill_names)) != (portable_skills - 1, portable_agents, portable_agent_skills):
        raise SystemExit("Skills/Agents/AgentSkills counts")
    if (STAGE / NAMES[4]).read_bytes() != (PROJECT / "skill_system/codex-v5/codex-prompt-v6.0-runtime.md").read_bytes():
        raise SystemExit("external runtime prompt drift")

    package_plan = {
        "schema_version": "paishu/current-exact6-package-profile-plan-v1",
        "status": "PASS",
        "mutation_authority": False,
        "package_redactions": 19,
        "package_exclusions": 1,
        "exact5": {"logical": 5, "applied": 4, "source_satisfied": 1},
        "private_raw_exclusions": 7,
        "print_image_exclusions": 8,
        "credential_fixture_reclassification_sha256": "706b443e58aee5fe918eb953dc061788e7cfe438b9c44f99b26b09bd4f945096",
        "secret_review_receipt_sha256": sha_file(REVIEW),
        "secret_unresolved": 0,
        "raw_values_emitted": False,
    }
    plan_sha = write_private(ROOT / "PACKAGE20-PLAN.json", package_plan)
    profile = {
        "schema_version": "paishu/simplified-payload-receipt-v1",
        "status": "PASS",
        "zip_sha256": sha_file(ZIP),
        "exact6_count": 6,
        "package20_redaction_count": 19,
        "exclude_count": 1,
        "private_count": 0,
        "print_count": 0,
        "secret_unresolved_nonrotation": 0,
        "secret_unresolved_count": 0,
        "safe_test_fixture_settled": True,
        "memory_digest": MEMORY_DIGEST,
        "memory_diff": 0,
        "manifest_runtime_parity": True,
        "white_label": True,
        "installer_syntax": True,
        "checksum_pairs": 3,
        "skills": portable_skills - 1,
        "portable_skills": portable_skills,
        "agents": portable_agents,
        "agent_skills": portable_agent_skills,
        "package_plan_sha256": plan_sha,
        "secret_review_receipt_sha256": sha_file(REVIEW),
        "canonical_builder_sha256": sha_file(PROJECT / "scripts/build_current_package.py"),
        "canonical_contract_sha256": sha_file(PROJECT / "scripts/current_package_contract.py"),
        "raw_values_emitted": False,
    }
    profile_sha = write_private(ROOT / "PAYLOAD-PROFILE-RECEIPT.json", profile)
    print(json.dumps({"ok": True, "zip_sha256": sha_file(ZIP), "package_plan_sha256": plan_sha, "profile_receipt_sha256": profile_sha, "skills": portable_skills - 1, "portable_skills": portable_skills, "agents": portable_agents, "agent_skills": portable_agent_skills, "memory_diff": 0, "secret_unresolved": 0}, sort_keys=True))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Validate the six ecommerce skills, their route, packages, and release bundle."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

from audit_portable_runtime import validate_skill


PROJECT = Path(__file__).resolve().parents[1]
PORTABLE = PROJECT / "portable-runtime/.codex/skills"
KNOWLEDGE = PROJECT / "knowledge-retrieval/02_SOP/ecommerce-six-blades"
COMPILED = PROJECT / "knowledge-retrieval/99_COMPILED_SKILLS"
ROUTER = PORTABLE / "yonghu-preferences/user-skills/skill-router-style.md"
INDEX = PORTABLE / "yonghu-preferences/user-skills/installed-professional-skills-index.md"
SOURCE_SHA256 = "d69fda9513a05ac1266c2a36ada99b8a0edd0fc4044312839eb89475fbf6ac2b"
SCHEMA_VERSION = "commerce-content-pipeline/v1"
ACTIVE_ROUTE = "PAISHU Source Route"
PIPELINE = [
    ("extract-ecommerce-review-pains", "差评官", "review-pain-map"),
    ("identify-ecommerce-niche-angles", "锐角切入官", "niche-entry-map"),
    ("map-ecommerce-content-whitespace", "空位测绘官", "content-whitespace-map"),
    ("compile-ecommerce-knowledge-base", "总知识库编译官", "commerce-master-kb"),
    ("forge-ecommerce-hook-scripts", "钩子脚本锻造官", "hook-script-batch"),
    ("rewrite-ecommerce-scripts-for-speech", "脚本口语化改写官", "spoken-script-batch"),
]
REQUIRED = (
    "SKILL.md",
    "LICENSE",
    "agents/openai.yaml",
    "references/pipeline-contract.md",
    "references/output-contract.md",
    "references/source-attribution.md",
    "scripts/validate_artifact.py",
    "scripts/test_validate_artifact.py",
)
JUNK_PARTS = {"__pycache__", ".DS_Store"}
JUNK_SUFFIXES = {".pyc", ".pyo", ".swp"}


def sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def included_files(root: Path) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if any(part in JUNK_PARTS for part in relative.parts):
            continue
        if path.suffix in JUNK_SUFFIXES:
            continue
        files[relative.as_posix()] = path.read_bytes()
    return files


def zip_files(path: Path, prefix: str = "") -> dict[str, bytes]:
    with zipfile.ZipFile(path) as archive:
        result: dict[str, bytes] = {}
        for name in sorted(archive.namelist()):
            if name.endswith("/"):
                continue
            normalized = name
            if prefix:
                expected = prefix.rstrip("/") + "/"
                if not name.startswith(expected):
                    raise ValueError(f"archive member outside expected root: {name}")
                normalized = name[len(expected) :]
            result[normalized] = archive.read(name)
        return result


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end < 0:
        return {}
    values: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            key, value = line.split(":", 1)
            values[key.strip()] = value.strip().strip("\"")
    return values


def run(command: list[str]) -> tuple[int, str]:
    completed = subprocess.run(
        command,
        cwd=PROJECT,
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        env={**__import__("os").environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    return completed.returncode, completed.stdout


def check_release(
    release_dir: Path,
    archive: Path | None,
    errors: list[str],
    details: dict[str, object],
) -> None:
    if not release_dir.is_dir():
        errors.append(f"release directory missing: {release_dir}")
        return

    manifest_path = release_dir / "MANIFEST.json"
    if not manifest_path.is_file():
        errors.append("release MANIFEST.json missing")
        return
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        errors.append(f"release manifest unreadable: {exc}")
        return

    expected_names = [name for name, _, _ in PIPELINE]
    manifest_names = [row.get("name") for row in manifest.get("skills", [])]
    expected_manifest = {
        "active_route": ACTIVE_ROUTE,
        "schema_version": SCHEMA_VERSION,
        "business_skill_count": 6,
        "orchestrator_skill_count": 0,
        "orchestration_contract_count": 1,
        "source_sha256": SOURCE_SHA256,
    }
    for key, expected in expected_manifest.items():
        if manifest.get(key) != expected:
            errors.append(f"release manifest {key} mismatch")
    if manifest_names != expected_names:
        errors.append("release manifest skill order or names mismatch")

    canonical_release_files = {
        "docs/ecommerce-six-blades-spec.md": KNOWLEDGE / "kb/ecommerce-six-blades-spec.md",
        "docs/pipeline-contract.md": KNOWLEDGE / "kb/pipeline-contract.md",
        "docs/compliance-reference.md": KNOWLEDGE / "kb/compliance-reference.md",
        "docs/source-attribution.md": KNOWLEDGE / "kb/source-attribution.md",
        "source/电商内容组合拳.md": KNOWLEDGE / "source/电商内容组合拳.md",
    }
    for relative, canonical in canonical_release_files.items():
        packaged = release_dir / relative
        if not packaged.is_file():
            errors.append(f"release canonical file missing: {relative}")
        elif not canonical.is_file() or packaged.read_bytes() != canonical.read_bytes():
            errors.append(f"release canonical file is stale: {relative}")

    for name in expected_names:
        package = release_dir / "packages" / f"{name}.skill"
        expanded = release_dir / "skills" / name
        if not package.is_file() or not expanded.is_dir():
            errors.append(f"release missing package or expanded skill: {name}")
            continue
        try:
            if zip_files(package) != included_files(expanded):
                errors.append(f"release package differs from expanded skill: {name}")
        except (OSError, zipfile.BadZipFile, ValueError) as exc:
            errors.append(f"release package unreadable for {name}: {exc}")

    sums_path = release_dir / "SHA256SUMS"
    if not sums_path.is_file():
        errors.append("release SHA256SUMS missing")
    else:
        declared: dict[str, str] = {}
        for line in sums_path.read_text(encoding="utf-8").splitlines():
            if "  " not in line:
                errors.append(f"malformed SHA256SUMS row: {line}")
                continue
            digest, relative = line.split("  ", 1)
            declared[relative] = digest
        actual = {
            relative: sha256_bytes(content)
            for relative, content in included_files(release_dir).items()
            if relative != "SHA256SUMS"
        }
        if declared != actual:
            errors.append("release SHA256SUMS does not match release files")

    if archive is not None:
        if not archive.is_file():
            errors.append(f"release archive missing: {archive}")
        else:
            try:
                if zip_files(archive, release_dir.name) != included_files(release_dir):
                    errors.append("outer archive differs from release directory")
            except (OSError, zipfile.BadZipFile, ValueError) as exc:
                errors.append(f"outer archive unreadable: {exc}")
            sidecar = Path(str(archive) + ".SHA256.txt")
            if not sidecar.is_file():
                errors.append("outer archive checksum sidecar missing")
            else:
                expected_row = f"{sha256_file(archive)}  {archive.name}"
                if sidecar.read_text(encoding="utf-8").strip() != expected_row:
                    errors.append("outer archive checksum sidecar mismatch")

    details["release_dir"] = str(release_dir)
    details["release_archive"] = str(archive) if archive else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release-dir", type=Path)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    errors: list[str] = []
    details: dict[str, object] = {}

    source = KNOWLEDGE / "source/电商内容组合拳.md"
    if not source.is_file() or sha256_file(source) != SOURCE_SHA256:
        errors.append("canonical source hash mismatch")

    canonical_contract = KNOWLEDGE / "kb/pipeline-contract.md"
    canonical_license = KNOWLEDGE / "kb/LICENSE"
    canonical_attribution = KNOWLEDGE / "kb/source-attribution.md"
    canonical_compliance = KNOWLEDGE / "kb/compliance-reference.md"
    canonical_files = [canonical_contract, canonical_license, canonical_attribution, canonical_compliance]
    for path in canonical_files:
        if not path.is_file():
            errors.append(f"canonical knowledge file missing: {path.relative_to(PROJECT)}")

    total_tests = 0
    for name, display_name, artifact_type in PIPELINE:
        skill_dir = PORTABLE / name
        if not skill_dir.is_dir():
            errors.append(f"portable skill missing: {name}")
            continue
        for relative in REQUIRED:
            if not (skill_dir / relative).is_file():
                errors.append(f"{name}: missing {relative}")

        skill_md = skill_dir / "SKILL.md"
        if skill_md.is_file():
            text = skill_md.read_text(encoding="utf-8")
            metadata = frontmatter(text)
            if metadata.get("name") != name:
                errors.append(f"{name}: frontmatter name mismatch")
            lowered = text.lower()
            if ("to" + "do") in lowered or ("place" + "holder") in lowered:
                errors.append(f"{name}: unresolved template marker")
            if artifact_type not in text:
                errors.append(f"{name}: owned artifact type absent from SKILL.md")

        if canonical_contract.is_file() and (skill_dir / "references/pipeline-contract.md").is_file():
            if (skill_dir / "references/pipeline-contract.md").read_bytes() != canonical_contract.read_bytes():
                errors.append(f"{name}: pipeline contract differs from canonical")
        if canonical_license.is_file() and (skill_dir / "LICENSE").is_file():
            if (skill_dir / "LICENSE").read_bytes() != canonical_license.read_bytes():
                errors.append(f"{name}: license differs from canonical")
        if canonical_attribution.is_file() and (skill_dir / "references/source-attribution.md").is_file():
            if (skill_dir / "references/source-attribution.md").read_bytes() != canonical_attribution.read_bytes():
                errors.append(f"{name}: source attribution differs from canonical")
        if name in {"forge-ecommerce-hook-scripts", "rewrite-ecommerce-scripts-for-speech"}:
            compliance = skill_dir / "references/compliance-reference.md"
            if not compliance.is_file():
                errors.append(f"{name}: compliance reference missing")
            elif canonical_compliance.is_file() and compliance.read_bytes() != canonical_compliance.read_bytes():
                errors.append(f"{name}: compliance reference differs from canonical")

        yaml_path = skill_dir / "agents/openai.yaml"
        if yaml_path.is_file():
            yaml_text = yaml_path.read_text(encoding="utf-8")
            short_match = re.search(r"^\s*short_description:\s*[\"']?(.*?)[\"']?\s*$", yaml_text, re.M)
            if not short_match or not 25 <= len(short_match.group(1)) <= 64:
                errors.append(f"{name}: short_description must be 25 to 64 characters")
            if f"${name}" not in yaml_text:
                errors.append(f"{name}: default prompt does not name its skill")
            if not re.search(r"allow_implicit_invocation:\s*true", yaml_text):
                errors.append(f"{name}: implicit invocation policy is not enabled")
            if display_name not in yaml_text:
                errors.append(f"{name}: display name absent from openai.yaml")

        # Use the project-owned strict YAML-safe validator so the permanent
        # release gate does not depend on an ambient PyYAML installation in
        # Codex's system skill runtime. This is the same fail-closed validator
        # used by the full Portable audit and accepts no extra frontmatter keys.
        valid, message = validate_skill(skill_dir)
        if not valid:
            errors.append(f"{name}: strict skill validation failed: {message}")

        tests = skill_dir / "scripts/test_validate_artifact.py"
        if tests.is_file():
            code, output = run([sys.executable, "-B", str(tests)])
            if code:
                errors.append(f"{name}: tests failed: {output.strip()}")
            count_match = re.search(r"Ran\s+(\d+)\s+tests?", output)
            if count_match:
                total_tests += int(count_match.group(1))
            elif not code:
                errors.append(f"{name}: test count was not reported")

        package = COMPILED / f"{name}.skill"
        if not package.is_file():
            errors.append(f"compiled package missing: {package.name}")
        else:
            try:
                if zip_files(package) != included_files(skill_dir):
                    errors.append(f"compiled package differs from portable skill: {name}")
            except (OSError, zipfile.BadZipFile, ValueError) as exc:
                errors.append(f"compiled package unreadable for {name}: {exc}")

    e2e_test = (
        PORTABLE
        / "rewrite-ecommerce-scripts-for-speech/scripts/test_six_stage_e2e.py"
    )
    if not e2e_test.is_file():
        errors.append("six-stage end-to-end test is missing")
    else:
        code, output = run([sys.executable, "-B", str(e2e_test)])
        if code:
            errors.append(f"six-stage end-to-end test failed: {output.strip()}")
        count_match = re.search(r"Ran\s+(\d+)\s+tests?", output)
        if count_match:
            total_tests += int(count_match.group(1))
        elif not code:
            errors.append("six-stage end-to-end test count was not reported")

    junk = []
    for name, _, _ in PIPELINE:
        skill_dir = PORTABLE / name
        if not skill_dir.exists():
            continue
        for path in skill_dir.rglob("*"):
            relative = path.relative_to(skill_dir)
            if any(part in JUNK_PARTS for part in relative.parts) or path.suffix in JUNK_SUFFIXES:
                junk.append(str(path.relative_to(PROJECT)))
    if junk:
        errors.append("runtime junk remains: " + ", ".join(sorted(junk)))

    route_text = ROUTER.read_text(encoding="utf-8") if ROUTER.is_file() else ""
    index_text = INDEX.read_text(encoding="utf-8") if INDEX.is_file() else ""
    positions = [route_text.find(name) for name, _, _ in PIPELINE]
    if any(position < 0 for position in positions) or positions != sorted(positions):
        errors.append("router does not declare the six skills in fixed order")
    required_route_phrases = (
        "Do not introduce a seventh ecommerce orchestrator Skill",
        "Only ready artifacts continue",
        "PAISHU Source Route",
    )
    for phrase in required_route_phrases:
        if phrase not in route_text:
            errors.append(f"router missing required control: {phrase}")
    for name, _, _ in PIPELINE:
        expected_row = f"| `{name}` | `{name}` |"
        if index_text.count(expected_row) != 1:
            errors.append(f"compatibility index must list {name} exactly once")

    metadata_text = (KNOWLEDGE / "metadata.yml").read_text(encoding="utf-8")
    if not re.search(r"^status:\s*active\s*$", metadata_text, re.M):
        errors.append("knowledge metadata status is not active")
    if not re.search(r"^skill_compilation:\s*active\s*$", metadata_text, re.M):
        errors.append("knowledge metadata skill_compilation is not active")
    compiled_names = re.findall(r"^\s{2}-\s+([a-z0-9-]+)\s*$", metadata_text, re.M)
    if compiled_names != [name for name, _, _ in PIPELINE]:
        errors.append("knowledge metadata compiled skill list mismatch")
    tick = chr(96)
    readme_text = (KNOWLEDGE / "README.md").read_text(encoding="utf-8")
    governance_text = (KNOWLEDGE / "governance.md").read_text(encoding="utf-8")
    if f"状态：{tick}active{tick}" not in readme_text:
        errors.append("knowledge README is not active")
    if f"当前状态：{tick}active{tick}" not in governance_text:
        errors.append("knowledge governance is not active")

    compiled_readme = (COMPILED / "README.md").read_text(encoding="utf-8")
    for name, _, _ in PIPELINE:
        if f"{name}.skill" not in compiled_readme:
            errors.append(f"compiled README missing {name}.skill")

    for name in ("compile-ecommerce-knowledge-base", "forge-ecommerce-hook-scripts", "rewrite-ecommerce-scripts-for-speech"):
        text = (PORTABLE / name / "SKILL.md").read_text(encoding="utf-8")
        if "--upstream" not in text:
            errors.append(f"{name}: composed validation command absent")

    if args.release_dir:
        check_release(args.release_dir.resolve(), args.archive.resolve() if args.archive else None, errors, details)
    elif args.archive:
        errors.append("--archive requires --release-dir")

    details.update(
        {
            "schema_version": SCHEMA_VERSION,
            "active_route": ACTIVE_ROUTE,
            "business_skill_count": len(PIPELINE),
            "orchestrator_skill_count": 0,
            "orchestration_contract_count": 1,
            "unit_test_count": total_tests,
            "canonical_contract_sha256": sha256_file(canonical_contract) if canonical_contract.is_file() else None,
            "compiled_skill_count": sum((COMPILED / f"{name}.skill").is_file() for name, _, _ in PIPELINE),
        }
    )
    result = {"ok": not errors, "errors": errors, **details}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    raise SystemExit(main())

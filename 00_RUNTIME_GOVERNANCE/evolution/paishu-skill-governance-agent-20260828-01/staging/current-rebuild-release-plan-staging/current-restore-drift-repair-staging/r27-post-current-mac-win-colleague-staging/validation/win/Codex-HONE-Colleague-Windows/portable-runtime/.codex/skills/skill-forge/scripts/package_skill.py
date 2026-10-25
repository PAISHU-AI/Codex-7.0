#!/usr/bin/env python3
"""
package_skill.py · Skill Packaging with L1/L2/L3 Defense

Usage:
  python3 scripts/package_skill.py --skill-dir <path> --output <dist-dir>
  python3 scripts/package_skill.py --skill-dir <path> --output <dist-dir> --include-version

Purpose:
  Build a .skill package (ZIP-format) with three layers of defense:
    L1: self_audit.py must pass (delegated)
    L2: V1-V8 structural verification (in-script)
    L3: byte-level magic + suffix verification (in-script)

Inputs:
  --skill-dir:        path to the Skill root
  --output:           output directory (will be created if absent)
  --include-version:  if set, filename becomes {name}-{version}.skill

Outputs:
  {output}/{name}.skill OR {output}/{name}-{version}.skill
  Exit codes:
    0 = .skill created and L1/L2/L3 verified
    1 = a verification step failed
    2 = script error

Dependencies:
  Python 3.10+ stdlib only.

Author: <UserName>
License: Copyright (c) 2026 <UserName>. All rights reserved.
"""
from __future__ import annotations
import argparse
import re
import subprocess
import sys
import zipfile
from pathlib import Path


# === Configuration constants ===

# Paths excluded from the package (AP-34 / evals/ exclusion rules)
PACKAGE_EXCLUDE_PATHS = {
    'evals',           # dev-time eval assets
    '.git',
    '.github',
    '__pycache__',
    '.DS_Store',
    'node_modules',
    'dist',            # avoid recursive packaging
    '.pytest_cache',
    '.ruff_cache',
    '.mypy_cache',
}

ZIP_MAGIC = b'PK\x03\x04'
REQUIRED_SUFFIX = '.skill'


# === Frontmatter parsing (minimal, mirrors self_audit.py) ===

def extract_name_and_version(skill_md: Path) -> tuple[str, str | None]:
    """Extract name and version from SKILL.md frontmatter."""
    content = skill_md.read_text(encoding="utf-8")
    if not content.startswith("---"):
        return ("", None)
    end_match = re.search(r'^---\s*$', content[3:], re.MULTILINE)
    if not end_match:
        return ("", None)
    fm_text = content[3:3 + end_match.start()]

    name_match = re.search(r'^name:\s*([a-z0-9-]+)', fm_text, re.MULTILINE)
    if not name_match:
        return ("", None)
    name = name_match.group(1).strip()

    # Version (under metadata)
    version_match = re.search(r'version:\s*"([^"]+)"', fm_text)
    version = version_match.group(1).strip() if version_match else None
    return (name, version)


def slugify_version(version: str) -> str:
    """Convert "v1.0 · Genesis Edition · 2026-05" -> "v1.0-genesis-2026-05"."""
    s = version.lower()
    s = re.sub(r'[·\s]+', '-', s)
    s = re.sub(r'-+', '-', s)
    s = re.sub(r'[^a-z0-9.-]', '', s)
    return s.strip('-')


# === L1: delegated to self_audit.py ===

def verify_l1_self_audit(skill_dir: Path) -> tuple[bool, str]:
    """Run self_audit.py; pass iff exit code 0."""
    audit_script = skill_dir / "scripts" / "self_audit.py"
    if not audit_script.exists():
        return (False, f"L1: self_audit.py not found at {audit_script}")
    try:
        result = subprocess.run(
            [sys.executable, str(audit_script), "--skill-dir", str(skill_dir)],
            capture_output=True, text=True, timeout=60,
        )
    except subprocess.TimeoutExpired:
        return (False, "L1: self_audit.py timed out (>60s)")
    if result.returncode != 0:
        last_lines = "\n".join(result.stdout.splitlines()[-5:])
        return (False, f"L1: self_audit.py exit code {result.returncode}\n{last_lines}")
    return (True, "L1: self_audit.py passed")


# === L2: V1-V8 structural verification ===

def verify_l2_structure(skill_dir: Path) -> tuple[bool, list[str]]:
    """V1-V8 structural checks before packaging."""
    issues: list[str] = []

    # V1: SKILL.md exists
    if not (skill_dir / "SKILL.md").exists():
        issues.append("V1: SKILL.md missing")

    # V2: README.md exists
    if not (skill_dir / "README.md").exists():
        issues.append("V2: README.md missing")

    # V3: LICENSE exists
    if not (skill_dir / "LICENSE").exists():
        issues.append("V3: LICENSE missing")

    # V4: required tier files exist
    required_tier = [
        "references/knowledge-map.md",
        "references/state-engineering-foundation.md",
        "shared/anti-patterns.md",
        "compilers/COMPILER-INDEX.md",
        "engines/e10-strategic-court.md",
    ]
    for rt in required_tier:
        if not (skill_dir / rt).exists():
            issues.append(f"V4: required-tier file missing: {rt}")

    # V5: frontmatter parses
    name, version = extract_name_and_version(skill_dir / "SKILL.md")
    if not name:
        issues.append("V5: SKILL.md frontmatter name not parseable")

    # V6: scripts/ present and executable scripts exist
    for script_name in ["self_audit.py", "package_skill.py", "calculate_sqs_score.py"]:
        if not (skill_dir / "scripts" / script_name).exists():
            issues.append(f"V6: scripts/{script_name} missing")

    # V7: evals/ excluded (must not be in PACKAGE_EXCLUDE_PATHS issue — they are by construction)
    if "evals" not in PACKAGE_EXCLUDE_PATHS:
        issues.append("V7: PACKAGE_EXCLUDE_PATHS missing 'evals' — internal config bug")

    # V8: at least one engine file exists
    engines_dir = skill_dir / "engines"
    if not engines_dir.exists() or not any(engines_dir.glob("e*.md")):
        issues.append("V8: no engine files in engines/")

    return (len(issues) == 0, issues)


# === L3: byte-level magic + suffix verification ===

def verify_l3_byte_magic(skill_path: Path) -> tuple[bool, str]:
    """Verify the output file has ZIP magic + .skill suffix."""
    if skill_path.suffix != REQUIRED_SUFFIX:
        return (False, f"L3: suffix is '{skill_path.suffix}', expected '{REQUIRED_SUFFIX}'")
    with open(skill_path, 'rb') as f:
        magic = f.read(4)
    if magic != ZIP_MAGIC:
        return (False, f"L3: bytes {magic!r} != ZIP magic {ZIP_MAGIC!r}")
    return (True, f"L3: byte magic + suffix verified for {skill_path.name}")


# === Core packaging ===

def is_excluded(rel_path: Path) -> bool:
    """Check if a relative path should be excluded from the package."""
    parts = rel_path.parts
    return any(part in PACKAGE_EXCLUDE_PATHS for part in parts)


def build_zip(skill_dir: Path, output_path: Path) -> tuple[bool, str]:
    """Walk skill_dir and write ZIP to output_path."""
    try:
        files_included = 0
        files_excluded = 0
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for path in sorted(skill_dir.rglob('*')):
                if not path.is_file():
                    continue
                rel = path.relative_to(skill_dir)
                if is_excluded(rel):
                    files_excluded += 1
                    continue
                zf.write(path, rel)
                files_included += 1
        return (True, f"packaged {files_included} files (excluded {files_excluded})")
    except (zipfile.BadZipFile, OSError) as e:
        return (False, f"packaging failed: {type(e).__name__}: {e}")


# === Main entry ===

def main() -> int:
    parser = argparse.ArgumentParser(description="Build .skill package with L1/L2/L3 defense")
    parser.add_argument("--skill-dir", type=Path, required=True, help="path to Skill root")
    parser.add_argument("--output", type=Path, required=True, help="output directory")
    parser.add_argument("--include-version", action="store_true",
                        help="filename: {name}-{version}.skill (default: {name}.skill)")
    args = parser.parse_args()

    skill_dir = args.skill_dir
    if not skill_dir.is_dir():
        print(f"ERROR: {skill_dir} is not a directory", file=sys.stderr)
        return 2

    args.output.mkdir(parents=True, exist_ok=True)

    print("━━━ L1: Static Self-Audit ━━━")
    ok, msg = verify_l1_self_audit(skill_dir)
    print(("✅ " if ok else "❌ ") + msg)
    if not ok:
        return 1

    print("\n━━━ L2: Structural Verification ━━━")
    ok, l2_issues = verify_l2_structure(skill_dir)
    if ok:
        print("✅ L2: V1-V8 all passed")
    else:
        for issue in l2_issues:
            print(f"❌ {issue}")
        return 1

    name, version = extract_name_and_version(skill_dir / "SKILL.md")
    if args.include_version and version:
        out_name = f"{name}-{slugify_version(version)}.skill"
    else:
        out_name = f"{name}.skill"
    output_path = args.output / out_name

    print(f"\n━━━ Building {output_path.name} ━━━")
    ok, msg = build_zip(skill_dir, output_path)
    print(("✅ " if ok else "❌ ") + msg)
    if not ok:
        return 1

    print("\n━━━ L3: Byte-Level Magic + Suffix ━━━")
    ok, msg = verify_l3_byte_magic(output_path)
    print(("✅ " if ok else "❌ ") + msg)
    if not ok:
        return 1

    print(f"\n✅ Package built and verified: {output_path}")
    print(f"   Size: {output_path.stat().st_size:,} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())

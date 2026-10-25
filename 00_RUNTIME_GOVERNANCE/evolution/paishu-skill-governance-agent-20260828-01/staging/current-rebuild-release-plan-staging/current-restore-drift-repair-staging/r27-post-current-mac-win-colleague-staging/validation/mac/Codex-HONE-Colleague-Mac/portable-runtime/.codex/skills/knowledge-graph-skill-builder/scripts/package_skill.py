#!/usr/bin/env python3
"""
package_skill.py · Package a Skill into ZIP/.skill with byte-level verification.

Works for BOTH:
  - this builder itself (knowledge-graph-skill-builder)
  - any KG-as-Skill product it forges (auto-detects structure)

Usage:
  python3 scripts/package_skill.py --skill-dir <path> --output <dist-dir>
  python3 scripts/package_skill.py --skill-dir <path> --output <dist-dir> --include-version

Defense:
  L2: structural checks (SKILL.md / LICENSE present; frontmatter parses)
  L3: ZIP magic (PK\\x03\\x04) + .skill suffix — the immutable format iron rule (AP-07)

Exit: 0 = built+verified | 1 = verification failed | 2 = script error
Deps: Python 3.10+ stdlib only.

Author: <UserName>
License: Copyright (c) 2026 <UserName>. All rights reserved.
"""
from __future__ import annotations
import argparse
import re
import sys
import zipfile
from pathlib import Path

EXCLUDE = {"evals", ".git", ".github", "__pycache__", ".DS_Store",
           "node_modules", "dist", ".pytest_cache", ".ruff_cache", ".mypy_cache"}
ZIP_MAGIC = b"PK\x03\x04"
REQUIRED_SUFFIX = ".skill"


def extract_name_version(skill_md: Path) -> tuple[str, str | None]:
    content = skill_md.read_text(encoding="utf-8")
    if not content.startswith("---"):
        return ("", None)
    end = re.search(r"^---\s*$", content[3:], re.MULTILINE)
    if not end:
        return ("", None)
    fm = content[3:3 + end.start()]
    nm = re.search(r"^name:\s*([a-z0-9-]+)", fm, re.MULTILINE)
    vm = re.search(r'version:\s*"([^"]+)"', fm)
    return (nm.group(1).strip() if nm else "", vm.group(1).strip() if vm else None)


def slugify(v: str) -> str:
    s = re.sub(r"[·\s]+", "-", v.lower())
    s = re.sub(r"[^a-z0-9.-]", "", s)
    return re.sub(r"-+", "-", s).strip("-")


def verify_l2(skill_dir: Path) -> list[str]:
    issues = []
    if not (skill_dir / "SKILL.md").exists():
        issues.append("L2: SKILL.md missing")
    if not (skill_dir / "LICENSE").exists():
        issues.append("L2: LICENSE missing")
    name, _ = extract_name_version(skill_dir / "SKILL.md") if (skill_dir / "SKILL.md").exists() else ("", None)
    if not name:
        issues.append("L2: SKILL.md frontmatter name not parseable")
    return issues


def is_excluded(rel: Path) -> bool:
    return any(part in EXCLUDE for part in rel.parts)


def build_zip(skill_dir: Path, out: Path) -> tuple[bool, str]:
    try:
        n = 0
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
            for p in sorted(skill_dir.rglob("*")):
                if p.is_file() and not is_excluded(p.relative_to(skill_dir)):
                    zf.write(p, p.relative_to(skill_dir))
                    n += 1
        return (True, f"packaged {n} files")
    except (zipfile.BadZipFile, OSError) as e:
        return (False, f"{type(e).__name__}: {e}")


def verify_l3(path: Path) -> tuple[bool, str]:
    if path.suffix != REQUIRED_SUFFIX:
        return (False, f"L3: suffix '{path.suffix}' != '{REQUIRED_SUFFIX}'")
    with open(path, "rb") as f:
        if f.read(4) != ZIP_MAGIC:
            return (False, "L3: ZIP magic mismatch")
    return (True, f"L3: magic + suffix verified ({path.name})")


def verify_nav(skill_dir: Path) -> tuple[bool, str]:
    """If audit_next_read.py is present, run it; dead links / unreachable (exit 1) block packaging."""
    return _run_gate(skill_dir, "audit_next_read.py", "nav")


def verify_length(skill_dir: Path) -> tuple[bool, str]:
    """If check_length.py is present, run it; over-limit P0 (exit 1) blocks packaging."""
    return _run_gate(skill_dir, "check_length.py", "length")


def _run_gate(skill_dir: Path, script: str, label: str) -> tuple[bool, str]:
    s = skill_dir / "scripts" / script
    if not s.exists():
        return (True, f"{label}: {script} absent — skipped")
    import subprocess
    try:
        r = subprocess.run([sys.executable, str(s), "--skill-dir", str(skill_dir)],
                           capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return (False, f"{label}: {script} timed out")
    if r.returncode != 0:
        tail = "\n".join(r.stdout.splitlines()[-6:])
        return (False, f"{label}: {script} failed (exit {r.returncode})\n{tail}")
    return (True, f"{label}: {script} passed")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skill-dir", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--include-version", action="store_true")
    args = ap.parse_args()

    if not args.skill_dir.is_dir():
        print(f"ERROR: {args.skill_dir} not a directory", file=sys.stderr)
        return 2
    args.output.mkdir(parents=True, exist_ok=True)

    print("━━━ L2: Structure ━━━")
    issues = verify_l2(args.skill_dir)
    if issues:
        for i in issues:
            print(f"❌ {i}")
        return 1
    print("✅ L2 passed")

    print("\n━━━ L2.5: Next-Read chain ━━━")
    ok, msg = verify_nav(args.skill_dir)
    print(("✅ " if ok else "❌ ") + msg)
    if not ok:
        return 1

    print("\n━━━ L2.6: Length discipline ━━━")
    ok, msg = verify_length(args.skill_dir)
    print(("✅ " if ok else "❌ ") + msg)
    if not ok:
        return 1

    name, version = extract_name_version(args.skill_dir / "SKILL.md")
    out_name = f"{name}-{slugify(version)}.skill" if (args.include_version and version) else f"{name}.skill"
    out_path = args.output / out_name

    print(f"\n━━━ Building {out_name} ━━━")
    ok, msg = build_zip(args.skill_dir, out_path)
    print(("✅ " if ok else "❌ ") + msg)
    if not ok:
        return 1

    print("\n━━━ L3: Byte magic + suffix ━━━")
    ok, msg = verify_l3(out_path)
    print(("✅ " if ok else "❌ ") + msg)
    if not ok:
        return 1

    print(f"\n✅ Built: {out_path}  ({out_path.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

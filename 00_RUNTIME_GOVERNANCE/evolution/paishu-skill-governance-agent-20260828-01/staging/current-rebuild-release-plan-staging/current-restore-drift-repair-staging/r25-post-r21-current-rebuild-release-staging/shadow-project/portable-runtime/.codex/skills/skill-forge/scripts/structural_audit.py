#!/usr/bin/env python3
"""Structural audit for skill-forge."""

import re
import sys
from pathlib import Path

SKILL_DIR = Path(".")


def check_engine_sections():
    """Each engines/eXX-*.md should have the 6 required sections."""
    required = [
        ("Position", r"(§|##).*Position"),
        ("Responsibilities", r"(§|##).*Responsibil"),
        ("Input/Output", r"(§|##).*Input.*Output|##.*I/O|Contract"),
        ("Anti-Patterns Bound", r"(§|##).*Anti-Pattern"),
        ("Failure Modes", r"(§|##).*Failure Mode"),
        ("Handoff", r"(§|##).*Handoff"),
    ]
    print("=" * 70)
    print("  CHECK · Engine required sections")
    print("=" * 70)
    for engine_file in sorted((SKILL_DIR / "engines").glob("e*.md")):
        try:
            content = engine_file.read_text(encoding="utf-8")
        except Exception:
            continue
        rel = engine_file.relative_to(SKILL_DIR)
        # Audit Engine Exception (engine-skeleton.md §Audit Engine Exception):
        # audit engines declare the exception and use their own §1-§9 structure.
        if re.search(r"Audit Engine Exception|audit engine.*not a production engine|"
                     r"E10's structure differs", content, re.IGNORECASE):
            print(f"  ✅ {rel} (audit-engine exception — own structure)")
            continue
        missing = []
        for name, pattern in required:
            if not re.search(pattern, content, re.IGNORECASE):
                missing.append(name)
        if missing:
            print(f"  ⚠️  {rel}: missing {missing}")
        else:
            print(f"  ✅ {rel}")


def check_case_completeness():
    """Each case-XX-* should have 6 stages + README + deliverables/."""
    print()
    print("=" * 70)
    print("  CHECK · Case study completeness")
    print("=" * 70)
    cases_dir = SKILL_DIR / "examples"
    for case_dir in sorted(cases_dir.glob("case-*")):
        if not case_dir.is_dir():
            continue
        stages = sorted(case_dir.glob("0[1-6]-*.md"))
        readme = (case_dir / "README.md").exists()
        deliverables_dir = case_dir / "04-deliverables"
        deliverables = list(deliverables_dir.glob("*.md")) if deliverables_dir.exists() else []
        status = "✅" if (len(stages) == 5 and readme and deliverables) else "⚠️ "
        # Note: stages = 5 because 04-deliverables/ is a dir, not 04-*.md
        # Plus 01,02,03,05,06 = 5 files
        print(f"  {status} {case_dir.relative_to(SKILL_DIR)}: "
              f"stages={len(stages)}, readme={readme}, deliverables={len(deliverables)}")


def check_schemas():
    """All required schemas present."""
    print()
    print("=" * 70)
    print("  CHECK · Schemas present")
    print("=" * 70)
    schemas_dir = SKILL_DIR / "schemas"
    required = [
        "INDEX.md",
        "case-study.schema.md",
        "changelog-entry.schema.md",
        "l1-court-report.schema.md",
        "skill-frontmatter.schema.md",
        "sqs-output.schema.md",
    ]
    for name in required:
        f = schemas_dir / name
        if f.exists():
            print(f"  ✅ schemas/{name} ({f.read_text(encoding='utf-8').count(chr(10))} lines)")
        else:
            print(f"  ❌ schemas/{name} MISSING")


def check_compilers():
    """Verify all 17 compiler specs present."""
    print()
    print("=" * 70)
    print("  CHECK · Compilers present (target ≥ 17)")
    print("=" * 70)
    compilers = sorted((SKILL_DIR / "compilers").glob("*.md"))
    print(f"  Total: {len(compilers)}")
    for c in compilers:
        print(f"    - {c.relative_to(SKILL_DIR)}")


def check_workflows():
    """Verify M1/M3/M4/M7/M8 + full-pipeline = 6 workflows."""
    print()
    print("=" * 70)
    print("  CHECK · Workflows present (target = 6)")
    print("=" * 70)
    workflows = sorted((SKILL_DIR / "workflows").glob("*.md"))
    print(f"  Total: {len(workflows)}")
    for w in workflows:
        print(f"    - {w.relative_to(SKILL_DIR)}")


def check_templates():
    """Verify templates structure."""
    print()
    print("=" * 70)
    print("  CHECK · Templates structure")
    print("=" * 70)
    templates_dir = SKILL_DIR / "templates"
    for item in sorted(templates_dir.iterdir()):
        if item.is_file() and item.suffix == ".md":
            print(f"  📄 {item.relative_to(SKILL_DIR)}")
        elif item.is_dir():
            children = sorted(item.glob("*.md"))
            print(f"  📁 {item.relative_to(SKILL_DIR)}/ ({len(children)} files)")
            for c in children:
                print(f"      - {c.name}")


def main():
    check_engine_sections()
    check_case_completeness()
    check_schemas()
    check_compilers()
    check_workflows()
    check_templates()


if __name__ == "__main__":
    main()

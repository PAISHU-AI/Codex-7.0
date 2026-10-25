#!/usr/bin/env python3
"""Deep content audit for skill-forge."""

import re
import sys
from pathlib import Path
from collections import defaultdict

SKILL_DIR = Path(".")


def check_fenced_code_blocks(md_files):
    """Each ``` should pair."""
    issues = []
    for md in md_files:
        try:
            content = md.read_text(encoding="utf-8")
        except Exception:
            continue
        # Count ``` at start of lines
        count = sum(1 for line in content.splitlines() if line.lstrip().startswith("```"))
        if count % 2 != 0:
            issues.append((md, f"odd ``` fence count: {count}"))
    return issues


def check_heading_jumps(md_files):
    """Detect heading levels that jump more than 1."""
    issues = []
    for md in md_files:
        try:
            content = md.read_text(encoding="utf-8")
        except Exception:
            continue
        in_code = False
        prev_level = 0
        first_heading = True
        for line_no, line in enumerate(content.splitlines(), 1):
            if line.lstrip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            m = re.match(r'^(#{1,6})\s', line)
            if m:
                level = len(m.group(1))
                if first_heading:
                    first_heading = False
                    prev_level = level
                    continue
                if level > prev_level + 1:
                    issues.append((md, f"line {line_no}: heading jump {prev_level}→{level}"))
                prev_level = level
    return issues


def check_ap_references(md_files):
    """Find AP-XX references and verify they exist in shared/anti-patterns.md."""
    anti_patterns_file = SKILL_DIR / "shared" / "anti-patterns.md"
    if not anti_patterns_file.exists():
        return [], set(), set()
    anti_content = anti_patterns_file.read_text(encoding="utf-8")
    # Defined APs: rows like "| AP-XX | ..."
    defined = set(re.findall(r'AP-\d+', anti_content))
    
    # Find all AP-XX references across files
    references = defaultdict(list)  # AP -> list of source files
    all_refs = set()
    for md in md_files:
        try:
            content = md.read_text(encoding="utf-8")
        except Exception:
            continue
        for m in re.finditer(r'AP-\d+', content):
            ap = m.group(0)
            references[ap].append(md)
            all_refs.add(ap)
    
    # Find references that aren't defined
    undefined = all_refs - defined
    # Sort and produce list
    issues = []
    for ap in sorted(undefined):
        srcs = references[ap][:3]  # first 3
        issues.append((ap, [str(s.relative_to(SKILL_DIR)) for s in srcs]))
    return issues, defined, all_refs


def check_sc_references(md_files):
    """Check SC-01~SC-05 references."""
    referenced = defaultdict(list)
    for md in md_files:
        try:
            content = md.read_text(encoding="utf-8")
        except Exception:
            continue
        for m in re.finditer(r'SC-0[1-9]', content):
            referenced[m.group(0)].append(md)
    return referenced


def main():
    md_files = sorted(SKILL_DIR.rglob("*.md"))
    md_files = [f for f in md_files if not any(p.startswith('.') for p in f.parts)]

    print(f"Scanning {len(md_files)} files...\n")

    # Check 1: fence pairing
    print("=" * 70)
    print("  CHECK 1 · Fenced code block pairing")
    print("=" * 70)
    fence_issues = check_fenced_code_blocks(md_files)
    if fence_issues:
        for f, msg in fence_issues:
            print(f"  ⚠️  {f.relative_to(SKILL_DIR)}: {msg}")
    else:
        print("  ✅ All ``` blocks paired correctly")
    print()

    # Check 2: heading jumps
    print("=" * 70)
    print("  CHECK 2 · Heading level jumps (allowed if intentional)")
    print("=" * 70)
    heading_issues = check_heading_jumps(md_files)
    if heading_issues:
        for f, msg in heading_issues[:30]:
            print(f"  ⚠️  {f.relative_to(SKILL_DIR)}: {msg}")
        if len(heading_issues) > 30:
            print(f"  ... and {len(heading_issues) - 30} more")
    else:
        print("  ✅ No heading jumps")
    print()

    # Check 3: AP references
    print("=" * 70)
    print("  CHECK 3 · AP-XX references vs defined")
    print("=" * 70)
    ap_issues, defined, all_refs = check_ap_references(md_files)
    print(f"  Defined APs in shared/anti-patterns.md: {len(defined)}")
    print(f"  Total unique AP references across files: {len(all_refs)}")
    print(f"  Undefined references: {len(ap_issues)}")
    if ap_issues:
        for ap, srcs in ap_issues:
            print(f"  ⚠️  {ap} — referenced in: {', '.join(srcs)}")
    else:
        print("  ✅ All AP references resolve to defined entries")
    print()

    # Check 4: SC references
    print("=" * 70)
    print("  CHECK 4 · SC-01~05 references")
    print("=" * 70)
    sc_refs = check_sc_references(md_files)
    for sc in sorted(sc_refs.keys()):
        print(f"  {sc}: referenced in {len(sc_refs[sc])} files")
    print()


if __name__ == "__main__":
    main()

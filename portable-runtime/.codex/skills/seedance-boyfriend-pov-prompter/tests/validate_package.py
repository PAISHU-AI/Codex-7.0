from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]

required = [
    "SKILL.md",
    "README.md",
    "VERSION",
    "CHANGELOG.md",
    "references/prompt-architecture.md",
    "references/character-reference-rules.md",
    "references/pov-camera-rules.md",
    "references/dialogue-rules.md",
    "references/scene-generation-rules.md",
    "references/interaction-library.md",
    "references/quality-constraints.md",
    "templates/seedance-prompt-template.md",
    "templates/single-scene-template.md",
    "templates/multi-scene-template.md",
    "tests/acceptance-checklist.md",
    "tests/test-cases.md",
]

errors = []
for rel in required:
    if not (ROOT / rel).is_file():
        errors.append(f"missing: {rel}")

skill = (ROOT / "SKILL.md").read_text(encoding="utf-8") if (ROOT / "SKILL.md").exists() else ""
fm = re.match(r"^---\n(.*?)\n---\n", skill, flags=re.S)
if not fm:
    errors.append("SKILL.md missing YAML frontmatter")
else:
    frontmatter = fm.group(1)
    name = re.search(r"^name:\s*(.+)$", frontmatter, flags=re.M)
    desc = re.search(r"^description:\s*(.+)$", frontmatter, flags=re.M)
    if not name:
        errors.append("frontmatter missing name")
    elif not re.fullmatch(r"[a-z0-9-]+", name.group(1).strip()):
        errors.append("name must use lowercase letters, digits, hyphens")
    if not desc:
        errors.append("frontmatter missing description")
    elif not desc.group(1).strip().startswith("Use when"):
        errors.append("description must start with 'Use when'")
    if len(frontmatter) > 1024:
        errors.append("frontmatter exceeds 1024 characters")

for ref in re.findall(r"`((?:references|templates|tests)/[^`]+)`", skill):
    if not (ROOT / ref).exists():
        errors.append(f"broken referenced path: {ref}")

version = (ROOT / "VERSION").read_text(encoding="utf-8").strip() if (ROOT / "VERSION").exists() else ""
if not re.fullmatch(r"\d+\.\d+\.\d+", version):
    errors.append("VERSION is not semantic x.y.z")

if errors:
    print("PACKAGE VALIDATION FAILED")
    for err in errors:
        print("-", err)
    sys.exit(1)

print("PACKAGE VALIDATION PASSED")
print(f"root={ROOT}")
print(f"required_files={len(required)}")
print(f"version={version}")

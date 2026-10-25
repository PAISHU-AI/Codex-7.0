from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
scan = [ROOT / "SKILL.md"] + list((ROOT / "templates").glob("*.md"))
forbidden_fixed_story = ["餐厅约会", "电梯相处", "夜晚客厅"]
errors = []

for path in scan:
    text = path.read_text(encoding="utf-8")
    for term in forbidden_fixed_story:
        if term in text:
            errors.append(f"fixed sample-story dependency in {path.relative_to(ROOT)}: {term}")

skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
required_invariants = [
    "IDENTITY_LOCK",
    "trigger → perceive → react",
    "Final timeline exactly matches requested duration",
]
for phrase in required_invariants:
    if phrase not in skill:
        errors.append(f"missing invariant marker: {phrase}")

if errors:
    print("BEHAVIOR AUDIT FAILED")
    for e in errors:
        print("-", e)
    sys.exit(1)

print("BEHAVIOR AUDIT PASSED")
print(f"files_scanned={len(scan)}")
print("fixed_sample_story_dependency=none")

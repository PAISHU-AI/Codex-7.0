# How to Build Scripts · Python-Utility Compilation Spec

> **Role**: Recipe for compiling Python utilities in `scripts/`. These are the **machine-executable** counterpart to `tools/`. Where tools/ is human-readable Markdown for users, scripts/ is `.py` for automation / CI / quality gates.
>
> **Read order**: On-demand · loaded when E03 produces scripts/.

---

## §1 · The Scripts Layer Philosophy

```
scripts/ = MACHINE-EXECUTABLE QUALITY AUTOMATION

  Python 3.10+ baseline (uses match/case, type hints)
  ZERO third-party dependencies (stdlib only)
  ZERO external services / network calls
  Runs offline, deterministic, repeatable
  Outputs structured reports (text + exit codes)
  Used by: developers, CI pipelines, packaging script
```

The zero-dependency rule is **non-negotiable**. A skill-forge consumer must be able to `python3 scripts/self_audit.py` without `pip install` of anything.

---

## §2 · The Standard scripts/ Set

```
scripts/
├── README.md                     ← Entry: explains all scripts + usage
├── self_audit.py                  ← Per-Skill static audit (called by E04 + E05)
├── package_skill.py               ← ZIP + .skill packaging with L1/L2/L3 defense
└── calculate_sqs_score.py         ← SQS 10-dim scoring (D10 placeholder for E10)
```

Additional scripts may exist per Skill needs. The four above form the baseline.

---

## §3 · Script File Structure

Every `.py` script in `scripts/` MUST follow:

```python
#!/usr/bin/env python3
"""
<Script Name> · <One-Line Purpose>

Usage:
  python3 scripts/<script>.py [--option value]

Purpose:
  <2-3 sentence description>

Inputs:
  - <stdin / file / arg>

Outputs:
  - <stdout report / exit code / written file>

Exit codes:
  0 = success / all checks passed
  1 = validation failure (intended use case)
  2 = script error (bug, not a user-facing failure)

Dependencies:
  Standard library only. Python 3.10+.

Author: <UserName>
License: Copyright (c) 2026 <UserName>. All rights reserved.
"""
from __future__ import annotations
import argparse
import sys
from pathlib import Path
# ... only stdlib imports

# === Configuration constants ===
SOME_CONSTANT = ...

# === Core functions ===
def main_check_function(...): ...

# === Main entry point ===
def main() -> int:
    parser = argparse.ArgumentParser(...)
    # ...
    args = parser.parse_args()

    # Run checks
    # Output report
    # Return exit code

    return 0  # or 1 for failure

if __name__ == "__main__":
    sys.exit(main())
```

---

## §4 · The Three Required Scripts

### `self_audit.py` (called by E04 Gate 1 / E05 Pass 1)

Responsibilities:
- AP-34 byte-magic + suffix check (if a packaged file is provided)
- AP-35 doc-implementation reconciliation (promise-word scan)
- AP-36 description length verification
- AP-49 register drift / pollution-word scan
- Relative-path reference validation (broken links?)
- SKILL.md body line count vs hard limits

Output: structured report (pass count / fail count / per-check details) + exit code.

### `package_skill.py` (called by E04 Gate 4)

Responsibilities:
- Verify L1: self_audit passes
- Verify L2: V1-V8 (frontmatter / structure / required files / etc.)
- Execute packaging: walk Skill dir, exclude evals/, create ZIP
- Verify L3: ZIP magic (PK\x03\x04) on output
- Apply filename rule: `{name}.skill` default; `--include-version` flag for `{name}-{version}.skill`

Output: created `.skill` file + report of L1/L2/L3 verification.

### `calculate_sqs_score.py` (called by E04 + E05)

Responsibilities:
- Compute D1-D9 dimensions mechanically (script-driven)
- D10 placeholder (5/10 default; live E10 court provides real D10)
- Aggregate total / 100
- Emit verdict tier (Excellent 91-100 / Pass 81-90 / Block <81 / Rebuild if 3+ red cards from E10)

Output: per-dimension scores + total + tier verdict.

---

## §5 · The Hard Verification Pattern

Critical safety checks MUST be encoded as **byte-level assertions**, not Markdown-only:

```python
# Example: AP-34 ZIP magic verification
def verify_zip_magic(skill_path: Path) -> bool:
    """Verify the first 4 bytes are PK\\x03\\x04 (ZIP magic)."""
    with open(skill_path, 'rb') as f:
        magic = f.read(4)
    return magic == b'PK\x03\x04'

# Example: filename suffix check
def verify_skill_suffix(skill_path: Path) -> bool:
    """Verify file ends with .skill"""
    return skill_path.suffix == '.skill'

# Both must pass for AP-34 to be cleared
def is_valid_skill_package(path: Path) -> bool:
    return verify_zip_magic(path) and verify_skill_suffix(path)
```

A Markdown statement of the rule is documentation; a Python assertion is enforcement. Both must exist; the script is what makes the rule unbreakable.

---

## §6 · Output Format Conventions

Scripts emit human-readable text by default, structured (JSON) on `--json` flag:

```
Default (human):
  ✅ [P0] Name compliant: skill-forge (11 chars)
  ✅ [P0] Description length: 994 / 1024 chars (margin: 30)
  ❌ [P1] Master too long: 510 / 500 lines (AP-15)
  ------------------------------------------------------------
  Passed: 6 / Failed: 1
  ❌ Audit failed: 1 issue requires fix

Structured (--json):
  {
    "checks": [
      { "id": "name_compliance", "severity": "P0", "passed": true, "detail": "..." },
      ...
    ],
    "summary": { "passed": 6, "failed": 1, "verdict": "failed" }
  }
```

Human-readable is default because most invocations are interactive. JSON mode for CI consumption.

---

## §7 · The README.md in scripts/

`scripts/README.md` must include:

```markdown
# scripts/ — Python Utilities

> Python 3.10+ · Zero third-party dependencies · Offline-only

## Scripts in this directory

### `self_audit.py`
**Purpose**: [...]
**Usage**: `python3 scripts/self_audit.py --skill-dir .`
**Exit codes**: [...]
**When to run**: Before packaging; in CI for every PR

### `package_skill.py`
[same pattern]

### `calculate_sqs_score.py`
[same pattern]

## Running All Scripts

\`\`\`bash
# Quality gate (typical sequence)
python3 scripts/self_audit.py --skill-dir .
python3 scripts/calculate_sqs_score.py --skill-dir .
python3 scripts/package_skill.py --skill-dir . --output ./dist
\`\`\`

[Version + License + Next-Read]
```

---

## §8 · Length Guidelines

| Script type | Target lines |
|-------------|--------------|
| Audit / scanner scripts | 200-400 |
| Packaging script | 200-350 |
| Scoring script | 150-280 |
| README.md (in scripts/) | 80-130 |

Python files can be longer than Markdown because code density differs. The discipline: every function ≤ 50 lines; every file ≤ 400 lines.

---

## §9 · Common Failures

| Failure | Fix |
|---------|-----|
| Script imports a third-party package | Refactor to stdlib only OR remove the feature |
| Script makes a network call | Move to a separate optional online-tool (not in scripts/) |
| Script lacks exit-code discipline | Add structured exit codes; CI depends on them |
| Script's Markdown rule lacks Python assertion | Add the assertion; documentation alone is not enforcement |
| README missing — only docstrings | Add scripts/README.md per §7 |

---

## §10 · Self-Check Before Handoff

```
☐ Python 3.10+ syntax (type hints / match-case allowed)
☐ Zero third-party imports
☐ No network calls
☐ Structured exit codes (0 / 1 / 2)
☐ Docstring header with usage / inputs / outputs
☐ Human-readable + JSON output modes
☐ Critical rules encoded as byte-level / structural assertions, not just print() messages
☐ scripts/README.md present, lists all scripts
☐ Functions ≤ 50 lines each
☐ File ≤ 400 lines
```

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/how-to-build-scripts　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Building checklists alongside scripts | → `compilers/how-to-build-checklists.md` |
| Need ZIP magic verification details | → `shared/packaging-protocol.md` §0 |
| Building user-facing tool instead | → `compilers/how-to-build-tools.md` |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

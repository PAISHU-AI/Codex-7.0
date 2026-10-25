# scripts/ — Python Utilities

> Python 3.10+ · Zero third-party dependencies · Offline-only · Deterministic

---

## §1 · Scripts in This Directory

### `self_audit.py`

**Purpose**: Per-Skill static audit. Catches AP-34/35/36/49 + structural defects.

**Usage**:
```bash
python3 scripts/self_audit.py --skill-dir .
python3 scripts/self_audit.py --skill-dir . --json
```

**Exit codes**:
- 0 = all checks passed
- 1 = ≥ 1 check failed (intended; CI should fail)
- 2 = script error (bug)

**Called by**: E04 Gate 1, E05 Pass 1, [`../checklists/m4-audit-checklist.md`](../checklists/m4-audit-checklist.md) Phase 1

---

### `package_skill.py`

**Purpose**: Build the `.skill` deliverable. L1/L2/L3 defense per `packaging-protocol.md` §0.

**Usage**:
```bash
python3 scripts/package_skill.py --skill-dir . --output ./dist
python3 scripts/package_skill.py --skill-dir . --output ./dist --include-version
```

**Exit codes**:
- 0 = `.skill` created and L1/L2/L3 verified
- 1 = a verification failed (intended)
- 2 = script error (bug)

**Called by**: E04 Gate 4

---

### `calculate_sqs_score.py`

**Purpose**: Compute SQS D1-D9 mechanically. D10 is a placeholder (5/10) — live E10 court provides actual.

**Usage**:
```bash
python3 scripts/calculate_sqs_score.py --skill-dir .
python3 scripts/calculate_sqs_score.py --skill-dir . --json
```

**Exit codes**:
- 0 = scoring completed (regardless of verdict)
- 2 = script error

**Called by**: E04, E05 audit, [`../checklists/m4-audit-checklist.md`](../checklists/m4-audit-checklist.md) Phase 1

---

### Supplementary Audit Tools (post-v1.0 additions)

The following three scripts were added during skill-forge's own audit cycles. They are NOT called by any engine in the core pipeline (`self_audit.py` already covers required checks). They exist for **maintainers and advanced users** who want deeper static-analysis of any Skill, not just skill-forge itself. All three accept the current working directory as the Skill root — run them from inside a Skill directory.

#### `audit_next_read.py`

**Purpose**: Audit the 📍 Next-Read footers across every `.md` file in a Skill. Detects:
- Missing footers (files that should have one but don't)
- Broken target paths (Next-Read points to a file that doesn't exist)
- Anchor fragments to non-existent headings

**Usage**:
```bash
cd /path/to/your/Skill
python3 /path/to/skill-forge/scripts/audit_next_read.py
```

**Exit codes**: 0 = all links resolve · 1 = ≥ 1 broken link found

**Use when**: Building a new Skill with > 20 files; M4 Diagnose deep-pass; post-rename refactoring.

#### `deep_content_audit.py`

**Purpose**: Cross-file content integrity. Detects:
- Unpaired triple-backtick code fences
- Heading-level jumps (e.g., H1 → H3 skipping H2)
- `AP-XX` references that don't resolve to a defined anti-pattern
- `SC-XX` reference distribution across files

**Usage**:
```bash
cd /path/to/your/Skill
python3 /path/to/skill-forge/scripts/deep_content_audit.py
```

**Exit codes**: 0 = no integrity issues · 1 = issues found

**Use when**: After bulk edits; M4 Diagnose deep-pass; before a major version bump.

#### `structural_audit.py`

**Purpose**: Structural assertions about the Skill's directory layout:
- Each `engines/eXX-*.md` has the 6 standard sections (Position / Responsibilities / I-O Contract / Anti-Patterns Bound / Failure Modes / Handoff). **Note**: Audit-engine exception applies (see `templates/architectural-skill-base/engine-skeleton.md`); E10-style audit engines correctly fail this strict scan.
- Each `examples/case-*/` has 5 stages + README + deliverables
- `schemas/`, `compilers/`, `workflows/`, `templates/` directories contain expected file counts

**Usage**:
```bash
cd /path/to/your/Skill
python3 /path/to/skill-forge/scripts/structural_audit.py
```

**Exit codes**: 0 = no errors emitted · 1 = errors emitted (warnings don't fail)

**Use when**: First-time Skill scaffolding; before delivery; verifying L1 court's structural assumptions hold.

**Note on these three tools**: They are stricter than `self_audit.py` and may emit warnings even on well-formed Skills (e.g., audit-engine structures, intentional R3 archives without Next-Read). Treat warnings as advisory, not blocking.

---

## §2 · Running All Scripts (Typical Quality Gate Sequence)

```bash
# Sequence for pre-delivery quality gate:
python3 scripts/self_audit.py --skill-dir .          # Must pass first
python3 scripts/calculate_sqs_score.py --skill-dir . # Static D1-D9
# (Run E10 court here for D10 — not automated)
python3 scripts/package_skill.py --skill-dir . --output ./dist
```

If any script returns non-zero exit code → halt; investigate; fix; rerun.

### Optional · Deep Audit Sequence (for thorough static analysis)

When you want a more rigorous static check beyond the core gate (e.g., before a major release, after large refactors, during M4 Diagnose deep-pass), run the supplementary tools after the core sequence:

```bash
# Deep audit sequence (additive — run AFTER the core sequence above)
cd /path/to/your/Skill
python3 /path/to/skill-forge/scripts/audit_next_read.py     # link integrity
python3 /path/to/skill-forge/scripts/deep_content_audit.py  # fence / heading / AP refs
python3 /path/to/skill-forge/scripts/structural_audit.py    # directory shape
```

These tools may flag advisory warnings (especially `structural_audit.py` on audit-engine structures and R3 archives) — these are NOT delivery blockers. Use judgment.

---

## §3 · Hard Constraints

These cannot change without breaking the quality-gate contract:

- **Python 3.10+** (uses `match`/`case`, type hints)
- **Zero third-party imports** — stdlib only
- **No network calls** — fully offline
- **Deterministic** — same input → same output, every time
- **Structured exit codes** — CI depends on these
- **Functions ≤ 50 lines, files ≤ 400 lines** — per `how-to-build-scripts.md` §10

---

## §4 · The `evals/` Exclusion

`scripts/package_skill.py` excludes `evals/` from the produced `.skill`:

```python
PACKAGE_EXCLUDE_PATHS = {
    'evals',           # dev-time eval assets
    '.git',
    '.github',
    '__pycache__',
    '.DS_Store',
    'node_modules',
    'dist',            # avoid recursive packaging
}
```

This is enforced byte-level: even if a developer accidentally includes `evals/` paths via the CLI, the exclusion filter blocks them.

---

## §5 · Schema References

Scripts emit reports conforming to:
- [`../schemas/sqs-output.schema.md`](../schemas/sqs-output.schema.md) → `calculate_sqs_score.py` output
- [`../schemas/skill-frontmatter.schema.md`](../schemas/skill-frontmatter.schema.md) → validated by `self_audit.py`
- [`../schemas/l1-court-report.schema.md`](../schemas/l1-court-report.schema.md) → referenced by `package_skill.py` for L1 attachment

---

## §6 · Updating Scripts

When updating any script in this directory:
1. Run all scripts against `skill-forge` itself first (dogfood)
2. Verify all 3 produce exit code 0 on the unchanged baseline
3. Make the change
4. Re-run; ensure baseline still passes
5. Add a test case to `../evals/` if behavioral change is non-trivial
6. Update `CHANGELOG.md` with `type: modified, target: "scripts/..."`

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：脚本层 · scripts/README　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Detailed spec for Python scripts | → [`../compilers/how-to-build-scripts.md`](../compilers/how-to-build-scripts.md) |
| Packaging protocol (L1/L2/L3 details) | → [`../shared/packaging-protocol.md`](../shared/packaging-protocol.md) |
| SQS scoring rubric details | → [`../schemas/sqs-output.schema.md`](../schemas/sqs-output.schema.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

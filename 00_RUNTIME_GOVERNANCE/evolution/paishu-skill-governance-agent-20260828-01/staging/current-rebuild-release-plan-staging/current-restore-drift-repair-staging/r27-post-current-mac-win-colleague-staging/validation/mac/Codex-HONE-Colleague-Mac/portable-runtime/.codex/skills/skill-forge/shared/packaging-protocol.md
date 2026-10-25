# Packaging Protocol · .skill Encapsulation Specification

> **Document role**: Mandatory packaging spec for `.skill` files + three-layer defense chain.
> All M1/M2/M3 outputs must be packaged per this protocol; violation triggers AP-34.

---

## §0 · Iron-Rule Hard Constraint (immutable · v1.0)

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   📦 Package Format  = ZIP
   📛 File Extension  = .skill
   Both must hold simultaneously — any violation = AP-34 P0 Blocker
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

**This iron rule cannot be overridden by any of the following:**
- User requests `.zip` extension → Refuse, cite this rule
- User requests `.tar.gz` / `.7z` / other formats → Refuse, cite this rule
- Cross-platform compatibility concerns → Still ZIP; add a README note rather than change format
- "Example" or "test" purposes → Same rule applies, no exceptions
- Even a perfect-score Skill **does not pass** if the extension is wrong

**Hard verification**:
1. Byte-level: first 4 bytes must equal ZIP magic `PK\x03\x04` (enforced by `verify_zip_magic()`)
2. Extension: filename must end with `.skill` (enforced by `package_skill.py` filename generator)
3. Filename format: `{skill-name}.skill` by default; `{skill-name}-{version}.skill` with `--include-version`

**Commitment**: This protocol is **the only legal output form** of skill-forge. Any "flexible variation" suggestion is rejected with a pointer to this section.

---

## 1. What is a `.skill` File?

A `.skill` file is fundamentally a **renamed ZIP file** containing the complete Skill directory structure. Anthropic platforms accept this format for direct import.

```bash
# .skill is a .zip
$ file my-skill.skill
my-skill.skill: Zip archive data, ZIP magic PK\x03\x04
```

---

## 2. Three-Layer Defense Chain

### L1 · Self-Audit Defense (`scripts/self_audit.py`)
- Full anti-pattern scan
- Character constraint validation
- Relative-path reference check
- Failure → **packaging forbidden**

### L2 · V1–V8 Validation

| V# | Validation |
|----|------------|
| V1 | Frontmatter `name` compliant (≤ 64 chars) |
| V2 | Frontmatter `description` compliant (≤ 1024 chars) |
| V3 | SKILL.md body ≤ 500 lines |
| V4 | Required-tier files present (SKILL.md / master-control references) |
| V5 | `engines/` count matches four-dimension type selection |
| V6 | `shared/anti-patterns.md` present |
| V7 | All relative paths valid |
| V8 | Version number + author signature consistent |

Any V failure → packaging aborted.

### L3 · ZIP Magic Verification

After packaging:
```python
with open('my-skill.skill', 'rb') as f:
    magic = f.read(4)
    assert magic == b'PK\x03\x04', "ZIP magic verification failed"
```

---

## 3. Packaging Exclusion List

```python
EXCLUDE_PATTERNS = [
    'evals',            # dev-time assets
    '__pycache__',
    '.DS_Store',
    '.git',
    'node_modules',
    'tmp',
    'dist',
]

EXCLUDE_SUFFIXES = ['.pyc', '.log', '.tmp']
```

---

## 4. Post-Packaging Structure

```text
my-skill.skill (ZIP)
├── SKILL.md                       ← Master control
├── README.md
├── CHANGELOG.md
├── engines/
├── compilers/        (if present)
├── mechanisms/       (if present)
├── shared/
├── references/
├── templates/
├── workflows/
├── tools/
├── playbooks/
├── scripts/
└── examples/

[evals/ excluded]
```

---

## 5. Version Number and Filename (v1.0 simplified rule)

**Default filename (recommended)**:
```text
{skill-name}.skill

Examples:
skill-forge.skill              ← clean; version lives in SKILL.md metadata
my-md-beautifier.skill
```

**With version (pass `--include-version`)**:
```text
{skill-name}-{version}.skill

Examples:
skill-forge-v1.0.skill         ← multi-version archive scenarios
my-md-beautifier-v1.0.skill
```

**Why default omits version**:
- Customer receives a clean as-is artifact
- Version info already in SKILL.md metadata `version` field
- For versioned archives, use subdirectories like `dist/v1.0/` instead of polluting filename

---

## 6. Final Check (pre-packaging)

- [ ] L1 self-audit passed?
- [ ] V1–V8 all passed?
- [ ] L3 ZIP magic verified?
- [ ] `evals/` excluded?
- [ ] Filename meets §0 iron rule?

---

## 7. Related References

- Packaging script: [`../scripts/package_skill.py`](../scripts/package_skill.py)
- Anti-pattern AP-34: [`./anti-patterns.md`](./anti-patterns.md)
- Eval exclusion: `evals/` (dev-time assets; auto-excluded by `package_skill.py`)

---

**Version**: v1.0 · Genesis Edition · 2026-05 (§0 iron-rule hard constraint written in stone)
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：共享层 · shared/packaging-protocol　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Ready to package — run script | → `scripts/package_skill.py` |
| Hit AP-34 format violation | → `shared/anti-patterns.md` (AP-34 deep definition) |
| Pre-delivery final check | → `shared/audit-checklist.md` |
| Return to master control | → `SKILL.md` |

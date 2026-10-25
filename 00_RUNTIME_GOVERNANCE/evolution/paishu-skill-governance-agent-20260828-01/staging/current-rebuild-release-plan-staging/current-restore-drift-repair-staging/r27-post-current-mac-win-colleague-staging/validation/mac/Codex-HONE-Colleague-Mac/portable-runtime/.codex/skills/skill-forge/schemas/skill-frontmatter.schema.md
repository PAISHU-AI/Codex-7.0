# Schema · skill-frontmatter

> **Purpose**: Defines the structured shape of every `SKILL.md` frontmatter YAML block.
> **Consumers**: `scripts/self_audit.py` (validates), every `SKILL.md` (must conform), `compilers/how-to-compile-SKILL-md.md` §2 (references).
> **Authoritative source**: this file.
> **Schema version**: 1.0

---

## §1 · Schema Definition

```yaml
# === REQUIRED FIELDS ===

name:
  type: string
  constraint: ≤ 64 characters
  pattern: lowercase alphanumeric and hyphens only (^[a-z0-9-]+$)
  example: "skill-forge"
  validation: scripts/self_audit.py [P0]

description:
  type: multi-line string (YAML literal block scalar `>-` recommended)
  constraint: ≤ 1024 characters when whitespace is collapsed
  required_content:
    - One-sentence value proposition (opening)
    - Critical anti-pattern codes the Skill defends against (AP-XX/YY/ZZ)
    - Iron-rule guardrails (if any)
    - Triggers list (closing, comma-separated)
  ap_binding: AP-36 (P0 if > 1024)
  validation: scripts/self_audit.py [P0]

# === OPTIONAL FIELDS (under metadata) ===

metadata:
  type: object
  optional: true

  fields:
    version:
      type: string
      pattern: "vX.Y · Edition · YYYY-MM"
      example: "v1.0 · Genesis Edition · 2026-05"

    author:
      type: string
      example: "<UserName>"

    compatibility:
      type: string
      description: Platforms the Skill targets
      example: "Cross-platform (Claude Code / Claude.ai / API / Copilot / Codex / Gemini CLI / Cursor)"

    upstream_compliance:
      type: string
      description: External specs this Skill aligns with
      example: "Anthropic Skills Spec 2026-04 · agentskills.io"

    last_audit_at:
      type: ISO 8601 date string (YYYY-MM-DD)
      description: Last full quality audit timestamp
      example: "2026-05-17"
      d8_binding: SQS D8 timestamp-freshness derivative

    lineage:
      type: string
      optional: true
      description: If this Skill was reborn from another, document the heritage
      example: "Reborn from skill-builder-agent v2.6.1.4 (Chinese sibling, retained as cross-cultural archive)"
```

---

## §2 · Field Definitions

### `name`

The Skill's filesystem-safe identifier. Used by Anthropic platforms to match Skill triggers.

- MUST be lowercase
- MUST use hyphens (not underscores or spaces)
- MUST be ≤ 64 characters
- SHOULD be short and descriptive (target 8-20 chars)

### `description`

The most consequential field in any Skill. Determines whether the platform invokes this Skill on a given user prompt.

- Hard limit: 1024 characters (Anthropic-mandated, AP-36 P0)
- Target: ≤ 1020 characters (gives 4-char safety margin)
- Structure (recommended):
  1. One-line value proposition opening
  2. Defense mechanisms (AP codes)
  3. Iron-rule constraints (if applicable)
  4. Core pipeline + mode list
  5. Triggers list (use `/` for alternatives, AP codes for AP groups)

### `metadata.version`

Format: `vX.Y · Edition · YYYY-MM`

Each part:
- `vX.Y` — semantic version (major.minor)
- `Edition` — release line (e.g., "Genesis Edition", "Pro Architecture Edition")
- `YYYY-MM` — release year-month

### `metadata.last_audit_at`

The last time a full quality audit was performed (SQS scored, L1 court convened).

Used by D8 (External Dogfooding) of SQS scoring to detect stale Skills. If `now - last_audit_at` > 6 months → D8 penalty applies (depreciation risk).

### `metadata.lineage`

Optional but recommended when a Skill is re-cast from a sibling. Preserves heritage transparency.

---

## §3 · Examples

### Valid Example

```yaml
---
name: skill-forge
description: >-
  Forge methodology into AI-executable architectural Skill assets — know-how becomes
  versioned, scorable, reusable. First Skill compiler with L1 Strategic Court
  (seven-seat leadership review) + iron-rule guardrails AP-34/51/55/56/58 blocking
  format violations, under-architecting, over-architecting, historical suppression,
  and pendulum overreaction. [...]
metadata:
  version: "v1.0 · Genesis Edition · 2026-05"
  author: <UserName>
  compatibility: "Cross-platform (Claude Code / Claude.ai / API / Copilot / Codex / Gemini CLI / Cursor)"
  upstream_compliance: "Anthropic Skills Spec 2026-04 · agentskills.io"
  last_audit_at: "2026-05-17"
  lineage: "Reborn from skill-builder-agent v2.6.1.4 (Chinese sibling, retained as cross-cultural archive)"
---
```

### Invalid Example

```yaml
---
name: Skill_Forge_v1            # FAILS: uppercase, underscore not allowed
description: >-
  A skill for building skills. # FAILS: vague, no APs, no triggers, way too short
metadata:
  version: 1.0                  # FAILS: type is string, not number
---
```

---

## §4 · Validation Rules

Validated by `scripts/self_audit.py`:

```python
# Pseudocode of the validation logic
def validate_frontmatter(content: str) -> list[Issue]:
    fm = parse_yaml_frontmatter(content)
    issues = []

    # name validation
    if not re.match(r'^[a-z0-9-]+$', fm['name']):
        issues.append(P0_Issue("name not lowercase-hyphenated"))
    if len(fm['name']) > 64:
        issues.append(P0_Issue("name > 64 chars"))

    # description validation
    desc_clean = re.sub(r'\s+', ' ', fm['description']).strip()
    if len(desc_clean) > 1024:
        issues.append(P0_Issue(f"description {len(desc_clean)} > 1024 (AP-36)"))

    # metadata optional but if present, types must match
    if 'metadata' in fm:
        if 'last_audit_at' in fm['metadata']:
            if not is_iso8601_date(fm['metadata']['last_audit_at']):
                issues.append(P1_Issue("last_audit_at not ISO 8601"))

    return issues
```

---

## §5 · Schema Versioning

| Version | Date | Change |
|---------|------|--------|
| 1.0 | 2026-05 | Initial Genesis Edition schema |

Future-version compatibility: if a Skill declares `metadata.version` with a different `Edition` than Genesis, validators should warn but not block — multi-edition coexistence is expected.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：协议层 · schemas/skill-frontmatter.schema　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Writing the full SKILL.md (not just frontmatter) | → [`../compilers/how-to-compile-SKILL-md.md`](../compilers/how-to-compile-SKILL-md.md) |
| Validating frontmatter | → [`../scripts/README.md`](../scripts/README.md) |
| AP-36 description-length deep | → [`../shared/anti-patterns.md`](../shared/anti-patterns.md) |
| Return to schemas index | → [`./INDEX.md`](./INDEX.md) |

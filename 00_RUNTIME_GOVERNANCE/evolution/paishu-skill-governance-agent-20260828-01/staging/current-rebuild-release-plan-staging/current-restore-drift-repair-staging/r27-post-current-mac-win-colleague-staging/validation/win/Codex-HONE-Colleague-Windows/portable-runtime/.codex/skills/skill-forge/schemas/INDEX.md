# Schemas Index

> Output-protocol definitions for skill-forge. Single source of truth for structured data shapes.

---

## §1 · Schemas Available

| Schema | Defines | Primary Consumers |
|--------|---------|-------------------|
| [`skill-frontmatter.schema.md`](./skill-frontmatter.schema.md) | SKILL.md YAML header | `scripts/self_audit.py`, every `SKILL.md` |
| [`sqs-output.schema.md`](./sqs-output.schema.md) | SQS scoring report | `scripts/calculate_sqs_score.py`, E05 CT-Scanner |
| [`l1-court-report.schema.md`](./l1-court-report.schema.md) | L1 Strategic Court output | E10 Strategic-Court, `templates/leadership-audit-report.md` |
| [`changelog-entry.schema.md`](./changelog-entry.schema.md) | CHANGELOG.md entry format | `CHANGELOG.md`, `scripts/self_audit.py` |
| [`case-study.schema.md`](./case-study.schema.md) | `examples/case-XX/` structure | `examples/*`, `compilers/how-to-build-examples.md` |

---

## §2 · Schema Authority

```
Schemas defined here are AUTHORITATIVE for their shapes.

If an engine or script implements a different shape:
  → the schema wins
  → the engine/script must update

If a schema appears to contradict SKILL.md:
  → SKILL.md wins (single source of truth)
  → the schema must update
```

---

## §3 · Schema Versioning

| Change type | Version bump | Compatibility |
|------------|--------------|---------------|
| Add optional field | patch (1.0 → 1.1) | backward-compatible |
| Add required field | minor (1.x → 2.0) | breaking |
| Change field type | minor (1.x → 2.0) | breaking |
| Rename field | minor (1.x → 2.0) | breaking |
| Remove field | minor (1.x → 2.0) | breaking |

All consumers (engines + scripts) must align within the same release. Mixed-version consumers = invalid skill-forge release.

---

## §4 · Cross-Reference Map

```
SKILL.md frontmatter         → governed by skill-frontmatter.schema
scripts/calculate_sqs_score  → emits sqs-output.schema
E10 Strategic-Court output   → governed by l1-court-report.schema
CHANGELOG.md entries          → governed by changelog-entry.schema
examples/case-XX/ structure   → governed by case-study.schema
```

Every script and every engine that produces structured output MUST reference its governing schema.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：协议层 · schemas/INDEX　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Writing a frontmatter | → [`skill-frontmatter.schema.md`](./skill-frontmatter.schema.md) |
| Implementing SQS scoring | → [`sqs-output.schema.md`](./sqs-output.schema.md) |
| Recording an L1 court verdict | → [`l1-court-report.schema.md`](./l1-court-report.schema.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

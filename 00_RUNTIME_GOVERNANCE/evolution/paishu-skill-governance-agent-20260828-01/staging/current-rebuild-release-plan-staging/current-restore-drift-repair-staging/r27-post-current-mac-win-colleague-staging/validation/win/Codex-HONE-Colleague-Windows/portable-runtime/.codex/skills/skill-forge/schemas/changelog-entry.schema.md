# Schema · changelog-entry

> **Purpose**: Defines the structured shape of each entry in `CHANGELOG.md`.
> **Consumers**: `CHANGELOG.md` (must conform), `scripts/self_audit.py` (validates AP-12 CHANGELOG-missing), `references/CHANGELOG-archive.md` (older entries).
> **Authoritative source**: this file.
> **Schema version**: 1.0

---

## §1 · Schema Definition

```yaml
changelog_entry:
  # === Identification ===
  version: string                     # "vX.Y · Edition · YYYY-MM"
  date: ISO 8601 date
  is_current: bool                    # true for the active version; false for archived

  # === Narrative Meta ===
  theme: string                       # 1-line summary of the version's primary focus
  trigger: string                     # What prompted this version (user feedback, audit, etc.)

  # === Changes ===
  changes:
    - type: "added" | "modified" | "removed" | "deprecated"
      target: string                  # file path or feature name
      detail: string                  # human-readable explanation

  # === Compliance Trace ===
  ap_compliance:
    p0_violated_in_release: bool      # MUST be false for any released version
    all_p0_resolved: bool             # MUST be true
    p1_warnings_logged: int           # Count of P1 warnings active in this release
    p2_suggestions_logged: int

  # === Optional: Meta-Lessons ===
  meta_lessons:                       # Optional reflection on the iteration
    - string

  # === Optional: Known Technical Debt ===
  known_tech_debt:                    # Carried forward to next versions
    - string

  # === Pointer ===
  archived_to: string                 # path to references/CHANGELOG-archive.md if archived
```

---

## §2 · Field Semantics

### `version`

MUST match the `metadata.version` field in `SKILL.md` frontmatter. The two sources MUST be consistent (AP-11 catches drift).

### `is_current`

- `true` → entry is in `CHANGELOG.md` (main file)
- `false` → entry has been archived to `references/CHANGELOG-archive.md`

The main `CHANGELOG.md` holds the current version + immediately previous version. Older entries archive to keep the main file readable.

### `theme`

A 1-line summary. Avoid generic phrases ("various fixes", "improvements"). Be specific:

| Bad | Good |
|-----|------|
| "Bug fixes" | "Fix AP-34 byte-magic verification edge case" |
| "Improvements" | "Compress Progressive Loading section from 19 lines to 5" |
| "Updates" | "Integrate PASTED neural-compiler philosophy into master control" |

### `trigger`

What prompted this version. Common triggers:
- User feedback (cite specific concern)
- External audit finding
- Internal self-audit
- Anthropic Spec update
- Cross-domain dogfooding result

### `changes`

Each change has type, target, and detail:

```yaml
changes:
  - type: added
    target: "checklists/"
    detail: "New independent directory introduced by PASTED philosophy. 5 files: INDEX, pre-production, delivery-final, m4-audit, ap-scan."

  - type: modified
    target: "SKILL.md §Progressive Loading"
    detail: "Compressed from 19-row table to 5-row Required-tier only; details moved to references/loading-router.md."

  - type: removed
    target: (none in this version)
    detail: null

  - type: deprecated
    target: "A0 / A1 single-file Skill paradigms"
    detail: "Genesis Edition produces A2/A3 only. AP-51 P0 blocker enforces."
```

### `meta_lessons`

Optional but recommended. Reflections that the next maintainer should know:

```yaml
meta_lessons:
  - "External user perspective catches more than internal audit — AP-58 was discovered through user challenge, not self-audit."
  - "Chain-based Next-Read disclosure beats master-index disclosure for token efficiency."
```

### `known_tech_debt`

Items not addressed in this version but flagged for future:

```yaml
known_tech_debt:
  - "Cross-domain dogfood (Carmack yellow card) — pending v2.0 case-06 expansion"
  - "register-glossary chapter-loading not yet enforced in E09 — relies on AI discipline"
```

---

## §3 · Versioning Rules

```
Patch (X.Y → X.Y+1):
  - Bug fixes
  - Minor wording clarifications
  - No new files / no breaking changes
  - Example: v1.0 → v1.0.1

Minor (X.Y → X.Y+1):
  - New optional features
  - New optional files
  - Backward-compatible API additions
  - Example: v1.0 → v1.1

Major (X.Y → X+1.0):
  - Breaking changes (schema versions bumped)
  - Removed features / deprecated paths
  - Required-tier file changes
  - Example: v1.0 → v2.0
```

---

## §4 · Examples

### Valid Example

```yaml
changelog_entry:
  version: "v1.0 · Genesis Edition · 2026-05"
  date: "2026-05-17"
  is_current: true
  theme: "Genesis Edition · re-cast from skill-builder-agent v2.6.1.4 into native English"
  trigger: "User instruction: re-cast as English-original architectural Skill compiler"

  changes:
    - type: added
      target: "SKILL.md / README.md / LICENSE (all root files)"
      detail: "Native English re-cast preserving all 58 anti-patterns, 10 engines, L1 court, SC-01~05."
    - type: added
      target: "checklists/"
      detail: "PASTED-introduced independent quality-gate directory (5 files)."
    - type: added
      target: "schemas/"
      detail: "PASTED-introduced independent output-protocol directory (6 files)."
    - type: modified
      target: "SKILL.md §Progressive Loading"
      detail: "Chained Next-Read disclosure replaces master-index disclosure."
    - type: deprecated
      target: "A0/A1 single-file Skill paradigms"
      detail: "AP-51 P0 enforcement; A0/A1 retained in shared/architecture-gallery.md as legacy reference only."

  ap_compliance:
    p0_violated_in_release: false
    all_p0_resolved: true
    p1_warnings_logged: 0
    p2_suggestions_logged: 0

  meta_lessons:
    - "PASTED philosophy and lineage engineering are complementary, not substitutive."
    - "Chained Next-Read scales better than master-table-of-contents for large Skills."

  known_tech_debt:
    - "Cross-domain dogfood pending (Carmack yellow)"

  archived_to: null   # current version
```

### Invalid Example

```yaml
changelog_entry:
  version: "1.0"                                  # FAILS: missing "Edition · YYYY-MM"
  theme: "Improvements"                            # FAILS: too generic
  changes:
    - type: "various"                              # FAILS: type must be {added, modified, removed, deprecated}
      target: ""                                   # FAILS: empty
      detail: "Stuff"                              # FAILS: not specific
  ap_compliance:
    p0_violated_in_release: true                   # FAILS: released version cannot have P0 violations
```

---

## §5 · Validation Rules

- `version` MUST match SKILL.md `metadata.version` (AP-11)
- `theme` MUST be specific (validators may reject "improvements" / "fixes" / "updates")
- Each `change.type` MUST be one of {added, modified, removed, deprecated}
- `ap_compliance.p0_violated_in_release` MUST be false
- `ap_compliance.all_p0_resolved` MUST be true
- If `is_current: true` → entry MUST be in main `CHANGELOG.md`
- If `is_current: false` → entry MUST be in `references/CHANGELOG-archive.md`

---

## §6 · Schema Versioning

| Version | Date | Change |
|---------|------|--------|
| 1.0 | 2026-05 | Initial Genesis Edition schema |

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：协议层 · changelog 条目 schema · schemas/changelog-entry.schema　|　回主控校准 → SKILL.md
> 契约回执：已定 changelog 条目结构 → 下一步写 CHANGELOG / 版本化 frontmatter

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 写 CHANGELOG.md 条目 | → `CHANGELOG.md` |
| 版本化 frontmatter | → [`skill-frontmatter.schema.md`](./skill-frontmatter.schema.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → [`./INDEX.md`](./INDEX.md) |

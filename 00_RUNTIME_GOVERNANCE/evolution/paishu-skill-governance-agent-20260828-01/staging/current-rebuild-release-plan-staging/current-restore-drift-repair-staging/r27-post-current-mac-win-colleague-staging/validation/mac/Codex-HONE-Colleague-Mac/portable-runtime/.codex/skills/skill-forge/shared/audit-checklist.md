# Audit Checklist · The Canonical 12-Item Final Check

> **Role**: The CANONICAL single source of truth for skill-forge's 12 Quality Iron Rules. All phase-specific checklists in `checklists/` are operational instantiations of this master list.
>
> **Read order**: On-demand · loaded by E04 Gates and E05 audit. Authoritative when conflicts arise.

---

## §1 · Authority Statement

```
This file = CANONICAL 12-item list.
  checklists/*.md         = OPERATIONAL instantiations (subsets + ordering)
  SKILL.md §Quality Iron Rules = AUTHORITATIVE reference (master)

If any phase-specific checklist appears to contradict this file → that
checklist is wrong, defer to here.

If this file appears to contradict SKILL.md → SKILL.md wins, update here.
```

---

## §2 · The 12 Items

### Item 1 · Required Tier Loading

```
Required tier 5 files MUST be loaded on every trigger:
  - references/knowledge-map.md
  - references/state-engineering-foundation.md
  - shared/anti-patterns.md
  - compilers/COMPILER-INDEX.md
  - engines/e10-strategic-court.md

Pass criterion: All 5 files visible in context at audit time.
```

### Item 2 · P0 Blocker Scan

```
All 25 P0 anti-patterns MUST be cleared.

Pass criterion: scripts/self_audit.py reports zero P0 violations
  AND semantic AP scan (AP-02/13/51/55/56/AP-TWR-01) reports clear.

Failure: BLOCK delivery; return to responsible engine.
```

### Item 3 · Zero-Compression

```
Expert-exclusive knowledge from E01 inventory MUST be preserved 100%.
Tokens may NOT be saved by dropping expert content.

Pass criterion: E01 raw-material inventory vs E03 output diff shows
  zero dropped expert items.
```

### Item 4 · Skeleton-First Discipline

```
All cross-references in produced files MUST resolve.
Pass 1-5 E03 protocol MUST have been followed.

Pass criterion: scripts/self_audit.py reports zero broken references.
```

### Item 5 · Architecture-with-Evidence

```
E02 paradigm selection MUST cite shared/architecture-gallery.md entry.

Pass criterion: paradigm_selection trace present, references gallery section.
Failure: AP-13.
```

### Item 6 · Copyright Signature

```
Every file MUST end with author + license footer.
Master LICENSE file MUST exist.

Pass criterion: regex check passes for every .md file.
```

### Item 7 · Field Validation

```
For M1/M3: at least 1 round of E07 stress + domain testing MUST execute,
OR explicit deferral with justification recorded.

Pass criterion: E07 test report attached OR deferral note attached.
```

### Item 8 · Safety

```
No malicious code, exploit scripts, or misleading intent in content.
No dangerous bare operations (rm/drop/delete without warning).

Pass criterion: scripts/self_audit.py safety scan reports clear.
Failure: AP-05.
```

### Item 9 · Promise-Implementation Reconciliation

```
scripts/self_audit.py MUST report zero unfulfilled promise words.
("TODO", "to-add", "next-stage", "coming-soon", etc.)

Pass criterion: promise-word count = 0.
Failure: AP-35.
```

### Item 10 · External Dogfooding

```
Differential against Anthropic Skills Spec 2026-04 MUST be documented.
Recorded in QUALITY-AUDIT.md or equivalent.

Pass criterion: spec-diff section present and dated.
```

### Item 11 · Anthropic Red Lines

```
- frontmatter.name        ≤ 64 chars, lowercase alphanumeric + hyphens
- frontmatter.description ≤ 1024 chars (target ≤ 1020 for margin)
- SKILL.md body            ≤ 500 lines (target ≤ 400)
- Global Skills char budget compliance

Pass criterion: scripts/self_audit.py reports all 4 limits cleared.
Failure: AP-36 (P0).
```

### Item 12 · L1 Strategic Court (M1/M3/M4/M7 only)

```
For modes requiring strategic review:
  - E10 Strategic Court convened
  - 7-seat questioning completed (each citing specific Skill content)
  - Card distribution recorded
  - ≥ 1 yellow card OR sharp critique preserved (AP-53 defense)
  - If red ≥ 3 → BLOCK regardless of D1-D9 scores

Pass criterion: L1 court report attached, AP-52/53/54/56 all clear.
```

---

## §3 · Item-to-Engine Mapping

| Item | Primary owning engine | Backup catcher |
|------|----------------------|----------------|
| 1 (Tier loading) | E04 Gate 1 | E05 |
| 2 (P0 scan) | E04 Gate 2 | E05 |
| 3 (Zero-compression) | E03 + E04 | E05 |
| 4 (Skeleton-first) | E03 | E04 Gate 3 |
| 5 (Architecture-with-evidence) | E02 | E04 Gate 1 |
| 6 (Copyright) | E03 + E09 | E04 Gate 3 |
| 7 (Field validation) | E07 | E04 Gate 3 |
| 8 (Safety) | E04 Gate 2 | scripts/self_audit |
| 9 (Promise-impl) | E04 Gate 2 | scripts/self_audit |
| 10 (Dogfooding) | E05 | E10 |
| 11 (Anthropic limits) | scripts/self_audit | E04 Gate 1 |
| 12 (L1 court) | E10 | E04 Gate 4 |

---

## §4 · Pass/Fail Verdict Logic

```
All 12 items PASS → eligible to ship
Any item 1, 2, 11, or 12 FAIL → BLOCK delivery (these are P0-tier)
Items 3-10 FAIL → REWORK required (P1-tier)
```

Items 1, 2, 11, 12 are the "delivery-blocking quartet" — they are non-negotiable.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：共享层 · shared/audit-checklist　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Operational checklist for delivery | → [`../checklists/delivery-final-check.md`](../checklists/delivery-final-check.md) |
| Detailed AP definitions | → [`./anti-patterns.md`](./anti-patterns.md) |
| Tier-loading details | → [`../references/loading-router.md`](../references/loading-router.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

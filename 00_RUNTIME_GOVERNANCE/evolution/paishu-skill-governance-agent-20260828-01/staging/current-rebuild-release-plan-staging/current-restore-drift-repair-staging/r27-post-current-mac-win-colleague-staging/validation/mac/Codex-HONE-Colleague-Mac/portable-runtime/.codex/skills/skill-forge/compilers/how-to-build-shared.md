# How to Build Shared · Internal Shared-Resources Compilation Spec

> **Role**: Recipe for compiling files in `shared/` — the internal, horizontal-support layer. Where `references/` is for understanding and `templates/` is for replicating, `shared/` is for **rules and protocols that multiple engines invoke**.
>
> **Read order**: On-demand · loaded when E03 produces shared/ files.

---

## §1 · What Belongs in shared/

```
shared/ contains internal, cross-engine resources:

  ✓ anti-patterns.md          (called by E04, E05, E09, every Final Check)
  ✓ architecture-gallery.md   (called by E02 type selection)
  ✓ audit-checklist.md         (called by E04 Gate 1, E05)
  ✓ delivery-protocols.md     (called by E04 Stage routing)
  ✓ packaging-protocol.md     (called by E04 Gate 4, packaging script)
  ✓ skill-depreciation.md     (called by D8 timestamp check)

  ✗ User-facing onboarding    → tools/ or playbooks/
  ✗ Conceptual explanation    → references/
  ✗ Replicable patterns        → templates/
  ✗ Single-engine logic        → that engine's file
```

The test: if 2+ engines need to invoke the same rule/protocol → shared/. If only one engine uses it → keep inside that engine's file.

---

## §2 · Shared File Type Patterns

Three common patterns for shared/ files:

### Pattern A · Rule Catalog (anti-patterns.md, audit-checklist.md)

```markdown
# {Catalog Name}

> Role + read order

## §1 · Categorization
[Tier / Category / Severity breakdown]

## §2 · Catalog Table
| ID | Name | Trigger | Detection | Resolution |

## §3 · Deep Definitions for Critical Items
[Detailed prose for the 3-5 most important entries]

## §4 · Cross-Reference Index
[How catalog entries map to engines / scripts]

[Version + License + Next-Read footer]
```

### Pattern B · Protocol Specification (packaging-protocol.md, delivery-protocols.md)

```markdown
# {Protocol Name}

> Role + iron-rule statement (if applicable)

## §0 · Iron-Rule Hard Constraint (if applicable, FIRST)
[Immutable hard constraint stated explicitly]

## §1-N · Protocol Layers / Tiers / Steps

## §M · Failure Modes & Recovery

## §M+1 · Final Check
[Pre-execution checklist]

[Version + License + Next-Read footer]
```

### Pattern C · Reference Gallery (architecture-gallery.md)

```markdown
# {Gallery Name}

> Role + use cases

## §1 · Gallery Index
[Quick-look table of all entries]

## §2-N · Per-Entry Sections
[Each entry: name / when-to-use / structure / example / variations]

## §M · Selection Decision Tree
[How to pick from the gallery]

[Version + License + Next-Read footer]
```

---

## §3 · Authority Principle for shared/

```
shared/ files declare rules; they DO NOT override SKILL.md.

If SKILL.md says X and shared/ says not-X → shared/ is wrong (AP-01 violation).
If shared/ says X and an engine says not-X → escalate to user; the engine likely
  forgot to load the shared/ file.
```

shared/ files frequently get *referenced* by SKILL.md, but they do not *outrank* SKILL.md.

---

## §4 · Length Guidelines

| Shared file type | Target lines |
|------------------|--------------|
| anti-patterns.md (the big rule catalog) | 150-220 |
| audit-checklist.md | 80-130 |
| architecture-gallery.md | 120-200 |
| packaging-protocol.md | 130-180 |
| delivery-protocols.md | 80-120 |
| skill-depreciation.md | 60-100 |
| Other shared files | 60-150 |

Anti-pattern catalog is the longest because it carries 61 entries; others should stay tight.

---

## §5 · Cross-Reference Density

shared/ files are **heavily cross-referenced**. Expected pattern:

```
Per shared/ file:
  ≥ 3 references TO it from engines or master
  ≥ 2 references FROM it to other shared/ files or compilers
  Failure to be referenced anywhere → file is dead weight; delete
```

The compiler-quality-gate Check 3 (cross-references) is especially strict for shared/.

---

## §6 · Common Failures in shared/ Files

| Failure | AP | Fix |
|---------|----|----|
| File written but not invoked anywhere | (no AP, but dead weight) | Either invoke from ≥ 2 engines or delete |
| Responsibility creep (anti-patterns becoming a glossary) | AP-02 (P1) | Split: anti-patterns stays; glossary → references/ |
| Conflict with SKILL.md statement | AP-01 (P0) | Defer to master; fix shared/ |
| Iron-rule section missing in protocol files | (no AP, but missing §0) | Add §0 Iron-Rule statement for protocol files |
| Catalog entries lack detection method | AP-09 (P1) | Every catalog entry needs "How to detect" column |

---

## §7 · Self-Check Before Handoff

```
☐ File fits one of the three patterns (Catalog / Protocol / Gallery)
☐ Cross-references TO this file from ≥ 2 engines/master
☐ Cross-references FROM this file resolve
☐ Iron-rule §0 present (for protocol files)
☐ Length within target range
☐ Authority does not override SKILL.md
☐ 📍 Next-Read · 下一步 v2 footer: 🧭 breadcrumb + 契约回执 + ≤4 trail (next-read-protocol.md; AP-59/62)
☐ Version + License footer
```

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/how-to-build-shared　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Building anti-patterns catalog | → `shared/anti-patterns.md` (reference example, 61 items) |
| Building packaging protocol | → `shared/packaging-protocol.md` (reference example) |
| Need to add shared/ resource — check authority | → `compilers/how-to-compile-SKILL-md.md` (master authority rules) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

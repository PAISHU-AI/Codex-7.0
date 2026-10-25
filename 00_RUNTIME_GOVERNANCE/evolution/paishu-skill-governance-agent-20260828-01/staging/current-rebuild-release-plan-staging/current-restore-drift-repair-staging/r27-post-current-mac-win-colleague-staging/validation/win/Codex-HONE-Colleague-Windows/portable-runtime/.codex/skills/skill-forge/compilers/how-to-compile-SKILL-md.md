# How to Compile SKILL.md · Master-Control Compilation Spec

> **Role**: The authoritative recipe for writing a Skill's master control file. Loaded by E03 Crystallizer during Stage 3a (Master Control Crystallization). Every architectural Skill's `SKILL.md` MUST conform to this spec.
>
> **Read order**: On-demand · loaded in M1 / M3 always, M2 if master control changes.

---

## §1 · The Authority Principle

```
SKILL.md is the Single Source of Truth.

If a submodule contradicts SKILL.md, SKILL.md wins.
If routing is unclear, SKILL.md wins.
If a rule conflicts across files, SKILL.md wins.

A Skill without an authoritative SKILL.md is not a Skill — it's a folder.
```

This is why SKILL.md is compiled FIRST in M1 (before any submodule), and re-compiled in M3 (before reconstruction proceeds).

---

## §2 · Hard Constraints (Anthropic-mandated red lines)

| Constraint | Limit | AP if violated |
|------------|-------|---------------|
| `frontmatter.name` | ≤ 64 chars, lowercase alphanumeric + hyphens | AP-Anthropic |
| `frontmatter.description` | ≤ 1024 chars (target ≤ 1020 for margin) | **AP-36 (P0)** |
| `SKILL.md` body | ≤ 500 lines (target ≤ 400 with buffer) | AP-15 (P1) |
| Total global Skills budget | ≤ 15000 chars (across all `description` fields) | (system-wide) |

These cannot be exceeded under any condition. AP-36 is checked at `scripts/self_audit.py` startup.

---

## §3 · The 18 Required Sections (in order)

A Genesis-Edition SKILL.md must contain these sections, in this order:

```
1.  Frontmatter (name / description / metadata)
2.  H1 title + Banner block (core equation + iron rule)
3.  Document Status declaration (SST authority + hard limits + license link)
4.  Three Beliefs (table form)
5.  Core Vision (table: problem / users / mission / values / positioning)
6.  Architecture Overview (directory tree)
7.  External Mode Gate (3 external modes → internal modes mapping)
8.  Progressive Loading Strategy (slim resident map: Required tier + Ignition Table)
9.  Eight-Mode Master Table (or equivalent if mode count differs)
10. Hard Routing Decision Tree (text-art or table form)
11. Stage-Engine Mapping (if PASTED 9-stage framework applies)
12. Ignition Table · 点火表 (mode → FIRST hop only; the rest is chained)
13. Compilation Principles (5 neural rules, abbreviated for non-skill-forge Skills)
14. Module Lookup Card (≤ 20 entries)
15. Delivery Protocol (Lite / Standard / Pro tiers)
16. Quality Iron Rules · Final Check (12 items minimum)
17. Meta-Layer Self-Audit Defense (if Skill has self-audit mechanisms)
18. Internal Reasoning Constraints (optional; recommended for production-grade Skills)
19. Version Info + Initialization
20. 📍 Next-Read Recommendations · 下一步 (v2 footer — breadcrumb + 回执 + 回锚)
```

**For lighter Skills (A2 minimal, 3-5 engines)**: sections 11, 13, 17, 18 may be omitted. Sections 1-10, 12, 14-16, 19-20 are MANDATORY. **Section 8 (slim map), Section 12 (Ignition Table), and Section 20 (v2 footer) are non-negotiable in every tier — they are the chained-self-navigation spine (`references/next-read-protocol.md`).**

---

## §4 · Section-by-Section Spec

### Section 1 · Frontmatter

```yaml
---
name: skill-name-here              # ≤ 64 chars
description: >-
  [Multi-line description ≤ 1024 chars]
metadata:
  version: "vX.Y · Edition · YYYY-MM"
  author: [Author name]
  compatibility: "[Platforms]"
  upstream_compliance: "[External specs]"
  last_audit_at: "YYYY-MM-DD"
  lineage: "[If reborn from another Skill]"
---
```

**description writing protocol**:
- Open with the **one-sentence value proposition** (what does this Skill do that nothing else does?)
- Include all critical anti-pattern codes the Skill defends against
- Include the iron-rule guardrails
- Close with the **triggers list** (creates / builds / writes / X skill, X-to-skill, ...)
- Use `/` to compress alternatives ("create/build/write skill" not "create skill, build skill, write skill")
- Use AP-XX codes ("AP-34/51/55/56/58") instead of spelling each AP

### Section 2 · Banner

ASCII-art block carrying the **single most important equation or rule** the Skill embodies. For skill-forge: the Skill Asset equation + ZIP/.skill iron rule.

Keep banner ≤ 12 lines. It's the cognitive priming, not a manifesto.

### Section 3 · Document Status

Single paragraph stating:
- This file is the Single Source of Truth (authority claim)
- The hard limit on body length
- License pointer

### Section 8 · Progressive Loading Strategy (CRITICAL — slim resident map)

**Gravity rule (v1.2)**: the master does NOT hold the full mode→file matrix. It holds a **slim, always-resident map** = the 🔴 Required tier list + the Ignition Table (Section 12). The full matrix is demoted to `references/loading-router.md` as an on-demand **应急全量目录**. After the master ignites, the model self-navigates via chained Next-Read footers (`references/next-read-protocol.md`).

```markdown
| Tier | Required Reading (loaded on every trigger) |
|------|--------------------------------------------|
| 🔴 Required (≤5) | [list ≤5 files — the smallest set that supports 80% of paths] |

> On-demand + Optional tiers: NOT preloaded. Walked via chained 📍 Next-Read · 下一步.
> First hop per mode → Section 12 Ignition Table. Full fallback matrix → `references/loading-router.md` (应急).
> Why chained: Converge First — read what you need, when you need it, next step always one line away.
```

This is the **chained-disclosure philosophy** (PASTED Neural Rule #4: Converge First) + the anti-amnesia "resident map" (piece ①).

### Section 12 · Ignition Table · 点火表 (replaces the old per-mode matrix)

**One row per mode. One file per row. The FIRST hop ONLY.** Everything after the first file is discovered by following that file's `下一步` footer. Keep it ≤ 1 screen (≤ ~12 rows); it lives in the resident map.

```markdown
## Ignition Table · 点火表

| Mode | First file (then follow 下一步) |
|------|--------------------------------|
| M1   | → `engines/e01-....md` |
| M4   | → `workflows/M4-....md` |
| ...  | ... |

> Full mode→file path (应急目录, on-demand only) → `references/loading-router.md`.
```

**Anti-pattern alert**: inlining the long per-mode matrix here = **AP-59 (P0)** (centralized routing shipped as mainline). The matrix belongs in `loading-router.md`, demoted, on-demand.

### Section 10 · Hard Routing Decision Tree

ASCII-tree or table. Each branch leads to exactly one mode. No ambiguous branches.

```text
Task received →
1. Existing Skill provided?
   ├─ Yes → "rebuild"? → M3
   │       "diagnose"? → M4
   │       ...
   └─ No  → ...
```

### Section 14 · Module Lookup Card

"I want to..." → "Consult..." quick-reference. **Maximum 20 entries.** If more needed, split into multiple lookup cards by domain.

### Section 16 · Quality Iron Rules · Final Check

Numbered list. Items 1-12 minimum. Each item:
- Pass criterion (binary or measurable)
- Pointer to relevant compiler / engine / AP

### Section 20 · 📍 Next-Read Recommendations · 下一步 (v2)

Always present. The master's footer is the one place where "回主控" means "you're already at the source — no further action." It still carries the v2 anatomy so the format is uniform skill-wide:

```markdown
## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：主控 SST · 起点 · SKILL.md　|　这里就是源头
> 契约回执：已点火 → 按 Ignition Table 选模式首跳，之后跟 下一步

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| {first hop for the most common mode} | → `engines/e01-....md` |
| {first hop for diagnose/audit}        | → `workflows/....md` |
| 拿不准要不要建这个 Skill                | → `playbooks/decide-or-not.md` |
```

**Rules** (full spec → `references/next-read-protocol.md`): ≤ 4 entries · breadcrumb 🧭 line mandatory · task-oriented phrasing · no dead links · no loops. Missing footer = **AP-59 (P0)**; breadcrumb-less footer = **AP-62 (P1)**.

---

## §5 · The Compilation Order Inside SKILL.md

Even within SKILL.md, sections are written in a specific order during E03:

```
Pass 1: Frontmatter + sections 19-20 (metadata + initialization + next-read)
Pass 2: Sections 1-7 (foundational identity)
Pass 3: Sections 8-12 (routing layer)
Pass 4: Sections 13-18 (operational rules)
Pass 5: Final pass — verify cross-references between sections resolve
```

Why this order: starting with metadata locks the Skill's identity; ending with cross-reference validation catches drift.

---

## §6 · Common Mistakes (and the AP that catches each)

| Mistake | AP triggered |
|---------|-------------|
| Inlining full 19-file loading table → master bloats past 500 lines | AP-15 (P1) |
| description over 1024 chars | **AP-36 (P0)** |
| Routing branches ambiguous (two leaves for one input) | AP-01 (P0) |
| Module Lookup Card with 50 entries | AP-20 (P1, list over-nesting equivalent) |
| Submodule contradicting SKILL.md statement | AP-01 (P0) |
| description missing critical anti-pattern codes | AP-18 (P0) — trigger list incomplete |
| Full mode→file matrix inlined in master (Section 12 bloat) | **AP-59 (P0)** — centralized routing as mainline |
| A non-archive `.md` ships with no 📍 Next-Read footer | **AP-59 (P0)** |
| Next-Read points to a missing file / orphan file unreachable | **AP-60 (P0)** |
| Chain loops (A→B→A) or depth > 5 with no 回主控 re-anchor | **AP-61 (P0)** |
| Footer present but no 🧭 breadcrumb + 契约回执 line | **AP-62 (P1)** — anti-amnesia anchor absent |

---

## §7 · The Self-Check Before Shipping SKILL.md

E03 must run this self-check before passing master to E04:

```
☐ Frontmatter parses as valid YAML
☐ name ≤ 64 chars
☐ description ≤ 1024 chars (run the script-side counter)
☐ All 18 required sections present (or justified omissions for lighter Skills)
☐ Section 8 (Progressive Loading) lists ONLY the slim resident map (Required tier + pointer)
☐ Section 12 (Ignition Table) = one row per mode, FIRST file only, ≤ ~12 rows
☐ Full mode→file matrix lives in `references/loading-router.md` (应急, on-demand) — NOT in master
☐ Section 14 (Module Lookup Card) has ≤ 20 entries
☐ Section 20 (Next-Read v2) has ≤ 4 entries + 🧭 breadcrumb + 契约回执 line
☐ Every non-archive `.md` ends with a v2 footer (run `scripts/audit_next_read.py`)
☐ Body line count ≤ 400 (target) or ≤ 500 (hard limit)
☐ All cross-references resolve; no chain loops; chain depth ≤ 5 (script-verified)
☐ Single Source of Truth statement present in Section 3
```

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：M1 · 主控编译阶段 · compilers/how-to-compile-SKILL-md　|　回主控校准 → SKILL.md
> 契约回执：已编译主控骨架(含点火表+v2 footer) → 下一步定引擎数 / 编译子模块

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 要定引擎数 | → `compilers/how-to-design-engine-count.md` |
| 要写 footer / 链式自导航标准 | → `references/next-read-protocol.md` |
| 要编译子模块 | → `compilers/COMPILER-INDEX.md`（再走 per-module how-to-build） |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

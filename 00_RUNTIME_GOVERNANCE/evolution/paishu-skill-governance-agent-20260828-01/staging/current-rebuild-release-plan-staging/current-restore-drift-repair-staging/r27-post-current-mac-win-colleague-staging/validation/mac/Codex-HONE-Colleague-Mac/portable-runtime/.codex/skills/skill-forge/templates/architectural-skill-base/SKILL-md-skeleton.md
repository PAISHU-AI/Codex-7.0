# SKILL.md Skeleton · Master Control Template

> Copy to `<YOUR-SKILL>/SKILL.md`. Replace all `<UPPERCASE-HYPHENATED>` markers.
> Verify against [`../../compilers/how-to-compile-SKILL-md.md`](../../compilers/how-to-compile-SKILL-md.md) §3 (18 required sections).

---

## The Skeleton (copy below this line)

```markdown
---
name: <skill-name-lowercase-hyphenated>
description: >-
  <ONE-SENTENCE-VALUE-PROPOSITION>. <DEFENSE-MECHANISMS-WITH-AP-CODES-LIKE-AP-34-55-56>.
  <IRON-RULE-GUARDRAILS-IF-ANY>. <CORE-PIPELINE-DESCRIPTION>. <MODE-LIST>.
  Triggers: <TRIGGER-1>/<TRIGGER-2>/<TRIGGER-3>, <DOMAIN-PHRASE-1>, <DOMAIN-PHRASE-2>.
metadata:
  version: "v0.1 · <EDITION-NAME> · <YYYY-MM>"
  author: <YOUR-NAME-OR-<UserName>>
  compatibility: "<PLATFORMS-LIKE-Claude-Code-/-Claude.ai-/-API>"
  upstream_compliance: "Anthropic Skills Spec 2026-04"
  last_audit_at: "<YYYY-MM-DD>"
---

# <Skill Title>

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   <CORE-EQUATION-OR-IRON-RULE>

   <ONE-LINE-COMMITMENT>
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

## Document Status

This file is the **Single Source of Truth** for `<your-skill-name>`. The hard
limit on body length is 500 lines (target ≤ 400). License: see `LICENSE`.

## Three Beliefs

| # | Belief |
|---|--------|
| ① | <BELIEF-1-PHILOSOPHICAL-FOUNDATION> |
| ② | <BELIEF-2-DESIGN-COMMITMENT> |
| ③ | <BELIEF-3-USER-PROMISE> |

## Core Vision

| Dimension | Content |
|-----------|---------|
| Problem solved | <WHAT-PROBLEM-THIS-SKILL-SOLVES> |
| Target users | <WHO-USES-THIS> |
| Mission | <ONE-SENTENCE-MISSION> |
| Values | <NON-NEGOTIABLE-VALUES> |
| Positioning | <HOW-THIS-DIFFERS-FROM-ALTERNATIVES> |

## Architecture Overview

\`\`\`
<your-skill>/
├── SKILL.md
├── README.md
├── LICENSE
├── engines/
├── shared/
├── references/
├── compilers/
├── checklists/
├── schemas/
├── scripts/
└── (optional: workflows / templates / tools / playbooks / examples / mechanisms / evals)
\`\`\`

## External Mode Gate

| External request signal | Internal mode |
|------------------------|---------------|
| "create / build / forge" | M1 Create |
| "rebuild / re-cast" | M3 Rebuild |
| "diagnose / audit" | M4 Diagnose |
| "refine / polish" | M7 Precision |

## Progressive Loading Strategy

| Tier | Required Reading (slim resident map — loaded on every trigger) |
|------|--------------------------------------------|
| 🔴 Required | `references/knowledge-map.md`, `references/state-engineering-foundation.md`, `shared/anti-patterns.md`, `compilers/COMPILER-INDEX.md`, `engines/e10-strategic-court.md` |

> On-demand + Optional tiers: NOT preloaded. Walked hop-by-hop via chained 📍 Next-Read · 下一步.
> First hop per mode → Ignition Table below. Full fallback matrix (应急, on-demand) → `references/loading-router.md`.
> Footer standard (breadcrumb + 回执 + ≤4 trail) → `references/next-read-protocol.md`.

## Eight-Mode Master Table

| Mode | Name | When |
|------|------|------|
| M1 | Create | new Skill from raw material |
| M2 | Upgrade | add features to existing Skill |
| M3 | Rebuild | re-cast existing Skill |
| M4 | Diagnose | audit + verdict |
| M5 | Debug | fix specific defects |
| M7 | Precision | surgical small changes |
| M8a | Verify | functional testing |
| M8b | Optimize | description tuning |

(M6 reserved.)

## Hard Routing Decision Tree

\`\`\`
Task received →
1. Existing Skill provided?
   ├─ Yes → "rebuild"?  → M3
   │       "diagnose"? → M4
   │       "refine"?   → M7
   │       "test"?     → M8a
   │       "tune"?     → M8b
   │       "fix"?      → M5
   │       "add"?      → M2
   └─ No  → M1 (Create)
\`\`\`

## Ignition Table · 点火表

> One row per mode. FIRST file only. The rest of each path is discovered by following that file's 下一步 footer. ≤ ~12 rows, stays resident. Full mode→file path (应急, on-demand) → `references/loading-router.md`.

| Mode | First file (then follow 下一步) |
|------|--------------------------------|
| M1 | → `engines/e01-<intake>.md` |
| M3 | → `engines/e04-<gatekeeper>.md` (baseline) |
| M4 | → `workflows/M4-<diagnose>-flow.md` |
| M7 | → `engines/e06-<microscope>.md` |
| M8a | → `engines/e07-<crucible>.md` |
| M8b | → `engines/e08-<calibrator>.md` |

## Module Lookup Card

| I want to... | Consult... |
|--------------|-----------|
| <USER-NEED-1> | `<file-path-1>` |
| <USER-NEED-2> | `<file-path-2>` |
| ... up to 20 entries ... | ... |

## Delivery Protocol

See `shared/delivery-protocols.md` for Lite / Standard / Pro tier routing.

## Quality Iron Rules · Final Check

See `shared/audit-checklist.md` for the canonical 12-item list.

## Version Info + Initialization

\`\`\`
<skill-name> v0.1 · <EDITION-NAME> · <YYYY-MM>
Ready. Waiting for instruction.
\`\`\`

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：主控 SST · 起点 · SKILL.md　|　这里就是源头
> 契约回执：已点火 → 按 Ignition Table 选模式首跳,之后跟 下一步

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| <MOST-COMMON-MODE first hop> | → `engines/e01-<intake>.md` |
| <DIAGNOSE / AUDIT first hop> | → `workflows/M4-<diagnose>-flow.md` |
| <NOT-SURE-WHETHER-TO-BUILD> | → `playbooks/decide-or-not.md` |
```

---

## Filling Instructions

1. **frontmatter `name`**: ≤ 64 chars, lowercase-hyphenated, no underscores
2. **frontmatter `description`**: ≤ 1024 chars when whitespace-collapsed (AP-36)
3. **Banner**: max 12 lines; encode your single most important rule
4. **Module Lookup Card**: max 20 entries; split into multiple cards if more needed
5. **Body**: total ≤ 500 lines (target ≤ 400); use chained Next-Read to keep master lean
6. **Ignition Table**: one row per mode, FIRST file only — never inline the full matrix (AP-59)
7. **Every `.md` (incl. this one)**: ends with a v2 footer — 🧭 breadcrumb + 契约回执 + ≤4 trail (`references/next-read-protocol.md`)

---

## Verification Checklist

Before saving as `SKILL.md`:

- [ ] All 18 required sections present (per `compilers/how-to-compile-SKILL-md.md` §3)
- [ ] No `<PLACEHOLDER>` markers remain
- [ ] Frontmatter YAML parses cleanly
- [ ] Description length ≤ 1020 chars (margin of 4)
- [ ] Body length ≤ 400 lines
- [ ] Ignition Table = first-hop-only; full matrix lives in `loading-router.md` (应急) — not here (AP-59)
- [ ] Section 20 footer carries 🧭 breadcrumb + 契约回执 (AP-62)
- [ ] All cross-references resolve; no dead links / orphans / loops — run `scripts/audit_next_read.py` (AP-60/61)

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：模板层 · 主控骨架 · templates/architectural-skill-base/SKILL-md-skeleton　|　回主控校准 → SKILL.md
> 契约回执：已套主控骨架(含点火表+v2 footer) → 下一步套引擎/共享骨架

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 现在套引擎骨架 | → [`./engine-skeleton.md`](./engine-skeleton.md) |
| 现在套共享资源骨架 | → [`./shared-skeleton.md`](./shared-skeleton.md) |
| 对照完整规范 / footer 标准 | → [`../../references/next-read-protocol.md`](../../references/next-read-protocol.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

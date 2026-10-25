# 04 · Deliverables · Sample SKILL.md from Productivity Blog Skill

> Representative artifact from the produced Skill. Shows what the final
> master control looks like for a Creative-A2-R3 case.

---

```markdown
---
name: productivity-blog-voice
description: >-
  Drafts productivity / self-improvement blog posts in the user's preserved voice.
  Produces 2-3 distinct opening + draft variants per topic for selection. Detects
  topic déjà vu against a 60-post backlog before drafting. Enforces R3 Creative
  register with HARD ban on R5 marketing pollution words (per user voice
  document). Defends against AP-49 register drift + AP-V1 voice flattening +
  AP-58 modify-overreact pendulum on iterations. 5-engine A2 architecture:
  intent + material loading → variant generation → register pass → déjà-vu
  scan → annotated delivery. Triggers: draft blog post, write productivity
  post, blog variants, my voice blog, productivity draft, déjà-vu check,
  voice-preserving draft.
metadata:
  version: "v1.0 · Genesis · 2026-05"
  author: <user>
  compatibility: "Cross-platform (Claude.ai / API)"
  upstream_compliance: "Anthropic Skills Spec 2026-04"
  last_audit_at: "2026-05-17"
---

# Productivity Blog Voice — Drafting Skill

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        VOICE PRESERVATION > OUTPUT POLISH

   Variants must differ in approach, not just words.
   R5 marketing tone is BANNED, not tolerated.
   Déjà vu is a feature: catch repeats before drafting.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

## Document Status

This file is the Single Source of Truth. Body line limit: 500 (current: ~280).
License: see LICENSE.

## Three Beliefs

| # | Belief |
|---|--------|
| ① | Voice is a fingerprint, not a style — it can't be re-created, only preserved |
| ② | 3 distinct drafts > 1 polished draft |
| ③ | The reader knows when they're being sold to; don't sell |

## Core Vision

| Dimension | Content |
|-----------|---------|
| Problem | Drafting fatigue + voice drift on weekly posts |
| Target user | Solo content creator, 1-2 posts/week, ~60-post backlog |
| Mission | Preserve voice while reducing draft cognitive load |
| Values | Specificity, contrarian honesty, no marketing tone |
| Positioning | Voice-preserving (not voice-generating) |

## Architecture Overview

```
productivity-blog-voice/
├── SKILL.md
├── README.md
├── LICENSE
├── engines/
│   ├── e01-intent-material.md
│   ├── e02-generate-variants.md
│   ├── e03-register-pass.md
│   ├── e04-deja-vu-scan.md
│   └── e05-deliver.md
├── shared/
│   ├── anti-patterns.md
│   ├── voice-doc.md
│   └── deja-vu-corpus.md
├── references/
│   ├── knowledge-map.md
│   ├── state-engineering-foundation.md
│   └── register-glossary-r3.md
├── checklists/, schemas/, scripts/
```

## Hard Routing Decision Tree

```
Task received →
1. "draft post on X" / "write about X"
   → M1 (default) → run E01 → E02 → E03 → E04 → E05

2. "is this déjà vu?" (topic check without drafting)
   → Sub-mode → run E01 → E04 only

3. "rewrite this draft in my voice"
   → M2 (Upgrade-existing) → load draft → E03 → E05

4. "audit my Skill's voice match"
   → M4 → E05 + L1 court

5. "improve the variant differentiation"
   → M7 → E02 only (scalpel scope)
```

## Ignition Table · 点火表 (mode → first hop)

| Mode | First file (then follow 下一步) |
|------|--------------------------------|
| M1 | → `engines/e01-intent.md` |
| M2 | → `engines/e03-draft.md` |
| M4 | → `engines/e05-voice-audit.md` |
| M7 | → `engines/e02-variant.md` |

> Full mode→file path (应急, on-demand) → `references/loading-router.md`.

## Module Lookup Card

| I want to... | Consult... |
|--------------|-----------|
| Understand voice rules | `shared/voice-doc.md` |
| See banned marketing words | `references/register-glossary-r3.md` §banned-list |
| Add new banned word | M2 Upgrade → updates shared/voice-doc.md §1 |
| Check if topic was covered | `shared/deja-vu-corpus.md` |
| Audit variant differentiation | run E02 strict mode |

## Quality Iron Rules · Final Check

(References shared/audit-checklist.md canonical 12)
Custom additions:
13. R5 banned-words scan: ZERO occurrences in drafts (not in references)
14. Variant differentiation: each variant has different opening structure
15. Déjà-vu check: every draft cross-referenced against last 60 posts

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：主控 SST · 起点 · SKILL.md　|　这里就是源头
> 契约回执：已点火 → 按 Ignition Table 选模式首跳,之后跟 下一步

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 生成一批文案 (M1) | → `engines/e01-intent.md` |
| 审稿/对声音 (M4) | → `engines/e05-voice-audit.md` |
| 改某个变体差异 (M7) | → `engines/e02-variant.md` |
```

---

## What's Not Shown Here

The full Skill has 13 files. This file shows only `SKILL.md`. The other files
(engines/, shared/, etc.) follow patterns documented in skill-forge's own
templates/. The case demonstrates the build process; the deliverable shape
matches the skill-forge template specs exactly.

If you want a complete worked artifact set, see `case-06-l1-dogfood/` (Phase 7C) where
skill-forge itself is the case.

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例 case-01 · 交付物 · SAMPLE-SKILL-md　|　回主控校准 → SKILL.md
> 契约回执：已看样板主控(含点火表+v2 footer) → 下一步看评估/复盘

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 看本 Skill 的评估 | → [`../05-evaluation.md`](../05-evaluation.md) |
| 读复盘 | → [`../06-retrospective.md`](../06-retrospective.md) |
| footer / 链式自导航标准 | → [`../../../references/next-read-protocol.md`](../../../references/next-read-protocol.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

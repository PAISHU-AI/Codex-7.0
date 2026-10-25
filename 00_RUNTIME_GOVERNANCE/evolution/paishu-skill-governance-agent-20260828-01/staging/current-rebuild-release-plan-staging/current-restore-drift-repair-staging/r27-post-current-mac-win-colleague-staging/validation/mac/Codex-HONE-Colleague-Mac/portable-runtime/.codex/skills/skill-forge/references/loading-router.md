# Loading Router · 应急全量目录 (Emergency Full Matrix) · Chained Disclosure Fallback

> **Role (v1.2)**: This file is the **on-demand 应急全量目录** — the complete mode→file matrix. It is NOT the mainline. The mainline is **master ignition (slim Ignition Table) → chained 📍 Next-Read · 下一步 footers**. The canonical footer standard lives in [`next-read-protocol.md`](./next-read-protocol.md); this file defers to it.
>
> **When to read this file**: rarely — only when a Next-Read chain breaks, a path is missing, or you're debugging traversal. In normal operation the AI never loads this; it walks the chain. Keeping the full matrix here (not in `SKILL.md`) is the "大表存在、但不再是长长的一篇" decision — AP-59 blocks shipping it as the mainline.

---

## §1 · Three-Tier Loading Strategy

| Tier | Loading Time | Files |
|------|-------------|-------|
| 🔴 **Required (5)** | On every skill-forge trigger | `references/knowledge-map.md` · `references/state-engineering-foundation.md` · `shared/anti-patterns.md` · `compilers/COMPILER-INDEX.md` · `engines/e10-strategic-court.md` |
| 🟡 **On-demand** | Triggered by hard-routing decision or Next-Read chain | All `engines/e01~e09` · `compilers/*` (except `COMPILER-INDEX.md` which is Required) · `shared/*` (except anti-patterns) · `mechanisms/*` · `references/*` (except knowledge-map, state-engineering, archives) · `scripts/*` · `workflows/*` · `checklists/*` · `schemas/*` · `templates/*` · `evals/*` |
| ⚪ **Optional** | Only when user explicitly requests or path leads here | `examples/*` · `playbooks/*` · `tools/*` · history archives (`references/CHANGELOG-archive.md`, `references/quality-audit-archive.md`) |

---

## §2 · Hard-Routing Mode → File Mapping (应急全量目录 · on-demand only)

> Read this matrix only when a chain breaks / a path is missing. In normal operation, follow the master Ignition Table's first hop, then each file's 下一步.

| Mode | Required On-demand Files (in order) |
|------|-------------------------------------|
| **M1 Create** | `engines/e01-stethoscope` → `engines/e02-surveyor` → `compilers/how-to-design-engine-count` → `shared/architecture-gallery` → `engines/e03-crystallizer` → `compilers/how-to-compile-SKILL-md` → `compilers/how-to-build-*` (per module) → `engines/e09-register` → `engines/e04-gatekeeper` → `shared/packaging-protocol` → `engines/e10-strategic-court` → `templates/leadership-audit-report` |
| **M2 Upgrade** | `engines/e01-stethoscope` (Δ-mode) → `engines/e03-crystallizer` → `engines/e09-register` → `engines/e04-gatekeeper` → `shared/packaging-protocol` |
| **M3 Rebuild** | `engines/e04-gatekeeper` (baseline) → `engines/e02-surveyor` → `engines/e03-crystallizer` → `engines/e09-register` → `engines/e04-gatekeeper` → `engines/e10-strategic-court` |
| **M4 Diagnose** | `workflows/M4-diagnose-flow` (READ FIRST — contains AP-56 isolation protocol) → `engines/e05-ct-scanner` → `shared/audit-checklist` → `scripts/calculate_sqs_score.py` → `engines/e10-strategic-court` |
| **M5 Debug** | `engines/e04-gatekeeper` (verification checklist) |
| **M7 Precision** | `engines/e05-ct-scanner` → `engines/e10-strategic-court` → `engines/e06-microscope` |
| **M8a Verify** | `engines/e07-crucible` → `schemas/sqs-output.schema` |
| **M8b Optimize** | `engines/e08-calibrator` → `schemas/skill-frontmatter.schema` |

---

## §2b · skill-forge Engine Sequence + Constraint Layers (应急 detail, moved from master)

> Full per-mode engine sequence and the constraint layer each mode loads. The master `SKILL.md` now carries only the Ignition Table (first hop); this is the complete fallback.

| Mode | Engine sequence | Constraint Layer |
|------|-----------------|------------------|
| **M1** | E01→E02→E03→E09→E04→**E10** | template / gallery / anti-patterns / packaging / TWR* / register-glossary / compilers / L1 report |
| **M2** | E01(Δ)→E03→E09→E04(→E10 if directional) | anti-patterns / packaging / TWR* / register-glossary / compilers |
| **M3** | E04(baseline)→E02→E03→E09→E04→**E10** | template / gallery / anti-patterns / packaging / TWR* / register-glossary / compilers / L1 report |
| **M4** | E05→**E10** | audit-checklist / anti-patterns / L1 report |
| **M5** | E04(verify checklist) | anti-patterns |
| **M7** | E05→**E10**→E06 | audit-checklist / L1 report |
| **M8a** | E07 | schemas/sqs-output.schema |
| **M8b** | E08 | schemas/skill-frontmatter.schema |

> *TWR* = `mechanisms/task-website-resolver.md` + 3 submodules; external platforms only; never fabricate site names / domains / URLs.

---

## §3 · Scenario → File Mapping

| Scenario | Entry File |
|----------|------------|
| User asks "should I even build a Skill?" | `playbooks/decide-or-not.md` (AP-55 reverse guardrail) |
| External platform / task-website involved | `mechanisms/task-website-resolver.md` (TWR entry) |
| Need to write a frontmatter | `schemas/skill-frontmatter.schema.md` |
| Need to write L1 court report | `templates/leadership-audit-report.md` |
| Need 30-second onboarding | `tools/quick-start-card.md` |
| Need to score existing Skill | `scripts/calculate_sqs_score.py` |
| Need a learning path | `playbooks/{beginner,intermediate,expert}-guide.md` |
| Time-variable t / Skill depreciation | `shared/skill-depreciation.md` |
| Non-English material / 非英文材料 / mixed-language / user explicit language request | `references/language-policy.md` |
| User signals 中文 / language-switch mid-session / Output Skill language ambiguity | `references/language-policy.md` |

---

## §4 · Next-Read Protocol → see canonical standard

The full v2 footer standard (anatomy, 🧭 breadcrumb, 契约回执, the five iron rules, hop-depth re-anchor) now lives in **[`next-read-protocol.md`](./next-read-protocol.md)** — single source of truth for every footer in skill-forge AND every generated Skill. Quick recap of the binding rules:

1. **≤ 4 entries** per footer (forcing convergence).
2. **Always include "回主控校准 → SKILL.md"** as the last row (safe-default escape hatch).
3. **Task-oriented scenario phrasing** ("要定引擎数?" not "go to engine-count.md").
4. **No dead links / orphans** (AP-60) · **No loops** A→B→A (AP-61); backward only via master.
5. **🧭 breadcrumb + 契约回执 line mandatory** (AP-62) — the anti-amnesia anchor.

Archives (`*-archive.md`) are terminal: NO footer (return to master).

---

## §5 · Anti-Contamination Layer (AP-56 reminder)

The following files appear in routing tables but **MUST NOT be pre-read during M4 self-audit**:

| File | Reason |
|------|--------|
| `QUALITY-AUDIT.md` | Current-version audit snapshot. Pre-reading anchors new audit to past verdicts. |
| `references/quality-audit-archive.md` | Historical archive. Same risk amplified. |
| `references/CHANGELOG-archive.md` | Pre-v1.0 history. Not for current judgment. |

**M4 self-audit forced order**: script + L1 court live → independent verdict → **only then** consult above for evolution trend.

---

## §6 · Loading Budget Constraints

| Constraint | Threshold |
|-----------|-----------|
| Total preloaded chars (required tier 5 files) | ≤ 50K chars |
| Per-file char count | ≤ 12K chars (master) / ≤ 10K chars (engine) / ≤ 6K chars (others) |
| Next-Read chain depth | ≤ 5 hops before a forced master return (HARD; breach → **AP-61 P0**). Re-anchor row must surface by hop 4 |

If any threshold breached → trigger AP-14 (loading budget overrun, P1 warning).

---

## §7 · Why This Design

PASTED Neural Compilation Rule #4: **Converge First** — most-critical 20% files support 80% scenarios.

Pre-loading 19 files (the old way) wastes tokens on paths users will never walk. Chained Next-Read = lazy loading at the document level. The AI navigates the same way a human does: read what you need, when you need it, with the next step always visible.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：参考层 · 应急全量目录 · references/loading-router　|　回主控校准 → SKILL.md
> 契约回执：已回查全量路径(应急) → 下一步回主线跟 下一步 / 修断链

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 要看 footer / 链式自导航标准 | → `references/next-read-protocol.md` |
| 要看硬路由决策树 | → `SKILL.md`（Hard Routing Decision Tree） |
| 在修断链 | → `scripts/audit_next_read.py`（跑一遍） |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

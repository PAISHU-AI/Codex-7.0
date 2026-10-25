# Next-Read Protocol v2 · Chained Self-Navigation Standard · 内部链式自导航标准

> **Role**: The single source of truth for how every `.md` file in an architectural Skill ends — the **📍 Next-Read Recommendations · 下一步** footer. This standard governs BOTH skill-forge's own files AND every Skill that skill-forge generates.
>
> **Why this file exists**: Navigation gravity shifted in v1.2. A generated Skill is no longer steered by one long centralized routing matrix. It is steered by **a slim ignition table at the master + a chained Next-Read trail at every file's tail**. This file specifies that trail so it never degrades into a dumb "next file" pointer.
>
> **When to read**: when building/auditing any `.md` footer, when designing a Skill's loading strategy, or when debugging a broken chain. Loaded on-demand (M1 master-control + per-module compile).

---

## §0 · The Core Shift (v1.1 → v1.2)

```
v1.1 (old gravity):  master holds a LONG mode→file matrix = the real map.
                     Next-Read footer = a convenience layer on top.

v1.2 (new gravity):  master holds a SLIM ignition table (mode → FIRST file only).
                     Next-Read footer = the real map, walked hop-by-hop.
                     The long matrix is DEMOTED to an on-demand 应急 fallback.
```

Read master (ignition) → then self-navigate the chain. **The model never has to hold the whole map in working memory — the slim table stays resident, the next step is always one line away.**

---

## §1 · The Amnesia Problem & The Three-Piece Defense

Pure forward-only chaining has one failure mode: **after 3–5 hops the model forgets which mode it's in, where it came from, and what the master's red lines were.** "Ignite once" is not enough. v1.2 defends with three pieces — every generated Skill MUST carry all three.

| # | Piece | What it defends | Where it lives |
|---|-------|-----------------|----------------|
| ① | **Slim ignition table (resident map)** | "I forgot the global topology" | Master `SKILL.md`, 🔴 Required tier — always in context |
| ② | **Breadcrumb footer (re-grounding each hop)** | "I forgot where I am / what mode / how to get back" | Every `.md` Next-Read footer (this spec) |
| ③ | **Hop-depth re-anchor (forced calibration)** | "Long chain drifted off the mainline" | This spec §4 + `loading-router.md` depth rule |

The slim ignition table is not just a convenience — it IS anti-amnesia piece ①. That's why the centralized table "exists but is never a long page": short enough to stay resident, complete enough to re-orient.

---

## §2 · Footer Anatomy (the mandatory shape)

Every non-archive `.md` MUST end with exactly this structure:

```markdown
---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：{MODE} · 第 {N}/{M} 跳 · {this-file}　|　回主控校准 → SKILL.md
> 契约回执：{已完成的一句话} → {下一步要交付的一句话}

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| {task-oriented scenario A} | → `path/to/file-a.md` |
| {task-oriented scenario B} | → `path/to/file-b.md` |
| {task-oriented scenario C} | → `path/to/file-c.md` |
| 走了 ≥{K} 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |
```

Two lines + one table. The two `>` quote lines are the anti-amnesia anchor; the table is the trail.

### §2.1 · The breadcrumb line (🧭) — piece ② core

| Field | Meaning | Example |
|-------|---------|---------|
| `{MODE}` | Current operating mode | `M1` / `DIAGNOSE` / `生成` |
| `第 {N}/{M} 跳` | Position in this mode's expected chain | `第 3/6 跳` |
| `{this-file}` | Current filename (so the model knows its own location) | `engines/e03-crystallizer` |
| `回主控校准 → SKILL.md` | The always-present escape hatch | (literal) |

If chain length `M` is unknown, use `第 {N} 跳` without `/{M}`. Never omit `{MODE}` and the escape hatch.

### §2.2 · The 契约回执 line — handoff state carried forward

One line, two clauses: **what this node finished → what the next node must deliver.** This is "上游定契约，下游守契约" rendered as a portable breadcrumb. It keeps the task contract alive across hops without re-reading the master.

---

## §3 · The Five Iron Rules of the Chain

| # | Rule | Enforced by |
|---|------|-------------|
| R1 | **≤ 4 trail entries** per footer (forcing convergence — never 10 choices) | `audit_next_read.py` row-count |
| R2 | **Always include the "回主控校准 → SKILL.md" escape row** as the last entry | `audit_next_read.py` master-link check |
| R3 | **Scenario phrasing is task-oriented**, not file-name-oriented ("要定引擎数?" not "go to engine-count.md") | review / AP-62 |
| R4 | **No dead links / no orphans** — every target exists; every reachable file has ≥1 inbound chain | `audit_next_read.py` resolve + reachability |
| R5 | **No loops** — A→B forbids B→A direct; backward only via master. Chain depth ≤ 5 before a forced master return | `audit_next_read.py` cycle + depth scan |

Archives (`*-archive.md`, historical CHANGELOG) are **terminal**: they carry NO Next-Read footer (you always return to master from them). This is the one documented exemption.

---

## §4 · Hop-Depth Re-Anchor (piece ③)

```
Every chain MUST surface "回主控校准" by hop 4 at the latest.
Chain depth (consecutive hops without returning to master) hard cap = 5.
At hop 5 the footer's escape row becomes the RECOMMENDED action, not a fallback.
```

Rationale: even with the breadcrumb, drift accumulates. A forced master return every ≤5 hops re-reads the slim ignition table = full re-grounding at near-zero cost. Breach → **AP-61 (P0)**.

---

## §5 · The Slim Ignition Table (master side, piece ①)

In a generated Skill's `SKILL.md`, the old per-mode "Engine Loading Map" matrix is replaced by this:

```markdown
## Ignition Table · 点火表 (mode → first hop only)

| Mode | First file to read | (rest of path: follow that file's 下一步) |
|------|-------------------|-------------------------------------------|
| M1   | → `engines/e01-...md` | chained |
| M4   | → `workflows/M4-...md` | chained |
| ...  | ... | ... |
```

Rules for the ignition table:
- **One row per mode. One file per row. The FIRST hop only.** The rest is discovered via Next-Read.
- Keep it **≤ 1 screen** (≤ ~12 rows). It lives in the 🔴 Required tier (always resident).
- The **full mode→file matrix is demoted** to `references/loading-router.md` and marked **"应急全量目录 · read only when a chain breaks or you're debugging a path."** It is on-demand, never preloaded.

This is the "大表存在、但不再是长长的一篇" decision, made concrete.

---

## §6 · Self-Audit (bundled into every generated Skill)

Every generated Skill ships a copy of `scripts/audit_next_read.py` (zero-dependency, Python 3.10+). It validates the chain on demand and at delivery:

```
$ python scripts/audit_next_read.py
  Files WITH 📍 Next-Read footer / WITHOUT
  Breadcrumb (🧭) present per footer        → AP-62 candidates (P1)
  Broken links (dead targets)               → AP-60 (P0)
  Orphan files (no inbound chain)           → AP-60 (P0)
  Cycles (A→B→A) / depth > 5 no re-anchor   → AP-61 (P0)
```

Three-layer enforcement (belt + suspenders + patrol): **script gate (AP-59/60/61) · anti-pattern P0 block · L1 Strategic Court sweep.**

---

## §7 · Anti-Patterns this Standard Binds

| AP | Tier | Condition |
|----|------|-----------|
| **AP-59** | P0 | Centralized matrix shipped as mainline navigation, OR a non-archive `.md` lacks the 📍 Next-Read footer |
| **AP-60** | P0 | Dead link in a Next-Read footer, or an orphan file with no inbound chain |
| **AP-61** | P0 | Chain loop (A→B→A direct), or chain depth > 5 with no "回主控" re-anchor |
| **AP-62** | P1 | Footer present but missing the 🧭 breadcrumb + 契约回执 line (anti-amnesia anchor absent) |

Full definitions → `shared/anti-patterns.md` §"Self-Nav Sub-Family (AP-59~62)".

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：标准定义 · 第 1/3 跳 · references/next-read-protocol　|　回主控校准 → SKILL.md
> 契约回执：已定义 v2 footer 标准 → 下一步把它接进主控编译器 / 反模式库

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 要把点火表写进生成的 SKILL.md | → `compilers/how-to-compile-SKILL-md.md` |
| 要看这套绑定的 P0/P1 反模式定义 | → `shared/anti-patterns.md` |
| 要看应急全量目录 / 三层加载策略 | → `references/loading-router.md` |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

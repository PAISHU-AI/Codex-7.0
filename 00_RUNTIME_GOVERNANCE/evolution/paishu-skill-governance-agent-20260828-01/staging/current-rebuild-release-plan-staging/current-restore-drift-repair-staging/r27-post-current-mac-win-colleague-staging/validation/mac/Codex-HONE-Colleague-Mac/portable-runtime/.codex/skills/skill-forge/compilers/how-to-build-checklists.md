# How to Build Checklists · Quality-Gate Checklist Compilation Spec

> **Role**: Recipe for compiling files in `checklists/` — the **independent quality-gate** directory. Where `shared/audit-checklist.md` carries the master audit list, `checklists/` provides **phase-specific** checklists for different stages of production. This directory is **new in Genesis Edition** (introduced by PASTED neural-compiler philosophy).
>
> **Read order**: On-demand · loaded at the specific quality-gate phase the checklist serves.

---

## §1 · Why an Independent checklists/ Directory

The lineage's `shared/audit-checklist.md` was a single big list covering everything. PASTED's neural-compiler philosophy identifies a problem: **one big checklist for all phases blurs phase boundaries**. The phases of M1 production / M4 diagnosis / M7 precision each have distinct gates with distinct concerns.

Genesis Edition splits these into phase-specific files in `checklists/`:

```
checklists/ vs shared/audit-checklist.md:

shared/audit-checklist.md  = MASTER list (all 12 Final Check items in one place)
checklists/               = PHASE-SPECIFIC lists (pre-production, delivery-final, M4 audit, AP scan)

The master file is canonical (the 12 items). The phase-specific files are
operational instantiations (which subset applies in which phase).
```

`shared/audit-checklist.md` is retained for backward reference. `checklists/` is the **operational layer**.

---

## §2 · The Standard checklists/ Set

```
checklists/
├── INDEX.md                       ← Entry: lists all checklists + when each runs
├── pre-production.md              ← Run BEFORE starting M1/M3 (information sufficiency etc.)
├── delivery-final-check.md        ← Run BEFORE shipping (the 12 items)
├── m4-audit-checklist.md          ← M4 Diagnose specific (AP-56 isolation order)
└── ap-scan-checklist.md           ← Anti-pattern scan procedure (61 items, by tier)
```

Each file is **focused on one phase or one purpose** — no merging.

---

## §3 · Checklist File Pattern

```markdown
# {Checklist Name}

> Role: Quality gate for {specific phase}
> When to run: {trigger condition}
> Authority: subordinate to shared/audit-checklist.md (master canonical list)

## §1 · Prerequisites
[What must be true BEFORE running this checklist]
[e.g., "E03 has produced all files"]

## §2 · The Checklist

### Pre-Check
- [ ] {Prerequisite item 1}
- [ ] {Prerequisite item 2}

### Core Checks
- [ ] {Item with explicit pass criterion}
- [ ] {Item with explicit pass criterion}
- [ ] ...

### Post-Check
- [ ] {Confirmation / sign-off item}

## §3 · Failure Handling
| Item failed | Recovery action |
|-------------|-----------------|
| {Item X} | {Return to engine Y; consult file Z} |

## §4 · Sign-Off Block
\`\`\`
Checklist: {name}
Date: ____
Verifier: ____
Verdict: PASS / FAIL
Issues found: ____
\`\`\`

[Version + License + Next-Read]
```

---

## §4 · The Four Standard Checklists in Detail

### `pre-production.md`

Runs BEFORE M1/M3 starts. Items:

```
PRE-PRODUCTION CHECKLIST
- [ ] User intent captured (E01 Q1-Q4 internal walk completed)
- [ ] Raw-material type classified
- [ ] Information sufficiency ≥ 70%, OR MVP-mode acceptable to user
- [ ] Architecture-gallery consulted for paradigm baseline
- [ ] AP-55 dual-criteria self-check ready to run
- [ ] User informed of expected delivery tier (Lite / Standard / Pro)
```

If any unchecked → don't start production.

### `delivery-final-check.md`

Runs BEFORE delivery. Mirrors the 12 Final Check items from `SKILL.md §Quality Iron Rules`. Each item has explicit pass criterion + pointer to fix source.

### `m4-audit-checklist.md`

Runs DURING M4 diagnosis. **MUST encode AP-56 order**:

```
M4 AUDIT CHECKLIST (mandatory order)

Phase 1 · Static
- [ ] scripts/self_audit.py executed; report attached
- [ ] scripts/calculate_sqs_score.py executed; D1-D9 scored

Phase 2 · Live (no history reference)
- [ ] E10 Strategic Court convened
- [ ] Card distribution recorded
- [ ] Sharp critiques captured

═══ AP-56 BARRIER ═══
The following can be consulted ONLY after Phases 1-2 produce independent verdict.

Phase 3 · Historical (evolution trend only)
- [ ] quality-audit-archive.md consulted (post-verdict)
- [ ] CHANGELOG-archive.md consulted (post-verdict)
```

The visual barrier in the checklist is procedural enforcement of AP-56.

### `ap-scan-checklist.md`

Walks through all 61 anti-patterns by tier. Designed for systematic application:

```
P0 BLOCKERS (25 items + AP-TWR-01 out-of-core)
- [ ] AP-01 · Master authority broken — check master-submodule consistency
- [ ] AP-05 · Dangerous operation bare — scan for rm/drop without warning
- [ ] AP-07 · Basic concept stacking — review E01 output for model-prior dumps
- ...

P1 WARNINGS (23 items)
- [ ] AP-02 · Module responsibility blur
- ...

P2 SUGGESTIONS (13 items)
- [ ] AP-28 · Table over-tall
- ...
```

Each item has a pointer to `shared/anti-patterns.md` for full definition.

---

## §5 · The INDEX.md Pattern

```markdown
# Checklists Index

> Quality-gate checklists organized by phase.
> Master canonical list: see shared/audit-checklist.md.

## §1 · Phase-to-Checklist Mapping

| Phase | Checklist | When |
|-------|-----------|------|
| Pre-production | pre-production.md | Before M1/M3 starts |
| Delivery final | delivery-final-check.md | Before any M1/M2/M3 ship |
| M4 audit | m4-audit-checklist.md | During M4 diagnosis |
| AP scan | ap-scan-checklist.md | Systematic AP review (any mode) |

## §2 · Authority Note

These checklists are operational instantiations. The canonical 12 Final Check items
live in shared/audit-checklist.md. If a phase-specific checklist contradicts the
master → master wins (AP-01).

[Version + License + Next-Read]
```

---

## §6 · Authority Hierarchy

```
shared/audit-checklist.md     = CANONICAL (the 12-item master list)
checklists/*.md                = OPERATIONAL (phase-specific instantiations)
SKILL.md §Quality Iron Rules = AUTHORITATIVE (single source of truth)

If conflict:
  SKILL.md > shared/audit-checklist.md > checklists/*.md
```

Checklists may **specialize** the master rules (e.g., "in M4 mode, this rule means X"), but cannot **contradict** them.

---

## §7 · Length Guidelines

| Checklist file | Target lines |
|----------------|--------------|
| INDEX.md | 60-100 |
| pre-production.md | 60-100 |
| delivery-final-check.md | 80-130 |
| m4-audit-checklist.md | 80-130 |
| ap-scan-checklist.md | 130-200 (61 items + tier headers) |

---

## §8 · Common Failures

| Failure | Fix |
|---------|-----|
| Phase-specific checklist contradicts master | Defer to master; fix the phase-specific file |
| Checklist items lack explicit pass criterion | Each `[ ]` must have measurable criterion |
| No failure-handling table | Add §3 mapping failed items → recovery action |
| M4 checklist missing AP-56 visual barrier | Add the barrier per §4 m4-audit-checklist pattern |
| Checklist duplicates content from master | Reference master instead of copying |

---

## §9 · Self-Check Before Handoff

```
☐ INDEX.md present, maps phases to checklists
☐ Each checklist has prerequisite section
☐ Items have explicit pass criteria
☐ Failure-handling table present
☐ Sign-off block present
☐ Authority hierarchy declared (subordinate to shared/audit-checklist.md)
☐ m4-audit-checklist embeds AP-56 visual barrier
☐ ap-scan-checklist covers all 61 APs by tier
☐ 📍 Next-Read · 下一步 v2 footer (🧭 breadcrumb + 契约回执 + ≤4 trail; AP-59/62)
```

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/how-to-build-checklists　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need master canonical 12-item list | → `shared/audit-checklist.md` |
| Building output schemas alongside checklists | → `compilers/how-to-build-schemas.md` |
| Need AP-56 isolation protocol detail | → `engines/e05-ct-scanner.md` §2 |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

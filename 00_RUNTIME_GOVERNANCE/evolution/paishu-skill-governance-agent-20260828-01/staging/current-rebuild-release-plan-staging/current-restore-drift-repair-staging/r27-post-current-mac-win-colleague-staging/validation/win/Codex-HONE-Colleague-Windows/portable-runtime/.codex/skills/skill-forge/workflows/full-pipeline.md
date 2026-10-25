# Full Pipeline Workflow · End-to-End Visualization

> **Role**: End-to-end visualization of the skill-forge full pipeline. Shows how 10 engines + master routing + quality gates compose into one Skill production journey.
>
> **Read order**: On-demand · loaded when seeking a panoramic view of the whole system.

---

## §1 · Mode Overview

skill-forge supports 8 modes (M2 lighter; M6 reserved). This workflow shows the full M1 (Create) pipeline; per-mode detail workflows live in their own files.

| Mode | Workflow file |
|------|---------------|
| M1 Create | [`M1-create-flow.md`](./M1-create-flow.md) |
| M3 Rebuild | [`M3-rebuild-flow.md`](./M3-rebuild-flow.md) |
| M4 Diagnose | [`M4-diagnose-flow.md`](./M4-diagnose-flow.md) |
| M7 Precision | [`M7-precision-flow.md`](./M7-precision-flow.md) |
| M8 Test+Optimize | [`M8-test-optimize-flow.md`](./M8-test-optimize-flow.md) |

---

## §2 · The Overview Diagram

```mermaid
graph LR
  Start([User Request]) --> Master[Master Routing<br/>SKILL.md decision tree]
  Master -->|new Skill| StageA[Stage A · Intent & Type]
  Master -->|rebuild| StageA
  Master -->|diagnose| StageE[Stage E · Diagnose]
  Master -->|precision| StageF[Stage F · Refine]

  StageA --> StageB[Stage B · Production]
  StageB --> StageC[Stage C · Audit & Court]
  StageC --> StageD[Stage D · Delivery]
  StageD --> End([Shipped .skill])

  StageE -.->|findings| StageB
  StageF -.->|small patches| StageC

  classDef stage fill:#e8f0ff,stroke:#3a5,stroke-width:2px
  class StageA,StageB,StageC,StageD,StageE,StageF stage
```

---

## §3 · Stage A · Intent & Type Selection

```mermaid
graph TD
  A_Start([Stage A enters]) --> E01[E01 Stethoscope<br/>capture intent + raw-material type]
  E01 -->|sufficiency >=70%| E02[E02 Surveyor<br/>tier + engine count]
  E01 -->|sufficiency 50-69%| MVP[MVP Mode]
  E01 -->|sufficiency <50%| Halt[Halt + clarify]

  MVP --> E02
  E02 --> AP55{AP-55<br/>dual criteria}
  AP55 -->|pass| StageB_in([→ Stage B])
  AP55 -->|fail vote >=2| Downgrade[Downgrade tier 1 step]
  Downgrade --> StageB_in
  AP55 -->|red-line R1/R2| Refuse[Refuse Skill<br/>recommend Prompt]
  Halt --> Wait([Wait for user])
  Refuse --> Wait

  classDef halt fill:#fdd,stroke:#a00
  class Halt,Refuse halt
```

**Narration**:
- **E01 Stethoscope**: Captures Q1-Q4 intent. Classifies raw material. Computes sufficiency score.
- **E02 Surveyor**: Selects paradigm from `shared/architecture-gallery.md`. Picks engine count from {3,5,7,9,12+}. Runs AP-55 dual-criteria self-check.
- **AP-55 enforcement**: 2+ vote-layer failures → downgrade one tier. Red-line failures → refuse and recommend Prompt instead.

---

## §4 · Stage B · Production

```mermaid
graph TD
  B_Start([Stage B enters]) --> E03_Pass1[E03 Pass 1<br/>Skeleton-first]
  E03_Pass1 --> E03_Pass2[E03 Pass 2<br/>Master crystallization]
  E03_Pass2 --> E03_Pass3[E03 Pass 3<br/>Engine modules]
  E03_Pass3 --> E03_Pass4[E03 Pass 4<br/>Shared + references]
  E03_Pass4 --> E03_Pass5[E03 Pass 5<br/>Cross-ref verify]
  E03_Pass5 --> E09[E09 Register<br/>R1-R5 coherence pass]
  E09 --> StageC_in([→ Stage C])

  classDef pass fill:#e0ffe0
  class E03_Pass1,E03_Pass2,E03_Pass3,E03_Pass4,E03_Pass5,E09 pass
```

**Narration**:
- **E03 5-Pass**: Skeleton first (all stubs created before any content); master before engines; engines before shared; cross-references verified last.
- **E09 Register**: Enforces 70/30 register rule. Scans for pollution words. Loads only the chapter for the active register from `references/register-glossary.md` (chapter-loading discipline).

---

## §5 · Stage C · Audit & Court (with AP-56 Barrier)

```mermaid
graph TD
  C_Start([Stage C enters]) --> Phase1[Phase 1 · Static<br/>self_audit.py + calculate_sqs_score.py]
  Phase1 --> Phase2[Phase 2 · Live<br/>semantic AP scan + E10 court]
  Phase2 --> Phase3[Phase 3 · Verdict<br/>commit independently]

  Phase3 ==>|⚠️ AP-56 BARRIER<br/>verdict must commit first| Phase4[Phase 4 · Historical<br/>archive consulted post-verdict]

  Phase4 --> Decide{Card distribution?}
  Decide -->|3+ red| Block[BLOCK<br/>rebuild required]
  Decide -->|all green<br/>on non-trivial Skill| StrictMode[AP-53 strict mode<br/>re-run with sharper questioning]
  Decide -->|>=1 yellow<br/>or sharp critique| StageD_in([→ Stage D])

  StrictMode --> Phase2
  Block --> Restart([Restart M3])

  classDef ap56 stroke:#a00,stroke-width:3px,color:#a00
  classDef strict fill:#ffe
  class Phase3,Phase4 ap56
  class StrictMode strict
```

**Narration**:
- **Phase 1 (Static)**: Mechanical scripts compute D1-D9; D10 placeholder = 5.
- **Phase 2 (Live)**: Semantic AP scan + E10 Strategic Court convenes (7 seats: Jobs/Bezos/Munger/Linus/Naval/Drucker + Carmack mobile).
- **AP-56 Barrier**: Phase 3 verdict MUST commit before Phase 4 historical files open. This is non-negotiable; the barrier is procedural.
- **AP-53 strict mode**: If court returns all-green on a non-trivial Skill — re-run. Honest reservation must be preserved.
- **Card priority > score**: 3+ red cards = BLOCK regardless of D1-D9 total.

---

## §6 · Stage D · Delivery

```mermaid
graph TD
  D_Start([Stage D enters]) --> Tier[Determine tier:<br/>Lite/Standard/Pro]
  Tier --> E04_Gate1[E04 Gate 1<br/>Required tier files]
  E04_Gate1 --> E04_Gate2[E04 Gate 2<br/>P0 AP scan]
  E04_Gate2 --> E04_Gate3[E04 Gate 3<br/>Format + style]
  E04_Gate3 --> E04_Gate4[E04 Gate 4<br/>L1/L2/L3 packaging]
  E04_Gate4 --> Ship([Shipped .skill])

  E04_Gate2 -.->|P0 found| Return[Return to engine]
  Return -.-> E03_or_E09[E03 or E09 fix]

  classDef gate fill:#dff
  class E04_Gate1,E04_Gate2,E04_Gate3,E04_Gate4 gate
```

**Narration**:
- **Tier determination**: Lite (sufficiency <70%, time-pressured) / Standard (default) / Pro (regulated, high-stakes).
- **E04 4 Gates**: Required tier loaded → P0 scan clean → format compliant → L1/L2/L3 packaging.
- **L1**: self_audit.py exit code 0.
- **L2**: V1-V8 structural verification (SKILL.md / README / LICENSE / required tier / frontmatter / scripts / evals exclusion / engines).
- **L3**: byte-level ZIP magic + `.skill` suffix.

---

## §7 · Stage E · M4 Diagnose Detail

See [`M4-diagnose-flow.md`](./M4-diagnose-flow.md) for the full M4 workflow with AP-56 barrier emphasis.

---

## §8 · Stage F · M7 Precision Detail

See [`M7-precision-flow.md`](./M7-precision-flow.md) for the M7 workflow with AP-58 cooldown protocol.

---

## §9 · Output Milestones

```
Stage A complete  → Intent captured, paradigm + tier locked
Stage B complete  → All files written, register-coherent
Stage C complete  → Quality verdict committed (Pass / Block / Rebuild)
Stage D complete  → .skill file shipped, L1/L2/L3 verified

Compliance trace at each stage captures decisions; full trace lives in
the produced Skill's QUALITY-AUDIT.md.
```

---

## §10 · Failure Modes & Loopbacks

| Failure | Where | Recovery |
|---------|-------|----------|
| Sufficiency <50% | Stage A | Halt; request clarification (max 3 questions) |
| AP-55 vote fails | Stage A | Downgrade tier; communicate to user |
| AP-55 red-line fails | Stage A | Refuse; recommend Prompt instead |
| Pass 5 cross-ref fails | Stage B | Fix references or stubs |
| P0 scan fires | Stage C / D | Return to responsible engine |
| AP-56 barrier crossed | Stage C | Discard diagnosis; restart Phase 1 |
| 3+ red cards | Stage C | BLOCK; trigger M3 Rebuild |
| AP-58 ≥3 structural changes | M7 only | 24h cooldown |
| L3 byte-magic mismatch | Stage D | Rebuild ZIP; investigate packager |

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：流程层 · workflows/full-pipeline　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need M1 detail | → [`./M1-create-flow.md`](./M1-create-flow.md) |
| Need M4 detail (AP-56 protocol) | → [`./M4-diagnose-flow.md`](./M4-diagnose-flow.md) |
| Need M7 detail (AP-58 protocol) | → [`./M7-precision-flow.md`](./M7-precision-flow.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

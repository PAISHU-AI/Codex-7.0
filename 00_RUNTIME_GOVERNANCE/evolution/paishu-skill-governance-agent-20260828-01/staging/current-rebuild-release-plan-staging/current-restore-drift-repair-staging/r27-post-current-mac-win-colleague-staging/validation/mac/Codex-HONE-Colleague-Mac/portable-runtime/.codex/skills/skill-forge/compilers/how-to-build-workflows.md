# How to Build Workflows · Mermaid End-to-End Flow Compilation Spec

> **Role**: Recipe for compiling files in `workflows/` — the **end-to-end visual pipeline** layer. Workflows show how engines / shared / mechanisms compose into a complete mode execution. They are diagrams with narration, not narration with diagrams.
>
> **Read order**: On-demand · loaded when user needs end-to-end visualization of a mode.

---

## §1 · What a Workflow File Is

```
A workflow file = one mode's end-to-end execution visualization

  ✓ Mermaid diagram(s) showing engine flow
  ✓ Narration explaining each diagram node
  ✓ Decision points clearly marked
  ✓ Failure / loopback paths included
  ✓ Output milestones noted

  ✗ Static text-only descriptions       → goes in master SKILL.md
  ✗ Method documentation                 → engines/ or compilers/
  ✗ Per-step rules                        → relevant engine's own file
```

The defining test: **does this file primarily communicate via Mermaid diagrams?** If yes — workflow. If diagrams are auxiliary — wrong location.

---

## §2 · The Standard workflows/ Set

```
workflows/
├── full-pipeline.md          ← End-to-end overview, all modes
├── M1-create-flow.md         ← M1 detail
├── M3-rebuild-flow.md        ← M3 detail
├── M4-diagnose-flow.md       ← M4 detail (includes AP-56 isolation protocol)
├── M7-precision-flow.md      ← M7 detail (includes AP-58 cooldown)
└── M8-test-optimize-flow.md  ← M8a + M8b combined
```

M2 Upgrade and M5 Debug usually don't get standalone workflow files (they're simple enough for the master's decision tree). If a mode is complex enough to need a detailed diagram → make a workflow file.

---

## §3 · The Workflow File Pattern

```markdown
# {Mode} Workflow · {Title}

> Role: End-to-end visualization for {Mode}
> When to consult: When you want to see the full pipeline for {Mode}

## §1 · Mode Overview
[1-paragraph summary of what this mode does end-to-end]

## §2 · The Main Diagram
\`\`\`mermaid
graph TD
  Start([User Request]) --> E01[E01: Stethoscope]
  E01 -->|sufficiency ≥70%| E02[E02: Surveyor]
  E01 -->|sufficiency <50%| Halt[Request Clarification]
  E02 --> ...
\`\`\`

## §3 · Node-by-Node Narration
[For each numbered node in the diagram, 1-3 sentences explaining what happens there]

## §4 · Decision Points
[Each branching node: condition, outcomes, anti-pattern triggered if mis-routed]

## §5 · Failure Modes & Loopbacks
[Diagrams or table showing failure recovery paths]

## §6 · Output Milestones
[What artifacts exist at each major stage]

[Version + License + 📍 Next-Read]
```

---

## §4 · Mermaid Syntax Conventions

```
Node types:
  ([Round]) = start / end nodes
  [Square]   = engine / process steps
  {Diamond}  = decision points
  [/Parallelogram/] = input / output artifacts

Edge labels:
  -->|condition| = labeled transition
  -.->|warning| = soft / advisory path
  ==>|critical| = hard / mandatory path

Color hints (for renderers that support):
  classDef block fill:#fdd
  classDef pass fill:#dfd
  classDef warn fill:#ffd
  class Halt block
```

**Hard rule**: a single Mermaid diagram should have **≤ 12 nodes**. If more — split into a master diagram + sub-diagrams.

---

## §5 · Multi-Diagram Composition

For complex modes (M1, M3), split into multiple linked diagrams:

```markdown
## §2 · Overview Diagram
\`\`\`mermaid
graph LR
  Start --> Stage1[Intent & Type]
  Stage1 --> Stage2[Content Production]
  Stage2 --> Stage3[Quality & Delivery]
\`\`\`

## §3 · Stage 1 Detail · Intent & Type Selection
\`\`\`mermaid
graph TD
  E01 --> E02
  E02 --> AP55_check{AP-55 dual criteria}
  AP55_check -->|pass| Continue
  AP55_check -->|fail| Downgrade[Engine count downgrade]
\`\`\`

## §4 · Stage 2 Detail · Content Production
[Another diagram zoom-in]
```

Each detail diagram covers ONE box from the overview. The user can navigate top-down.

---

## §6 · The AP-56 / AP-58 Embeddings

Workflows for M4 (diagnose) and M7 (precision) MUST embed their critical anti-pattern protocols visually:

```
M4 Workflow MUST show:
  Step 1: Run scripts/self_audit.py (static)
  Step 2: Run scripts/calculate_sqs_score.py (static)
  Step 3: Run E10 LIVE (NO history reference)
  Step 4: Form INDEPENDENT verdict
  ─ ─ ─ Visual barrier ─ ─ ─
  Step 5: ONLY THEN consult quality-audit-archive.md

M7 Workflow MUST show:
  Structural change counter
  If counter ≥ 3 → 24h cooldown branch
  Cooldown branch leads to reverse-justification phase
```

These visual embeddings make the safety protocols enforceable at a glance.

---

## §7 · Narration Pattern

Each diagram node gets 1-3 sentences in §3:

```markdown
### E01 · Stethoscope
Input: user's raw request. Outputs: intent (literal vs deep), raw-material type,
sufficiency verdict. If sufficiency < 50%, halts pipeline and requests up to 3
clarification questions before proceeding.

### E02 · Surveyor
Input: E01's output. Selects architecture tier and engine count, runs AP-55
dual-criteria self-check. If AP-55 fires → downgrade tier before proceeding.
```

Narration must include: input / output / decision condition (if any) / failure mode (if any).

---

## §8 · Length Guidelines

| Workflow file | Target lines |
|---------------|--------------|
| full-pipeline.md (overview, multi-diagram) | 150-220 |
| Per-mode workflow (M1/M3/M4/M7/M8) | 100-180 |

Workflows tend shorter than engines/compilers because Mermaid is compact.

---

## §9 · Common Failures

| Failure | AP | Fix |
|---------|----|----|
| Diagram has > 12 nodes | AP-22 (P1, Mermaid abuse derivative) | Split into overview + detail diagrams |
| No narration accompanying diagrams | AP-22 (raw diagram dump) | Add §3 node-by-node narration |
| AP-56 isolation not shown in M4 workflow | AP-56 (P0) ambient risk | Add visual barrier between independent verdict and history consult |
| AP-58 cooldown not shown in M7 workflow | AP-58 (P1) ambient risk | Add structural-change counter + cooldown branch |
| Failure paths missing | (incomplete) | Add §5 failure modes & loopbacks |

---

## §10 · Self-Check Before Handoff

```
☐ At least one Mermaid diagram present
☐ Diagrams ≤ 12 nodes each (split if not)
☐ Every diagram node has §3 narration
☐ Decision points clearly marked (diamond syntax)
☐ Failure paths included (§5)
☐ Output milestones noted (§6)
☐ M4 workflow has AP-56 isolation visual
☐ M7 workflow has AP-58 cooldown visual
☐ 📍 Next-Read · 下一步 v2 footer (🧭 breadcrumb + 契约回执 + ≤4 trail; AP-59/62)
```

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/how-to-build-workflows　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Building M1 workflow specifically | → `workflows/M1-create-flow.md` (Phase 6) |
| Need engine details a workflow node references | → corresponding `engines/eXX-*.md` |
| Need AP-56 / AP-58 protocol details | → `shared/anti-patterns.md` |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

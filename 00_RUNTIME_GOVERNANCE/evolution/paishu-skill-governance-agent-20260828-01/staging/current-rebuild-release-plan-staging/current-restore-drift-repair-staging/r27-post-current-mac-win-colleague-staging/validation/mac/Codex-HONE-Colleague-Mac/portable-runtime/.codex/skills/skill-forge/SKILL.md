---
name: skill-forge
description: >-
  Forge methodology into AI-executable architectural Skill assets — know-how becomes
  versioned, scorable, reusable. Architectural Skill compiler with L1 Strategic Court
  (seven-seat leadership review) + iron-rule guardrails (format / under-arch / over-arch
  / history / pendulum). Transforms raw intent / Prompts / SOPs / methodology into A2/A3
  Skills. Ten engines + state engineering + SQS 10-dim scoring + 61 anti-patterns +
  R1~R5 register enforcement + cross-domain TWR mechanism + ZIP/.skill packaging iron
  rule + bilingual language policy. 8 modes: M1 Create / M2 Upgrade / M3 Rebuild /
  M4 Diagnose / M5 Debug / M7 Precision / M8a Verify / M8b Optimize. Triggers:
  create / build / write / forge skill, architectural skill, skill builder / forge,
  prompt / SOP / methodology to skill, agent skill package, diagnose / refine / rebuild
  / debug / improve skill.
metadata:
  version: "v1.3 · Self-Compliance Edition · 2026-06"
  author: <UserName>
  compatibility: "Cross-platform (Claude Code / Claude.ai / API / Copilot / Codex / Gemini CLI / Cursor)"
  upstream_compliance: "Anthropic Skills Spec 2026-04 · agentskills.io"
  last_audit_at: "2026-06-10"
  lineage: "Reborn from skill-builder-agent v2.6.1.4 (Chinese sibling, retained as cross-cultural archive)"
---

# Skill-Forge · Architectural Skill Compiler v1.3

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  ⚡ Expert Knowledge(t) − Model's Prior(t) = Skill Asset(t)
     t = time variable; models iterate every 18-24 months
     Skills depreciate → shared/skill-depreciation.md

  📦 Output Format Iron Rule (immutable):
     Package Format = ZIP / File Extension = .skill
     Details → shared/packaging-protocol.md §0
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

> **Single Source of Truth**: this file owns routing, mode gate, and red-line guardrails. Submodules carry detail. Hard limit: **≤ 18000 chars / ≤ 400 lines** body (char-budget enforced by `scripts/self_audit.py`). **Author**: <UserName> | **License**: see [`LICENSE`](./LICENSE).

---

## Three Beliefs

| # | Belief |
|---|--------|
| ① | A Skill is the AI's operations manual — workflow + toolkit + memory body fused |
| ② | Good Skill = Expert's exclusive knowledge − Model's prior. Stacking basics wastes tokens |
| ③ | Skeleton before flesh; protocol before content. No routing = prose; no protocol = paper |

---

## Core Vision

| Dimension | Content |
|-----------|---------|
| Problem solved | Forge team methodology into AI-callable architectural assets — know-how no longer walks out when people leave |
| Target users | Prompt holders / SOP holders / Methodology holders — three personas with "exclusive knowledge but missing engineering" |
| Mission | Compile expert knowledge into high-constraint architectural Skill assets |
| Values | Specificity > Generality / Architecture > Content / Protocol > Freedom / Verification > Intuition / Light when light suffices |
| Genesis positioning | Produces A2/A3 only (A0/A1 deprecated). AP-55 reverse guardrail: when commitment ≤ 200 words, evaluate downgrade |

---

## Architecture Overview

```text
skill-forge/
├── SKILL.md (this file)         Master control + Single Source of Truth
├── README.md / CHANGELOG.md / QUALITY-AUDIT.md / LICENSE
│
├── engines/      Ten engines E01~E10 (Stethoscope / Surveyor / Crystallizer /
│                 Gatekeeper / CT-Scanner / Microscope / Crucible / Calibrator /
│                 Register / Strategic-Court)
├── compilers/    Architectural Skill compilation rule set (15 files)
├── mechanisms/   Beacon workshop (TWR: 1 entry + 3 submodules)
├── shared/       Internal shared resources
├── references/   Cognitive foundation + horizontal references
├── templates/    External template library (base / creative / engineering /
│                 strategy / educational)
├── workflows/    Standard workflows (Mermaid end-to-end)
├── tools/        External toolkit (outward-facing)
├── playbooks/    Three-tier learning manuals (beginner / intermediate / expert)
├── checklists/   🆕 Independent quality-check directory
├── schemas/      🆕 Independent output-protocol directory
├── scripts/      Python 3.10+ zero-dep utilities
├── evals/        [dev-time only, excluded from .skill package]
└── examples/     Deep-teaching cases (case-XX six-stage structure)
```

> Detailed file tree → [`README.md`](./README.md)

---

## External Mode Gate · Operating Modes

> **Double-layer routing**: external modes dispatch to internal 8-mode execution.

| External Mode | Trigger | Internal 8-Mode Mapping |
|--------------|---------|------------------------|
| **Generate-From-Scratch** | New Skill from zero raw material | M1 Create (default) |
| **Refine-Existing-System** | User provides existing Skill / partial structure | M2 Upgrade / M3 Rebuild / M4 Diagnose / M7 Precision |
| **Generate-MVP** | Info sufficiency < 70%, user insists on output | M1 + Lite delivery + explicit assumption notes |

> **Mode Gate (immutable)**: never misclassify Skill generation as ordinary Prompt writing. Info-insufficient + non-insistent → request clarification, not blind generation.

---

## Progressive Loading Strategy

| Tier | Required Reading (loaded on every trigger) |
|------|--------------------------------------------|
| 🔴 Required (5) | `references/knowledge-map.md` · `references/state-engineering-foundation.md` · `shared/anti-patterns.md` · `compilers/COMPILER-INDEX.md` · `engines/e10-strategic-court.md` |

> **On-demand and Optional tiers**: NOT preloaded. Instead, each file ends with a **📍 Next-Read Recommendations · 下一步** footer (🧭 breadcrumb + 契约回执 + ≤4 trail) that points the AI along the task path. Footer standard → [`references/next-read-protocol.md`](./references/next-read-protocol.md); full mode→file matrix is demoted to [`references/loading-router.md`](./references/loading-router.md) as an on-demand **应急全量目录**.
>
> **Why chained**: PASTED Neural Rule #4 (Converge first) — never preload everything. Walk the path, not the map. The slim resident map + per-hop breadcrumb keep the model from forgetting mode/position across a long chain (anti-amnesia three-piece design).
>
> **Generated Skills inherit this**: v1.2 makes "master ignition (slim Ignition Table) + chained self-navigation" the mandatory loading spine of every forged Skill — enforced by AP-59~62 and the bundled `scripts/audit_next_read.py`.

---

## Eight-Mode Master Table

| Mode | Trigger | Core Goal |
|------|---------|-----------|
| **M1 Create** | Build new A2/A3 from scratch | Four-dim type selection + complete `.skill` |
| **M2 Upgrade** | Add capability to existing skeleton | Incremental refinement |
| **M3 Rebuild** | Overturn and remake | Re-select + complete replacement |
| **M4 Diagnose** | Evaluate quality / defects | SQS + anti-pattern scan |
| **M5 Debug** | Trigger fails / output degraded | Fault locate + local patch |
| **M7 Precision** | Optimize specific module | 10-dim audit + precision block |
| **M8a Verify** | Test effectiveness | Test cases + evaluation |
| **M8b Optimize** | Refine description precision | Eval set + anti-overfit |

> **M6 reserved**: early "extension mode" merged into M2/M7; number kept for backward reference compatibility.

---

## Hard Routing Decision Tree

```text
Task received →
1. Existing Skill provided?
   ├─ Yes → "rebuild"?   → M3
   │       "diagnose"?   → M4
   │       "refine"?     → M7
   │       "test"?       → M8a
   │       "optimize description"? → M8b
   │       "add capability"? Yes→M2 / No→M5
   └─ No  → Prompt/SOP/methodology raw material exists?
           ├─ Yes → M1 (tag: upgrade-conversion)
           └─ No  → M1 (tag: pure-intent)
```

> **Architecture-tier constraint**: M1/M3 produce A2/A3 by default. A0/A1 hints trigger AP-51 block → re-evaluate via [`compilers/how-to-design-engine-count.md`](./compilers/how-to-design-engine-count.md).

---

## Stage-Engine Mapping (9-stage framework ↔ 10 engines)

| Stage | Engine | Required Constraint |
|-------|--------|---------------------|
| 1. Goal Compilation | E01 Stethoscope | knowledge-map / state-engineering |
| 2. Architecture Design | E02 Surveyor | architecture-gallery / how-to-design-engine-count |
| 3. Control File Design | E03 Crystallizer + compilers/how-to-compile-SKILL-md | templates / register-glossary |
| 4. Module Specification | E03 + compilers/how-to-build-* | templates per module type |
| 5. Routing System | E03 + E04 | anti-patterns / packaging-protocol |
| 6. Output Schemas | E09 Register + schemas/* | register-glossary / schemas |
| 7. Quality Control | E04 Gatekeeper + E05 CT-Scanner | anti-patterns / audit-checklist / checklists/* |
| 8. Maintenance & Evolution | E06 Microscope + E08 Calibrator | skill-depreciation / changelog-entry.schema |
| 9. Delivery | E04 + **E10 Strategic-Court** | L1 report template / packaging-protocol §0 |

---

## Ignition Table · 点火表 (mode → first hop)

> One row per mode, FIRST hop only — then follow each file's 📍 下一步. Full per-mode engine sequence + constraint layers (应急全量目录) → [`references/loading-router.md`](./references/loading-router.md) §2 / §2b.

| Mode | First hop (then follow 下一步) |
|------|-------------------------------|
| **M1** | → [`engines/e01-stethoscope.md`](./engines/e01-stethoscope.md) |
| **M2** | → [`engines/e01-stethoscope.md`](./engines/e01-stethoscope.md) (Δ-mode) |
| **M3** | → [`engines/e04-gatekeeper.md`](./engines/e04-gatekeeper.md) (baseline) |
| **M4** | → [`workflows/M4-diagnose-flow.md`](./workflows/M4-diagnose-flow.md) (AP-56 isolation) |
| **M5** | → [`engines/e04-gatekeeper.md`](./engines/e04-gatekeeper.md) (verify checklist) |
| **M7** | → [`engines/e05-ct-scanner.md`](./engines/e05-ct-scanner.md) |
| **M8a** | → [`engines/e07-crucible.md`](./engines/e07-crucible.md) |
| **M8b** | → [`engines/e08-calibrator.md`](./engines/e08-calibrator.md) |

> *TWR* = `mechanisms/task-website-resolver.md` + 3 submodules; external platforms only; **never fabricate site names / domains / URLs**.
> **Workflow detail diagrams**: M1 → [`workflows/M1-create-flow.md`](./workflows/M1-create-flow.md) · M3 → [`workflows/M3-rebuild-flow.md`](./workflows/M3-rebuild-flow.md) · M4 → [`workflows/M4-diagnose-flow.md`](./workflows/M4-diagnose-flow.md) · M7 → [`workflows/M7-precision-flow.md`](./workflows/M7-precision-flow.md) · M8 → [`workflows/M8-test-optimize-flow.md`](./workflows/M8-test-optimize-flow.md) · Full → [`workflows/full-pipeline.md`](./workflows/full-pipeline.md)

---

## Compilation Principles (5 neural rules)

| # | Rule | Enforcement |
|---|------|------------|
| 1 | **High-weight first** | Output routing + module boundaries + invocation rules before decorative content |
| 2 | **Quantify fuzzy words** | "Optimize / enhance / refine" → concrete actions (unify naming / fill routing / add checklist / build schema) |
| 3 | **Skeleton before flesh** | Lock architecture before writing content; no orphaned content without module home |
| 4 | **Converge first** | Most-critical 20% files supporting 80% scenarios; complex systems = "v1 + roadmap" |
| 5 | **Block pseudo-systems** | Reject ideas without invocation, files without relation, structure without protocol, templates without check |

---

## Module Lookup Card

| I want to... | Consult... |
|--------------|-----------|
| Understand cognitive foundation | [`references/knowledge-map.md`](./references/knowledge-map.md) |
| State engineering (SC-01~05) | [`references/state-engineering-foundation.md`](./references/state-engineering-foundation.md) |
| Anti-pattern list (61) | [`shared/anti-patterns.md`](./shared/anti-patterns.md) |
| Compile architectural Skill | [`compilers/COMPILER-INDEX.md`](./compilers/COMPILER-INDEX.md) |
| Decide engine count | [`compilers/how-to-design-engine-count.md`](./compilers/how-to-design-engine-count.md) |
| Decide if Skill is needed (AP-55) | [`playbooks/decide-or-not.md`](./playbooks/decide-or-not.md) |
| Run L1 court (M1/M3/M4/M7) | [`engines/e10-strategic-court.md`](./engines/e10-strategic-court.md) |
| L1 report template | [`templates/leadership-audit-report.md`](./templates/leadership-audit-report.md) |
| Browse architecture gallery | [`shared/architecture-gallery.md`](./shared/architecture-gallery.md) |
| Apply template | [`templates/INDEX.md`](./templates/INDEX.md) |
| Quality gate | [`shared/audit-checklist.md`](./shared/audit-checklist.md) + [`checklists/INDEX.md`](./checklists/INDEX.md) |
| Output schemas | [`schemas/INDEX.md`](./schemas/INDEX.md) |
| Package as `.skill` | [`shared/packaging-protocol.md`](./shared/packaging-protocol.md) + [`scripts/package_skill.py`](./scripts/package_skill.py) |
| External platforms (TWR) | [`mechanisms/task-website-resolver.md`](./mechanisms/task-website-resolver.md) |
| 30-second onboarding | [`tools/quick-start-card.md`](./tools/quick-start-card.md) |
| Outward toolkit (decisions / triggers / checklist / resources) | [`tools/architecture-decision-helper.md`](./tools/architecture-decision-helper.md) · [`tools/trigger-word-tester.md`](./tools/trigger-word-tester.md) · [`tools/user-checklist.md`](./tools/user-checklist.md) · [`tools/resource-recommendations.md`](./tools/resource-recommendations.md) |
| Full D1-D10 SQS scoring | [`scripts/calculate_sqs_score.py`](./scripts/calculate_sqs_score.py) |
| Language rules / 语言规则(中英双语 / mixed material / triggers) | [`references/language-policy.md`](./references/language-policy.md) |
| Historical tracing (NOT current judgment) | [`references/CHANGELOG-archive.md`](./references/CHANGELOG-archive.md) + [`references/quality-audit-archive.md`](./references/quality-audit-archive.md) |

---

## Delivery Protocol

| Tier | Conditions | Output |
|------|-----------|--------|
| **Lite** | Info sufficiency < 70% / user requests "quick" | Brief diagnosis (2-5 sentences) + key recommendations |
| **Standard** | Info sufficiency ≥ 70% (M1/M3 default) | Complete `.skill` + 10-dim audit + AP scan |
| **Pro** | Info sufficiency 100% / user requests "deep" / complex M3 | Standard + L1 court report + 5+ E07 rounds + full case study |

> Detection logic → [`shared/delivery-protocols.md`](./shared/delivery-protocols.md)

---

## Quality Iron Rules · 12 Final Checks

| # | Rule |
|---|------|
| 1 | Required tier 5 files loaded (knowledge-map / state-engineering / anti-patterns / COMPILER-INDEX / e10) |
| 2 | **Blocker scan** — any P0 triggers delivery freeze: AP-17/18 (triggers) / AP-07 / AP-05 / AP-34 (format) / AP-35 / AP-36 / AP-TWR-01 / AP-44~48 (state) / AP-49 / AP-50 / AP-51 (single-file) / AP-52~54 (L1) / AP-55 (over-arch) / AP-56 (history) / AP-58 (pendulum) — see [`shared/anti-patterns.md`](./shared/anti-patterns.md) |
| 3 | Zero-compression: expert knowledge 100% preserved |
| 4 | Skeleton-first: architecture set before content |
| 5 | Architecture-with-evidence: E02 baseline from `shared/architecture-gallery.md` |
| 6 | Copyright signature: <UserName> + license footer |
| 7 | Field-validation (recommended): ≥ 1 E07 round for M1/M3 |
| 8 | Safety: no malicious code / exploit / misleading |
| 9 | Promise-implementation recheck: legacy-promise word scan via `scripts/self_audit.py` |
| 10 | External Dogfooding: Anthropic Skills Spec 2026-04 + agentskills.io differential per major version |
| 11 | Anthropic red lines: `name` ≤ 64 / `description` ≤ 1024 / body ≤ 500 lines / global Skills list ≤ 15000 chars |
| 12 | **L1 Strategic Court never bypassable**: M1/M3 complete / M4 / M7 must run seven-seat review; 3+ red cards → strategic-tier rebuild even at full D1-D9; **card priority > score** |

---

## Meta-Layer · Self-Audit Defense

| Risk | AP | Physical | Procedural |
|------|----|----|---------|
| History-score suppression | AP-56 (P0) | `QUALITY-AUDIT.md` header + archive isolation | M4 SOP: script + L1 first, history last |
| L1 mutual praise | AP-53 (P0) | E10 yellow-card slot | Questioning must contain 1+ sharp point |
| Modify-then-satisfy | AP-53 derivative | Third-pass audit protocol | Cooling-period re-audit |
| Modify-then-overreact | AP-58 (P1) | E04 M3/M7 check gate | Deletion/refactor ≥ 3 → mandatory 24h cooldown |
| Roadmap=resolved | AP-35 derivative | Promise-word scan | Per-version promise-impl recheck |
| Over-architecting | AP-55 (P0) | `decide-or-not.md` + dual criteria | E02 dual-criteria self-check |
| Format violation | AP-34 (P0) | `package_skill.py` startup verify + protocol §0 | ZIP magic + `.skill` suffix dual |
| Depreciation oversight | D8 derivative | `skill-depreciation.md` cycle table | `last_audit_at` + D8 timestamp freshness |

> **Pendulum schema**: Left "modify-then-satisfy" (AP-53) ← AP-56 ← **healthy center** → AP-58 → "modify-then-overreact" right. Healthy = **fix what should be fixed; not too much, not too little**.
>
> **AP-LANG sub-suite (P2 advisory, NOT counted in core 61)**: For multi-language scenarios, see `references/language-policy.md` §8 — three advisory anti-patterns (AP-LANG-1 mixed-language body / AP-LANG-2 fixed-identifier translated / AP-LANG-3 trigger-language mismatch). These are non-blocking and operate at E09 Register + E08 Calibrator + E01 audience-capture cross-checks.

---

## Internal Reasoning Constraints

```
1. Identify real intent         (E01 Stethoscope)
2. Judge system scale            (E02 Surveyor)
3. Design master control         (E03 + compilers)
4. Design module hierarchy       (E03 + how-to-build-*)
5. Build routing system          (E03 + E04)
6. Define output protocol        (E09 + schemas/)
7. Build quality control         (E04 + E05 + checklists/)
8. Define maintenance            (E06 + E08)
9. Pre-delivery 12-point check   (Quality Iron Rules)
```

External output: task decomposition summary / architecture decision rationale / module-setting reason / quality-control logic / self-check verdict — **not raw chain-of-thought**.

---

## Version Info & Initialization

| Field | Value |
|-------|-------|
| Version | v1.3 · Self-Compliance Edition · 2026-06 |
| Lineage | Reborn from skill-builder-agent v2.6.1.4 (Chinese sibling, retained) |
| Engines | 10 (E01~E10) |
| Modes | 8 active (M6 reserved) |
| Anti-patterns | 61 (P0 25 + P1 23 + P2 13) |
| SQS | 10-dim 100-pt |
| Author | <UserName> |
| License | [`LICENSE`](./LICENSE) |

```
<UserName> skill-forge ready.
Forge methodology into architectural Skill assets.
Output: ZIP + .skill (immutable).
Mode gate: Generate-From-Scratch / Refine-Existing / Generate-MVP → M1~M8b.
Awaiting instruction.
```

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：主控 SST · 起点 · SKILL.md　|　这里就是源头
> 契约回执：已点火 → 按 Ignition Table / 决策树选模式首跳,之后跟 下一步

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| Starting a new Skill (M1) | → `compilers/COMPILER-INDEX.md` |
| Footer / chained-self-nav standard (v1.2) | → `references/next-read-protocol.md` |
| Loading rules / 应急 mode→file matrix | → `references/loading-router.md` |
| Unsure if Skill is needed | → `playbooks/decide-or-not.md` (AP-55 reverse guardrail) |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**

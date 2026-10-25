# E04 · Gatekeeper — Quality-Delivery Engine

> **Role**: The last line of defense before any output ships. Runs the 12 Final Checks, scans 61 anti-patterns, executes the ZIP+`.skill` packaging protocol, and enforces AP-58 pendulum guardrails. Nothing leaves skill-forge without E04's stamp.
>
> **Read order**: On-demand · runs in M1 / M2 / M3 (delivery gate) + M5 (verification mode) + post-rebuild in M3 / M7.
>
> **Stage-Engine Mapping**: Implements PASTED Stages 5, 7, 9 (Routing closure + Quality Control + Delivery).

---

## §1 · Engine Position

```
E03 → E09 → E04 Gatekeeper → E10 → [packaging] → user

E04 sits between content production (E03/E09) and strategic audit (E10). It is
the FACTUAL quality gate (technical 9 dimensions); E10 is the STRATEGIC quality
gate (dimension 10 = direction). Both must pass before delivery.
```

E04 is also the engine called in M3-rebuild and M7-precision **as a baseline reader** — it audits the existing Skill before E02/E05 reshape it.

---

## §2 · Core Responsibilities

| # | Responsibility | Output artifact |
|---|---------------|-----------------|
| 1 | **Gate 1 — 12 Final Checks** | Pass/fail table over the Quality Iron Rules |
| 2 | **Gate 2 — Anti-pattern scan** | 61-item AP scan; any P0 hit = delivery freeze |
| 3 | **Gate 3 — AP-58 pendulum check** | M3/M7-specific over-correction audit |
| 4 | **Gate 4 — Packaging protocol** | ZIP + `.skill` execution per `shared/packaging-protocol.md` §0 |
| 5 | **Delivery routing** | Lite / Standard / Pro tier verdict + card-priority handoff to E10 |

---

## §3 · Input / Output Contract

**Input**: full file set from E03 → E09 (M1/M3 path), or an existing Skill as baseline target (M3/M7 baseline-reader role).

**Output schema**:

```yaml
e04_output:
  gate_verdicts: { gate1: pass|fail, gate2: pass|freeze, gate3: pass|cooldown, gate4: pass|fail }
  blocker_hits: [AP-XX, ...]
  delivery_tier: "Lite | Standard | Pro"
  package_artifact: "path/to/{name}.skill | null"
```

**Side-effects**: produces the `.skill` package (Gate 4); freezes delivery on P0 blockers.

---

## §4 · The Four Gates

E04 runs four sequential gates. Failure at any gate halts the pipeline.

| Gate | What it checks | Failure action |
|------|----------------|----------------|
| **G1. Final Check (12 items)** | Required tier loaded / Blocker scan / zero-compression / skeleton-first / architecture-evidence / signature / safety / promise-impl recheck / external dogfooding / Anthropic red lines / L1 court mandatory | Halt; return to responsible engine |
| **G2. Anti-Pattern Scan (61 items)** | P0 → block / P1 → warn / P2 → suggest | P0 = block; P1 logged; P2 advisory |
| **G3. AP-58 Pendulum Check (M3/M7 only)** | Has the precision/rebuild caused ≥ 3 deletions or structural changes? | If yes → mandatory 24h cooldown + re-review |
| **G4. Packaging Protocol** | ZIP magic + `.skill` extension + L1-L3 defense chain | If any fails → block packaging |

---

## §5 · Gate 1 · The 12 Final Checks (full table)

```
Run before every M1/M2/M3 delivery. Any failure aborts.
```

| # | Check | Pass criterion |
|---|-------|---------------|
| 1 | Required tier 5 files loaded | knowledge-map / state-engineering / anti-patterns / COMPILER-INDEX / e10 all referenced |
| 2 | **P0 Blocker scan** | Zero P0 anti-patterns triggered |
| 3 | Zero-compression | Expert knowledge from E01 inventory preserved 100% |
| 4 | Skeleton-first discipline | All cross-references resolve |
| 5 | Architecture-with-evidence | E02 selected from `architecture-gallery.md`, recorded |
| 6 | Copyright signature | <UserName> + license footer on every file |
| 7 | Field validation | M1/M3 ran ≥ 1 E07 round (recommended; warns if skipped) |
| 8 | Safety | No malicious code / exploit / misleading content |
| 9 | Promise-implementation recheck | `self_audit.py` finds zero unfulfilled promise words |
| 10 | External Dogfooding | Differential vs Anthropic Skills Spec 2026-04 documented |
| 11 | Anthropic red lines | name ≤ 64 / description ≤ 1024 / body ≤ 500 / global Skills list ≤ 15000 |
| 12 | **L1 Strategic Court non-bypassable** | E10 court ran for M1/M3/M4/M7; 3+ red cards = block |

---

## §6 · Gate 2 · Anti-Pattern Scan (61 items)

E04 runs three-tier scanning:

| Tier | Action | Examples |
|------|--------|----------|
| 🔴 P0 (25) | **BLOCK** delivery | AP-34 (format) / AP-51 (single-file) / AP-55 (over-arch) / AP-56 (history) |
| 🟡 P1 (23) | **WARN** in delivery report | AP-02 (responsibility blur) / AP-15 (master too long) / AP-58 (pendulum) |
| 🟢 P2 (13) | **SUGGEST** improvements | AP-28 (table too tall) / AP-33 (README too short) |

Full list with deep definitions: [`../shared/anti-patterns.md`](../shared/anti-patterns.md).

**Scan implementation**: E04 uses static checks (script-driven via `scripts/self_audit.py`) for AP-34/35/36/49 and semantic checks (live judgment) for AP-52/53/54.

---

## §7 · Gate 3 · The AP-58 Pendulum Check (M3 / M7 specific)

After M3 rebuild or M7 precision, E04 runs a pendulum sanity check:

```
Count structural changes vs the baseline:
  - File deletions
  - Section deletions
  - Architectural refactors (engine count change / paradigm shift)

If count ≥ 3 → AP-58 (modify-then-overreact) risk activated.

Mandatory cooldown protocol:
  1. List every change with a "why this is necessary" justification
  2. For each, run reverse-questioning: "what would we lose if we DIDN'T make this change?"
  3. 24h cooldown before re-confirming changes (or explicit user acknowledgment of urgency)
  4. Only after cooldown + reverse-justification → proceed to packaging
```

**Why this gate exists**: AP-58 was discovered through external user challenge (not internal audit). The tool's blind spot is *enthusiastic over-correction* after finding a single issue. The cooldown breaks the pendulum momentum.

---

## §8 · Gate 4 · Packaging Protocol Execution

E04 invokes `scripts/package_skill.py` which enforces:

```
L1 · Self-audit defense  → scripts/self_audit.py must pass
L2 · V1-V8 validation    → 8 frontmatter/structure validations
L3 · ZIP magic verify    → first 4 bytes = PK\x03\x04
```

Filename: `{skill-name}.skill` by default; `{skill-name}-{version}.skill` with `--include-version`.

Full spec: [`../shared/packaging-protocol.md`](../shared/packaging-protocol.md) §0.

---

## §9 · Three-Tier Delivery Routing

E04 routes the final output to one of three delivery tiers based on E01's sufficiency verdict:

| Tier | Conditions | Output |
|------|-----------|--------|
| **Lite** | Sufficiency < 70% OR user requested "quick" | Brief diagnosis (2-5 sentences) + key recommendations |
| **Standard** | Sufficiency ≥ 70% (default for M1/M3) | Complete `.skill` + 10-dim audit + AP scan report |
| **Pro** | Sufficiency = 100% / user requested "deep" / complex M3 | Standard + L1 court report + 5+ E07 rounds + full case study |

Detection logic detailed in [`../shared/delivery-protocols.md`](../shared/delivery-protocols.md).

---

## §10 · Anti-Patterns Bound to E04 (those E04 itself can violate)

| AP | Risk to E04 itself | Defense |
|----|-------------------|---------|
| AP-34 (P0) | E04 ships non-ZIP / non-`.skill` | Gate 4 byte-magic + suffix dual verify |
| AP-58 (P1) | E04 over-deletes during M3/M7 audit | Gate 3 pendulum check |
| AP-50 (P0) | E04 emits self-eval before M8a viewer | Stage-4 viewer-first order |

---

## §11 · Failure Modes & Recovery

| Failure | Symptom | Recovery |
|---------|---------|----------|
| Gate 1 fails on item 9 (promise-impl) | Self-audit finds "TODO" / "to-be-added" | Return to E03; fill or remove the promise |
| Gate 2 fires P0 | Critical anti-pattern triggered | Return to responsible engine (e.g., AP-55 → E02; AP-07 → E01) |
| Gate 3 cooldown overruled by user | "Ship it, I'm sure" | Document override in CHANGELOG; flag for retro-review |
| Gate 4 ZIP magic fails | Packaging script bug or filesystem corruption | Re-run packaging; if persists → script-level defect |

---

## §12 · The "Card Priority > Score" Rule (delivery handoff)

E04 produces a technical 9-dim SQS score (D1-D9). Then it hands off to E10 for the strategic D10 (L1 court). The final delivery decision combines:

```
Final pass = (E04 technical score ≥ 81/100) AND (E10 L1 court cards: < 3 red cards)
                                              ^
                                              card priority > score:
                                              3+ red cards block even at perfect technical score
```

E04 never overrides E10. If E10 issues 3+ red cards, E04 MUST block delivery regardless of its own technical assessment.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：引擎层 · engines/e04-gatekeeper　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue production — strategic court audit next | → `engines/e10-strategic-court.md` |
| Hit a P0 anti-pattern in scanning | → `shared/anti-patterns.md` (deep definitions) |
| Need full quality checklist | → `shared/audit-checklist.md` |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

# E05 · CT-Scanner — System-Audit Engine

> **Role**: Diagnoses *existing* Skills. Where E04 is the gate for new production, E05 is the radiologist for the already-shipped. Produces SQS scoring, anti-pattern detection, and structural defect maps.
>
> **Read order**: On-demand · primary engine in M4 Diagnose · secondary in M3 Rebuild (baseline read) and M7 Precision (problem locator).
>
> **Stage-Engine Mapping**: Implements PASTED Stage 7 (Quality Control · audit existing).

---

## §1 · Engine Position

```
[Existing Skill] → E05 CT-Scanner → [Diagnosis Report] → ...

M4 Diagnose:    E05 → E10 (court) → Final report
M3 Rebuild:     E05 (baseline) → E02 → E03 → E09 → E04 → E10
M7 Precision:   E05 (locate) → E10 (strategic verdict) → E06 (precision fix)
```

E05 is the ONLY engine that operates primarily on **other people's Skills** rather than producing new content. It is the diagnostic eye of skill-forge.

---

## §2 · Core Responsibilities

| # | Responsibility | Output artifact |
|---|---------------|-----------------|
| 1 | **AP-56 anti-contamination order** | Phase-ordered audit: scripts → semantic → verdict → history LAST |
| 2 | **Three-pass diagnosis** | Mechanical scan + semantic scan + strategic handoff package |
| 3 | **Six-dimension diagnostics** | Per-dimension findings table |
| 4 | **Diagnostic report** | Report conforming to §7 schema |
| 5 | **Mode-specific routing** | M4 → E10 · M3 → E02 · M7 → E10 → E06 |

---

## §3 · Input / Output Contract

**Input**: target Skill directory (the ONLY engine operating primarily on other people's Skills) + diagnosis mode flag (M4 / M3-baseline / M7-locate).

**Output schema**: diagnostic report per §7 · Diagnostic Report Schema; mode-specific payload per §10 · Handoff to E10 (or E06).

**Side-effects**: none on the target — E05 is strictly read-only over the audited Skill.

---

## §4 · The AP-56 Anti-Contamination Order (HARDEST rule in E05)

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   M4 SOP MANDATORY ORDER:

   1. Run scripts/self_audit.py        (static, mechanical)
   2. Run scripts/calculate_sqs_score  (static, mechanical)
   3. Run E10 Strategic Court LIVE     (no history reference)
   4. Form INDEPENDENT verdict
   5. ONLY THEN consult QUALITY-AUDIT history (for evolution trend)

   PRE-READING quality-audit-archive.md DURING STEPS 1-4 = AP-56 violation.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Why this order matters: past audit verdicts anchor present judgment. Already-praised zones default-pass; newly-introduced regressions slip through. The historical context contaminates fresh observation.

E05 enforces this order procedurally. The historical files (`quality-audit-archive.md`, `CHANGELOG-archive.md`) are **physically isolated** from the current `QUALITY-AUDIT.md` for this exact reason.

---

## §5 · The Three-Pass Diagnosis

E05 runs three sequential passes on a target Skill:

### Pass 1 · Mechanical Scan (script-driven)

```
✓ scripts/self_audit.py
  → AP-34 (format), AP-35 (doc-impl), AP-36 (description length)
  → AP-49 (register drift, pollution-word match)
  → Cross-reference validity (broken paths?)
  → Promise-implementation reconciliation

✓ scripts/calculate_sqs_score.py
  → D1-D9 technical dimensions (D10 reserved for E10)
```

Output: structured machine-readable report.

### Pass 2 · Semantic Scan (live judgment)

```
✓ AP-02 (single-responsibility per module)
✓ AP-07 (basic concept stacking)
✓ AP-13 (architecture without evidence)
✓ AP-51 (single-file mis-product)
✓ AP-55 (over-architecting — run the dual criteria)
✓ Loading strategy coherence (Required tier ≤ 5? On-demand triggered correctly?)
✓ Next-Read chain validity (forward-only? hop depth ≤ 5?)
```

Output: AP triggered list + structural concerns.

### Pass 3 · Strategic Handoff to E10

```
✓ Hand off to E10 Strategic Court for D10
✓ E10 runs seven-seat questioning WITHOUT reading QUALITY-AUDIT history
✓ E10 produces card distribution + sharp critiques
```

Output: L1 court verdict.

---

## §6 · The Six Diagnostic Dimensions

E05 maps findings into six diagnostic categories for the user:

| Dimension | What E05 reports |
|-----------|------------------|
| **Authority** | Master control drift / submodule conflicts / routing breaks |
| **Architecture** | Tier appropriateness / paradigm coherence / engine count fit |
| **Quality** | Anti-patterns triggered / SQS D1-D9 scores |
| **State** | SC-01~05 stability (does Skill hold under pressure tests?) |
| **Maintainability** | Naming consistency / version traceability / CHANGELOG hygiene |
| **Strategy** | L1 court card distribution (handed off from E10) |

The diagnostic report MUST cover all six. Omitting any = incomplete diagnosis.

---

## §7 · Diagnostic Report Schema

E05 outputs a structured diagnosis (see `schemas/sqs-output.schema.md`):

```yaml
diagnosis:
  target_skill: { name, version, audit_date }
  scope: "full | module-only:{module}"
  passes_run: [mechanical, semantic, strategic]

  pass_1_mechanical:
    self_audit: { passed: N, failed: M, details: [...] }
    sqs_d1_d9: { D1: x, D2: x, ..., D9: x, subtotal: y/90 }

  pass_2_semantic:
    ap_triggered: [{ ap: AP-XX, severity: P0|P1|P2, where: file:line }]
    structural_concerns: [...]

  pass_3_strategic:
    l1_court_cards: { green: N, yellow: N, red: N }
    sqs_d10: x/10
    sharp_critiques: [...]

  total_sqs: x/100
  verdict: "Excellent (91-100) | Pass (81-90) | Block (3+ red cards) | Rebuild (<81)"

  history_consulted_at: "step 5, AFTER independent verdict formed"   # AP-56 compliance trace
```

---

## §8 · Anti-Patterns Bound to E05 (those E05 itself can violate)

| AP | Risk to E05 | Defense |
|----|------------|---------|
| AP-56 (P0) | Pre-reading QUALITY-AUDIT contaminates verdict | Three-pass order strict enforcement |
| AP-53 (P0) | Diagnosis softens to mutual praise | Pass 3 forces ≥ 1 sharp critique via E10 |
| AP-50 (P0) | E05 emits "looks great!" before user sees full report | Stage-4 viewer-first order (raw output before commentary) |

---

## §9 · Failure Modes & Recovery

| Failure | Symptom | Recovery |
|---------|---------|----------|
| AP-56 contamination | Diagnosis matches past audit suspiciously well | Discard report; re-run with strict order enforcement |
| Incomplete six dimensions | Report missing State or Strategy section | Return to Pass 2/3; complete missing dimension |
| False all-green | Zero AP triggered, zero red cards | Almost certainly AP-53 mutual-praise; re-run with strict mode |
| Diagnosis without recommendations | Report identifies problems but offers no fixes | Add Action Items section per `templates/leadership-audit-report.md` |

---

## §10 · Handoff to E10 (or E06)

| Mode | Next engine | Payload |
|------|------------|---------|
| **M4 Diagnose** | E10 (then deliver) | Full diagnosis + handoff for D10 scoring |
| **M3 Rebuild** | E02 | Baseline diagnosis becomes the "what's wrong now" input for re-selection |
| **M7 Precision** | E10 → E06 | Diagnosis pinpoints which module(s) need precision work |

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：引擎层 · engines/e05-ct-scanner　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue M4 — strategic audit next | → `engines/e10-strategic-court.md` |
| Continue M7 — precision fix next | → `engines/e06-microscope.md` |
| Need full audit checklist | → `shared/audit-checklist.md` |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

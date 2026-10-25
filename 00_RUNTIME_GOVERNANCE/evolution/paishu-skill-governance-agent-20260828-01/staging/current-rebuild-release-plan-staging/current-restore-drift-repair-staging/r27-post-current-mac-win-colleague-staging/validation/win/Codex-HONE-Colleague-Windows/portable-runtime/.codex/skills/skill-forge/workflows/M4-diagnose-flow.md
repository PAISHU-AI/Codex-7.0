# M4 Diagnose Workflow · Audit an Existing Skill

> **Role**: Detail workflow for M4 Diagnose mode. Audits an existing Skill and produces verdict + remediation. **MUST enforce AP-56 anti-contamination order**.
>
> **Read order**: On-demand · loaded when M4 is the active mode.

---

## §1 · Mode Overview

M4 produces a verdict on an existing Skill without rebuilding it. The verdict drives downstream action:
- Pass → ship as-is (or M2 minor upgrades)
- Conditional Pass → M7 Precision Refinement
- Block (3+ red cards) → M3 Rebuild
- Rebuild (<81 score) → M3 Rebuild

```
Existing Skill → M4 → Verdict + remediation roadmap
                  (DOES NOT modify the Skill)
```

---

## §2 · The Main Diagram (with AP-56 Barrier)

```mermaid
graph TD
  Start([User Request:<br/>diagnose/audit skill]) --> Phase1[Phase 1 · Static<br/>scripts run]
  Phase1 --> Phase2[Phase 2 · Live<br/>semantic + E10 court]
  Phase2 --> Phase3[Phase 3 · Verdict<br/>commit independently<br/>NO history reference yet]

  Phase3 ==>|⚠️ AP-56 BARRIER ⚠️<br/>verdict committed in writing| Phase4[Phase 4 · Historical<br/>archives consulted<br/>POST-verdict only]

  Phase4 --> Compare[Compare verdict<br/>vs historical trend]
  Compare --> Verdict{Final verdict<br/>tier}
  Verdict -->|Excellent/Pass| Ship[Ship-eligible]
  Verdict -->|Conditional| M7[Route to M7 Precision]
  Verdict -->|Block| M3[Route to M3 Rebuild]
  Verdict -->|Rebuild| M3

  classDef ap56 stroke:#a00,stroke-width:3px,color:#a00
  classDef commit fill:#ffe,stroke-width:2px
  class Phase3,Phase4 ap56
  class Compare commit
```

---

## §3 · Phase-by-Phase Narration

### Phase 1 · Static (Mechanical)

```
Run BEFORE any semantic judgment.

Scripts:
  - python3 scripts/self_audit.py --skill-dir {target}
  - python3 scripts/calculate_sqs_score.py --skill-dir {target}

Outputs:
  - Self-audit pass/fail counts
  - D1-D9 dimension scores (D10 placeholder = 5)

Purpose: filter mechanical defects cheaply before live audit costs are spent.
```

### Phase 2 · Live (Semantic + Strategic)

```
Run AFTER Phase 1, BEFORE Phase 3 commit.

Live activities:
  - Semantic AP scan (AP-02 / AP-07 / AP-13 / AP-51 / AP-55)
  - Loading-strategy coherence verification
  - Next-Read chain validity (forward-only, ≤5 hops)
  - E10 Strategic Court convenes — STRICT NO history reference

Outputs:
  - Card distribution from 7 seats
  - D10 live score
  - Sharp critiques
```

### Phase 3 · Verdict Commit (the critical step)

```
Run AFTER Phase 1+2, BEFORE any history access.

Activities:
  - Sum D1-D9 from Phase 1 + D10 from Phase 2 → total SQS
  - Card-priority override check: if red ≥ 3 → tier = Block
  - Otherwise: tier per threshold (Excellent ≥91 / Pass ≥81 / Rebuild <81)
  - VERDICT COMMITTED IN WRITING (separate file or sealed format)

The commit is the AP-56 firewall. Once written, it does not change
even if subsequent history reading suggests it "should".
```

### ⚠️ AP-56 Visual Barrier

```
══════════════════════════════════════════════════════
    BARRIER · DO NOT CROSS UNTIL PHASE 3 IS COMMITTED

    Reading these files BEFORE verdict commits anchors
    the verdict to prior versions instead of judging
    current state honestly. This is AP-56 (P0).

    Files behind barrier:
      - references/quality-audit-archive.md
      - references/CHANGELOG-archive.md
══════════════════════════════════════════════════════
```

### Phase 4 · Historical Trend (post-verdict)

```
Run ONLY after Phase 3 commits.

Activities:
  - Open references/quality-audit-archive.md
  - Compare current verdict with historical SQS trend
  - Identify persistent strengths / weaknesses / regressions
  - DOCUMENT what changed, but DO NOT revise current verdict

Outputs:
  - Trend annotation (added to verdict, not replacing it)
  - Next-version roadmap items
```

---

## §4 · The Compliance Trace

Every M4 audit MUST record this trace:

```yaml
m4_audit_compliance_trace:
  phase_1_static_completed_at:    "2026-05-17T14:00:00Z"
  phase_2_live_completed_at:      "2026-05-17T14:30:00Z"
  phase_3_verdict_committed_at:   "2026-05-17T14:45:00Z"
  phase_4_history_consulted_at:   "2026-05-17T15:00:00Z"
  ap_56_compliance:               true
  verdict_changed_after_history:  no
```

If `verdict_changed_after_history: yes` → suspected AP-56 leak. Discard diagnosis; restart from Phase 1 in a fresh session (ideally next day or different operator).

---

## §5 · Failure Modes & Recovery

| Failure | Recovery |
|---------|----------|
| Phase 1 script crash | Fix script first (it's an infrastructure issue, not a Skill defect) |
| Phase 2 court issue (AP-52/53/54) | Re-run E10 with strict mode |
| Phase 3 verdict ambiguous | Force binary commit; ambiguity itself is a finding |
| **AP-56 barrier crossed** | **Discard diagnosis; restart Phase 1 with stricter discipline (new session, sealed envelope, or separate auditor)** |
| Verdict changes post-history | AP-56 contamination suspected; redo |

---

## §6 · Output Milestones

```
After Phase 1 → Static report (scripts/self_audit + calculate_sqs_score)
After Phase 2 → Live report (semantic AP + E10 court 7-seat)
After Phase 3 → COMMITTED VERDICT (sealed, separate file)
After Phase 4 → Historical context annotation

Final deliverable: M4 audit report conforming to
schemas/sqs-output.schema.md + schemas/l1-court-report.schema.md
```

---

## §7 · The Discipline IS the Mechanism

```
Unlike AP-34 (byte-level enforceable via ZIP magic), AP-56 cannot be
enforced by automation alone. The barrier is procedural:
  - The auditor MUST commit verdict before opening history
  - Honest discipline = mechanism
  - When discipline slips → procedural redundancy catches:
    - Multiple sessions
    - Independent operators
    - Verdict-vs-history mismatch flagging

The visual barrier in this diagram + the checklist in
checklists/m4-audit-checklist.md combine to create discipline anchors.
```

See `references/quality-audit-archive.md` §6 for the meta-discussion.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：流程层 · workflows/M4-diagnose-flow　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Verdict says "Block" — proceed to rebuild | → [`./M3-rebuild-flow.md`](./M3-rebuild-flow.md) |
| Verdict says "Conditional Pass" — refine | → [`./M7-precision-flow.md`](./M7-precision-flow.md) |
| Need the checklist version | → [`../checklists/m4-audit-checklist.md`](../checklists/m4-audit-checklist.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

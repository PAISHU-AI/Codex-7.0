# M4 Audit Checklist

> Role: Quality gate DURING M4 Diagnose mode.
> When to run: Diagnosing an existing Skill; MUST enforce AP-56 anti-contamination order.
> Authority: Subordinate to [`../shared/audit-checklist.md`](../shared/audit-checklist.md).
>
> ⚠️ **THIS CHECKLIST CONTAINS AN AP-56 VISUAL BARRIER**. The order is mandatory.

---

## §1 · Prerequisites

- A target Skill has been received for diagnosis
- E05 CT-Scanner is the active engine
- The diagnostic verdict has NOT yet been formed

---

## §2 · The Checklist (MANDATORY ORDER)

### Phase 1 · Static / Mechanical (run FIRST)

- [ ] `scripts/self_audit.py --skill-dir {target}` executed
- [ ] Self-audit report captured (pass/fail counts + per-check details)
- [ ] `scripts/calculate_sqs_score.py --skill-dir {target}` executed
- [ ] D1-D9 dimensions scored mechanically
- [ ] D10 left at placeholder 5/10 (will be filled by Phase 2)

### Phase 2 · Live / Semantic (run SECOND)

- [ ] Semantic AP scan executed (AP-02 / AP-07 / AP-13 / AP-51 / AP-55 via live judgment)
- [ ] Loading-strategy coherence verified
- [ ] Next-Read chain validity verified (forward-only, hop depth ≤ 5)
- [ ] E10 Strategic Court convened — **WITHOUT reading any QUALITY-AUDIT history**
- [ ] Seven-seat questioning completed
- [ ] Card distribution recorded
- [ ] D10 (strategic dimension) scored by live court

### Phase 3 · Independent Verdict (FORM BEFORE Phase 4)

- [ ] Total SQS = sum of D1-D10
- [ ] Verdict assigned: Excellent (91-100) / Pass (81-90) / Block (3+ red cards) / Rebuild (<81)
- [ ] Verdict committed in writing
- [ ] **NO history files consulted yet**

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
                ⚠️ AP-56 BARRIER ⚠️

   You may NOT proceed to Phase 4 until Phase 3 verdict is committed.
   Consulting historical files before independent verdict = AP-56 violation.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Phase 4 · Historical (run LAST, AFTER Phase 3 verdict)

- [ ] `references/quality-audit-archive.md` consulted (for evolution-trend only)
- [ ] `references/CHANGELOG-archive.md` consulted (for change history)
- [ ] Comparison made: current verdict vs historical trend
- [ ] **Past verdicts did NOT influence current verdict** (already committed in Phase 3)

---

## §3 · Compliance Trace

Every M4 audit MUST record this trace:

```yaml
m4_audit_compliance_trace:
  phase_1_static_completed_at:    timestamp
  phase_2_live_completed_at:      timestamp
  phase_3_verdict_committed_at:   timestamp   # MUST come before phase_4
  phase_4_history_consulted_at:   timestamp   # MUST come after phase_3
  ap_56_compliant:                true | false
  verdict_changed_after_history:  yes | no    # if yes — investigate AP-56 leak
```

If `verdict_changed_after_history: yes` → an AP-56 contamination is suspected; re-run from Phase 1 with stricter isolation.

---

## §4 · Failure Handling

| Phase failed | Recovery action |
|--------------|-----------------|
| Phase 1 (script crash) | Fix script error first; re-run |
| Phase 2 (E10 court issue) | If AP-52/53/54 fires → rerun with strict mode |
| Phase 3 (verdict ambiguous) | Force a binary commit; ambiguity itself is a finding |
| **AP-56 barrier crossed** | **Discard current diagnosis; restart from Phase 1 with stricter discipline** |

---

## §5 · Sign-Off Block

```
Checklist: m4-audit-checklist
Date: ____
Verifier: ____
Target Skill: ____ vX.Y
Phase 1 static SQS (D1-D9): __ / 90
Phase 2 live D10: __ / 10
Phase 3 independent verdict: PASS / BLOCK / REBUILD / EXCELLENT
Phase 4 history-comparison: TREND-IMPROVING / TREND-DECLINING / TREND-FLAT
AP-56 compliance: PASS / FAIL
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：检查层 · checklists/m4-audit-checklist　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Phase 1 script errors | → [`../scripts/README.md`](../scripts/README.md) |
| Phase 2 E10 court issue | → [`../engines/e10-strategic-court.md`](../engines/e10-strategic-court.md) |
| Need AP-56 deep definition | → [`../shared/anti-patterns.md`](../shared/anti-patterns.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

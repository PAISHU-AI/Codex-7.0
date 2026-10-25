# Pre-Production Checklist

> Role: Quality gate BEFORE M1/M3 production starts.
> When to run: After receiving the user's request, before any engine fires.
> Authority: Subordinate to [`../shared/audit-checklist.md`](../shared/audit-checklist.md).

---

## §1 · Prerequisites

- User input has been received
- AI has not yet started producing artifacts

If either is false → don't run this checklist; you're in the wrong phase.

---

## §2 · The Checklist

### Pre-Check · Intent Capture
- [ ] **Q1 answered**: What does the user LITERALLY say they want?
- [ ] **Q2 answered**: What do they ACTUALLY want (deep intent)?
- [ ] **Q3 answered**: What hidden constraints exist (timing / compliance / tone / audience)?
- [ ] **Q4 answered**: Where is this MOST LIKELY to go wrong?

### Pre-Check · Raw Material
- [ ] Raw-material type classified (prompt / agent / methodology / sop / pure-intent / existing-skill)
- [ ] Expert-exclusive knowledge inventoried (E01 has separated expert from model-prior)
- [ ] Model-prior content marked for dropping (AP-07 defense)

### Pre-Check · Sufficiency Gate (SC-02)
- [ ] Information sufficiency score computed
- [ ] Sufficiency ≥ 70% → Proceed to Standard delivery
- [ ] Sufficiency 50-69% → Proceed to MVP delivery with assumption notes
- [ ] Sufficiency < 50% → **HALT** and request clarification (max 3 questions)

### Pre-Check · Architecture Foundation
- [ ] [`../shared/architecture-gallery.md`](../shared/architecture-gallery.md) consulted (or will be in E02)
- [ ] User informed of expected paradigm (creative / engineering / strategy / educational)
- [ ] User informed of expected delivery tier (Lite / Standard / Pro)

### Pre-Check · AP-55 Pre-Reading
- [ ] AP-55 dual-criteria self-check is queued for E02 (do NOT skip it)
- [ ] Mental check: is this Skill commitment ≤ 200 words? If yes — be ready to downgrade

---

## §3 · Failure Handling

| Item failed | Recovery action |
|-------------|-----------------|
| Q1-Q4 unanswered | Return to E01; complete the stethoscope four-question internal walk |
| Raw material unclassified | Return to E01 raw-material decision tree |
| Sufficiency < 50% | Halt; request clarification (max 3 questions) |
| Architecture gallery not yet consulted | OK if E02 will do it; flag if it won't |
| AP-55 check is being skipped | **BLOCK** — AP-55 is mandatory; restart E02 |

---

## §4 · Sign-Off Block

```
Checklist: pre-production
Date: ____
Verifier: ____
User intent confirmed: PASS / FAIL
Sufficiency verdict: ____
Pre-production verdict: PROCEED / HALT-FOR-CLARIFICATION / MVP-MODE
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：检查层 · checklists/pre-production　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Pre-production passed — proceed to E02 selection | → [`../engines/e02-surveyor.md`](../engines/e02-surveyor.md) |
| Need to halt for clarification — guidance on questions | → [`../engines/e01-stethoscope.md`](../engines/e01-stethoscope.md) §7 |
| Will run delivery final check later | → [`delivery-final-check.md`](./delivery-final-check.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

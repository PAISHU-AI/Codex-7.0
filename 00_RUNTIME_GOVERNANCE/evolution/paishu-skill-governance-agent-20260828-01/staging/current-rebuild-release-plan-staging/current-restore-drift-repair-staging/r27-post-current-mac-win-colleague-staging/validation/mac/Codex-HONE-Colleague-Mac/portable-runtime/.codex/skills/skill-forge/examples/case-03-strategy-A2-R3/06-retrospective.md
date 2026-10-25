# Stage 06 · Retrospective

> Honest reflection on the ADR Skill build.

---

## §1 · If I Started Over, I'd...

### Reservation 1 · I'd build E04 Inversion Check FIRST

```
What we did: E04 fourth in dependency order.

What I'd do: E04 first. The Skill's entire value concentrates here.
             Designing E02/E03 around an already-built E04 would have
             produced tighter coupling and a faster end-to-end test.

Lesson: For Strategy Skills, build the inversion engine first. Other
        engines design around it.
```

### Reservation 2 · I underestimated structural R5

```
What we did: Assumed R5 ban meant vocabulary scan (banned words).

What I missed: STRUCTURAL R5 — giving the recommended option 3x more
               paragraphs than alternatives — leaked R5 in disguise.

Cost: ~30 minutes adding "treatment asymmetry" detection mid-build.

Lesson: Register pollution isn't just vocabulary. Structure conveys tone too.
```

### Reservation 3 · Tech-choice bias in test set

```
What we did: 6/8 domain tests were tech-choice ADRs.

What I'd do: Balance: 2 tech-choice, 2 API contract, 2 data model,
             2 process. Cross-decision-type coverage catches edge cases
             that single-domain tests miss.

This became Carmack-seat yellow at L1. Real defect, real fix path.
```

---

## §2 · Surprises

### Surprise · Users RESISTED the 3-options minimum

```
Expected: Users would appreciate the rigor.
Reality:  First 2 weeks of use, 3/5 invocations had user pushback:
          "I told you I just want Option A, why are you bothering me?"

Tech lead's stance: "I added the Skill PRECISELY because I'm prone to
                     skipping inversion. The Skill annoying me when I
                     try to skip = it's working as designed."

Surprise: the annoyance IS the feature. Engineering "necessary friction"
          is harder than reducing all friction.
```

---

## §3 · Near-Miss APs

```
AP-58 (modify-overreact): the user mid-build asked "can you make E04
                           less strict?" because tests were demanding.
                           
                           Almost made the change. Stopped: the strictness
                           IS the value. Documented in CHANGELOG: "user
                           pushback on E04 strictness considered;
                           rejected — feature, not defect."

AP-53 (mutual praise):    L1 first run came back 6 green 1 yellow.
                           Suspected mutual praise; re-ran in strict mode.
                           Result confirmed: 5 green 2 yellow. Honest
                           result. Worth the re-run.
```

---

## §4 · Net Outcome

```
Time:        ~4 hours build + audit + packaging
Final SQS:   95/100 Excellent
Usage:       ~8 ADRs produced in first month of deployment
Feedback:    Tech lead reports inversion sections are notably deeper
              than pre-Skill ADRs. "I'd skip inversion when in a rush;
              now I can't."

Worth it:    Yes. The "necessary friction" the Skill provides is exactly
              what was missing from manual ADR writing.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-03-strategy-A2-R3/06-retrospective　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Compare with Engineering case | → [`../case-02-engineering-A3-R2/06-retrospective.md`](../case-02-engineering-A3-R2/06-retrospective.md) |
| Continue to Educational case | → [`../case-04-educational-A2-R4/README.md`](../case-04-educational-A2-R4/README.md) |
| Return to case | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

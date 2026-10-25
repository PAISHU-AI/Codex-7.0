# Stage 01 · Background

> A 5-person engineering team's tech lead needs an ADR (Architecture
> Decision Record) production assistant.

---

## §1 · The User

```
Persona:    Tech lead, 5-person engineering team
ADR rate:   ~2 decisions per month
Pain point: ADRs are inconsistent. Some are over-written (10 pages of
            justification for a 30-minute decision). Others are under-
            written (one paragraph for a months-long architectural
            commitment). Inversion thinking ("what could make this fail")
            is the most-skipped section.
```

---

## §2 · Raw Material

```
1. Methodology spec: their ADR template (loosely followed)
2. 12 prior ADRs: 7 considered "good", 5 considered "thin"
3. Decision-context catalog: types of decisions the team makes
   (tech choice / API contract / data model / process)
4. Anti-pattern list: 8 ADR failure modes the team has observed
   ("recommendation without alternatives", "no inversion section",
    "decided before the writeup started", etc.)
```

---

## §3 · Constraints

```
Time:       Standard tier; 1 day budget
Output:     Markdown ADRs (specific format)
R2 dominant: Strategy register; R1 acceptable in technical sub-points
R5 banned:   No salesmanship around any chosen option
Mandatory:  Every ADR MUST surface inversion + ≥3 options considered
```

---

## §4 · Why a Skill

```
AP-55 check:
  R1 frequency: ~2/month → above weekly equivalence threshold → PASS
  R2 coverage:  Base model writes ADRs but skips inversion + tradeoff
                rigor → PASS

Vote layer:
  C1 commitment ≤200w: ~150 words → YES
  C2 engines < 3:       need at least 5 → NO
  C3 no cross-domain:   single domain → YES

Vote: 2 yes → DOWNGRADE one tier
Initial estimate: A2 with 9 → final: A2 with 7
```

---

## §5 · Expected Shape

```
- A2 architectural Skill, 7 engines
- Strategy paradigm: Munger-seat-heavy
- E10 court critical (D10 is THE differentiating dimension)
- Output: Markdown ADRs per team template
- SQS target: ≥ 81 (Pass)
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-03-strategy-A2-R3/01-background　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue walkthrough | → [`./02-analysis.md`](./02-analysis.md) |
| Skip to evaluation | → [`./05-evaluation.md`](./05-evaluation.md) |
| Return to case index | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

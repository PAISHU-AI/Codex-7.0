# Stage 02 · Analysis

> E01-E02 walk for the ADR Skill.

---

## §1 · E01 Stethoscope Q1-Q4

```
Q1 (literal): "A Skill that helps me write ADRs in our team's format
              with proper rigor."

Q2 (deep):   - Force inversion thinking even when I'm in a hurry
             - Make tradeoff sections concrete, not hand-wave
             - Surface ≥3 options every time, including "do nothing"
             - Push back when I've already decided and am rationalizing

Q3 (hidden): - R5 BANNED — no "this is clearly the best choice" tone
             - ADR must read as if the future team member can disagree
               in 2 years; tone matters
             - "Do nothing" or "defer" as third option is non-negotiable

Q4 (failure): 1. ADR rationalizes pre-made decision (no real options)
              2. Inversion section is shallow ("might not scale")
              3. R5 leakage ("transformative choice")
              4. Tradeoff matrix is one-sided
```

---

## §2 · Material Classification

```
Type: methodology + reference-corpus + anti-pattern catalog
Sufficiency: ~95% (very rich raw material)
```

---

## §3 · E02 Paradigm

```
Strategy paradigm: SELECTED.
  ✓ Output is reasoning + recommendation
  ✓ User retains final decision
  ✓ Munger-seat-heavy domain
Primary register: R2.
```

---

## §4 · AP-55 Outcome

```
Initial: 9 engines (full Strategy spectrum)
Vote:    2/3 yes (C1 small, C3 single-domain)
Final:   7 engines after downgrade
```

---

## §5 · Engine Plan

```
E1 Capture Context        (what decision, when, why now)
E2 Generate Options       (≥3 mandatory; "do nothing" always)
E3 Score Tradeoffs        (multi-dimension matrix)
E4 Inversion Check        (THE distinguishing engine; what kills each option)
E5 Recommend              (with tradeoffs declared, not hidden)
E6 Audit Logic            (catches rationalization tone)
E7 Register Pass          (R2 enforcement, R5 ban)

E10 L1 Court: present always; Munger seat is core.
```

The 7-engine count is tight for Strategy. The Inversion Check (E4) is
where the Skill's value concentrates — most ADR generators skip this
or treat it as decorative.

---

## §6 · The 3-Options-Minimum Decision

```
Initially considered: "let user specify N options".

Rejected because: users in a hurry specify N=1 ("I already know what
I want, just write it up"). That's exactly the AP-58 / rationalization
failure mode the Skill exists to catch.

Final: 3 options HARDCODED minimum. The third option can be:
  - "Do nothing yet, gather signal"
  - "Smallest viable version of recommended option"
  - "Hybrid combining two approaches"
  - A genuinely third alternative the user hadn't considered

E2 Generate Options enforces this. Users cannot bypass.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-03-strategy-A2-R3/02-analysis　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue to production | → [`./03-execution.md`](./03-execution.md) |
| Skip to evaluation | → [`./05-evaluation.md`](./05-evaluation.md) |
| Return to case index | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

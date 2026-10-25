# Stage 02 · Analysis

> E01-E02 walk for the brand voice multi-channel Skill.

---

## §1 · E01 Q1-Q4

```
Q1 (literal):  "Voice-consistent copy across our 3 channels from a single brief."
Q2 (deep):     - Preserve brand voice IDENTITY across channel adaptations
               - Allow R5 in CTAs/hooks only; never in body
               - Catch voice drift BEFORE publication, not after
Q3 (hidden):   - Brand voice spec is the canonical truth (not channel exemplars)
               - Each channel has format conventions (X 280 chars, LinkedIn 1500, etc.)
               - Email and landing need stronger CTAs than social
Q4 (failure):  1. R5 leaks into body copy (most common)
               2. Voice flattens to "generic SaaS marketing"
               3. Channel adaptation OVERWHELMS voice
               4. Determinism creep (variation lost)
```

---

## §2 · Material Classification

```
Type: methodology + multi-corpus + format-specs
Sufficiency: 95% (very rich material; team did pre-work)
```

---

## §3 · E02 Paradigm

```
Primary: Creative (R3)
Secondary: Commercial (R5) — admitted in specific positions only

Hybrid justification: R5 ban in body but admission in CTAs is a NUANCED
register requirement. Pure Creative paradigm would over-restrict R5;
pure Commercial would over-license R5. Hybrid is honest.
```

---

## §4 · AP-55 → 9 engines, A3

```
Cross-channel adaptation IS effective cross-domain (different format
conventions per channel = different "platforms"). C3 firmly NO.

The 9 engines:
  E1 Capture Brief
  E2 Extract Brand Voice (from spec + exemplars)
  E3 Generate Core Message
  E4 Channel Adapt (3 sub-passes: social / email / landing)
  E5 Variant Generate (2-3 per channel)
  E6 Position Register (where R5 admitted vs banned)
  E7 R5-in-Body Detector (the load-bearing AP guardian)
  E8 Audit & Court
  E9 Deliver
```

---

## §5 · The R5-Position Decision

```
Critical design choice: R5 ban is POSITIONAL, not lexical.

The word "transform" might be OK in a CTA ("Transform your workflow")
but NOT in body copy ("Our system transforms how you work").

E7 R5-in-Body Detector enforces this:
  - Tokenize output by structural position (heading / cta / hook / body / footer)
  - Apply R5 rules per position:
    * heading:  R5 admitted
    * cta:      R5 admitted  
    * hook:     R5 admitted (1st sentence)
    * body:     R5 STRICTLY BANNED
    * footer:   R5 admitted

This positional logic doesn't exist in skill-forge's standard E09 Register.
It's a case-specific extension.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-05-creative-A3-R5/02-analysis　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue | → [`./03-execution.md`](./03-execution.md) |
| Return to case | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

# Stage 03 · Execution

> E03-E09 production walk for the ADR Skill.

---

## §1 · Pass 1 Skeleton

```
adr-recorder/
├── SKILL.md
├── README.md, LICENSE
├── engines/ (7 stubs: e01-context through e07-register)
├── shared/
│   ├── anti-patterns.md
│   ├── decision-context-catalog.md  (the user's decision types)
│   ├── adr-anti-patterns.md          (8 user-observed failure modes)
│   └── tradeoff-dimensions.md       (cost / risk / reversibility / etc.)
├── references/
│   ├── knowledge-map.md
│   ├── state-engineering-foundation.md
│   ├── register-glossary-r2.md
│   └── adr-reference-corpus.md      (12 prior ADRs indexed)
└── compilers/, checklists/, schemas/, scripts/

Total stubs: ~24 files.
```

---

## §2 · Pass 2 Master

```
SKILL.md decisions:
  - Description: 880/1024 chars
  - Routing: M1 default; M2/M4/M7/M8 supported
  - Module Lookup: 14 entries
```

---

## §3 · Pass 3 Engines (Strategy Specifics)

### E04 Inversion Check (the load-bearing engine, 168 lines)

```
Procedure per option:
  1. List ≥3 ways this option could destroy value over 1-year horizon
  2. List ≥2 dependencies that could break the option
  3. List 1 "what if the assumption underneath is wrong"
  4. Rank inversion severity (high/medium/low)

If E4 returns < 3 inversion scenarios for an option:
  - HALT
  - Return user-prompt: "I couldn't surface enough inversion for option X.
                          Either the option is genuinely safe, or my
                          inversion is too shallow. Help me deepen it."

This forces real inversion, not ceremonial inversion.
```

### E02 Generate Options (the option-hardcoding engine, 134 lines)

```
Procedure:
  - Take user-stated option as Option A
  - Generate Option B (often "smaller version of A" or "delay A")
  - Generate Option C (often "do nothing" or "hybrid A+something")

If user-provided context has only ONE serious option naturally:
  - E02 surfaces this honestly: "I couldn't find a meaningful third
    option from the context you gave. Either the decision is genuinely
    binary, or you've under-shared the context. Confirm?"

This catches the rationalization mode where users present a fait
accompli.
```

---

## §4 · Pass 4 Shared + References

```
shared/decision-context-catalog.md:
  4 decision types with example questions per type:
    Tech choice    → "What does our team know? What's the migration cost?"
    API contract   → "What's the backward-compat plan?"
    Data model     → "What's the rollback story?"
    Process        → "Who's the owner if this breaks?"

shared/tradeoff-dimensions.md:
  6 dimensions every tradeoff matrix considers:
    Reversibility, Cost (time+money), Risk, Skill-fit,
    Strategic alignment, Optionality preserved.

shared/adr-anti-patterns.md:
  The 8 ADR failure modes from user observation:
    AP-ADR-1: One option pretending to be three
    AP-ADR-2: Inversion section is hedging-only ("might not scale")
    AP-ADR-3: ...
```

These domain-specific APs supplement the 58 standard skill-forge APs.

---

## §5 · Mid-Production: AP-V (Rationalization) Catch

```
During E05 Recommend testing, an interesting failure surfaced:

  Test input: User says "I'm going to use PostgreSQL because it's what
              we know best."

  First E05 output: A reasonable recommendation document — but with
                    Option B and C feeling like checkbox alternatives.

  Issue:           E02 had produced three options, but the recommendation
                   tone TREATED them unequally. R5 didn't leak in
                   vocabulary; it leaked in STRUCTURE — Option A got 3
                   paragraphs of justification, Options B/C got 1 each.

  Fix:             E07 register pass now scans for "treatment asymmetry"
                   — each option must receive comparable depth of analysis
                   regardless of which is recommended.

  This isn't R5 vocabulary leak; it's STRUCTURAL R5. Subtler.
```

The structural-R5 detection became a new AP-V1 specific to this Skill.
The 58 standard APs didn't catch this; the user's domain experience did.

---

## §6 · Pass 5 Cross-Ref

```
All references resolve. One catch:
  - adr-anti-patterns.md referenced 8 entries; only 6 had detection
    procedures specified.
  - Fixed: added detection procedures for AP-ADR-7 and AP-ADR-8.

This was an AP-09 (missing Final Check equivalent) at the catalog level.
```

---

## §7 · E09 Register

```
R2 dominance: 81% (target 70%) ✓
R1 in sub-points: 13%
R3 in narrative bridges: 4%
R5 pollution: 0.6% (all in user's banned-list reference, not leaked)
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-03-strategy-A2-R3/03-execution　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| See evaluation | → [`./05-evaluation.md`](./05-evaluation.md) |
| See retrospective | → [`./06-retrospective.md`](./06-retrospective.md) |
| Return to case index | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

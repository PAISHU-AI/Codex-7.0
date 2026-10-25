# Stage 03 · Execution

> E03-E09 production walk for the brand voice multi-channel Skill.

---

## §1 · Pass 1 Skeleton (~32 files)

```
brand-voice-mc/
├── SKILL.md
├── engines/ (9 stubs)
├── shared/
│   ├── anti-patterns.md
│   ├── brand-voice-spec.md       (canonical 12-page spec)
│   ├── channel-conventions.md    (X / LinkedIn / email / landing)
│   ├── r5-positional-rules.md    (where R5 admitted vs banned)
│   └── voice-exemplars-by-channel.md
├── references/
│   ├── knowledge-map.md
│   ├── state-engineering-foundation.md
│   ├── register-glossary-r3.md (chapter only)
│   └── register-glossary-r5.md (chapter only)
└── compilers/, checklists/, schemas/, scripts/
```

Both R3 and R5 chapters loaded — hybrid paradigm dual-chapter.

---

## §2 · Pass 2 Master

```
SKILL.md decisions:
  - Description: 1015/1024 chars (TIGHT — close to AP-36 limit; 9-char margin)
  - Routing: M1 default; M2/M4/M7 supported
  - Module Lookup: 18 entries (close to 20 max)

The description nearly hit AP-36. One iteration to trim compressed
adjectives.
```

---

## §3 · Pass 3 Engines · The Distinctive Trio

### E04 Channel Adapt (192 lines)

```
Three sub-passes (one per channel). Each takes the same core message,
adapts format:
  - Social: <280 chars, hook + 1 CTA
  - Email: ~600 chars, hook + body + CTA
  - Landing: ~1200 chars, hero + body + multiple CTAs
```

### E06 Position Register (148 lines)

```
Tokenizes output by structural position. Each position has its own
register rules:
  - heading: R3 + R5 admitted
  - hook: R3 + R5 admitted
  - body: R3 only; R5 BANNED
  - cta: R3 + R5 admitted
```

### E07 R5-in-Body Detector (165 lines)

```
Post-E06, scans body sections for R5 leak:
  - Lexical: banned-word list per brand voice spec
  - Structural: marketing patterns ("X minutes" hyperbole, "transform"
                used as verb in description context, etc.)
  - Density: even allowed words have density limits in body

If R5 detected in body → halt; rewrite that section with R3-only constraint.
```

---

## §4 · Mid-Production Surprise

```
The variant differentiation problem:

  Expected: E05 produces 3 distinctly different variants per channel.
  Reality:  First test: 3 variants were 80% identical, only differing
            in word choice. NOT meaningfully different.

  Root cause: E05 was being too conservative — afraid to deviate from
              brand voice spec.

  Fix: Added "variation seed" parameter to E05 — forces variants to
       differ in APPROACH (e.g., 1 leads with pain point, 1 leads with
       solution, 1 leads with social proof).

  Note: The team's marketing director said: "this is exactly the value
         add. Our copywriters tend toward the same opening every time."
```

---

## §5 · Pass 4 Shared

```
shared/r5-positional-rules.md is the case's signature file. ~140 lines.
Defines:
  - 14 banned R5 vocabulary items
  - 8 R5 structural patterns to detect
  - Per-position rules (5 positions)
  - Density thresholds per position
```

---

## §6 · E09 Register

```
R3 dominance: 71% (target 70%) ✓
R5 in admitted positions: ~12% (concentrated in hooks/CTAs)
R5 in body positions: 0.2% (all reference mentions, not leakage)

E09 clean.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-05-creative-A3-R5/03-execution　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue | → [`./05-evaluation.md`](./05-evaluation.md) |
| Return to case | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

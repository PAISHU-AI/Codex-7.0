# Case Library · Index of Worked Skill-Forge Cases

> **Role**: Searchable index of all teaching cases in `examples/`. Cases are accessed via this index, not by directly browsing `examples/`.
>
> **Read order**: On-demand · loaded when looking for a reference case.

---

## §1 · How to Use This Index

```
Find the case that most resembles YOUR Skill production task.
Read it before starting yours.

Cases are organized by:
  - Paradigm (creative / engineering / strategy / educational)
  - Tier (A2 / A3)
  - Notable feature (e.g., includes mechanisms/, includes hybrid paradigm)
```

Each case lives in `examples/case-XX-*/` and contains six stages. See `compilers/how-to-build-examples.md` §2 for the six-stage structure.

---

## §2 · The Six Genesis-Edition Cases

### case-01 · Creative-A2-R3 · Productivity Blog Skill

```
Paradigm:     Creative (primary), R3 register
Tier:         A2 (5 engines)
Domain:       Content creation — blog posts on productivity
User:         Solo content creator, 1-2 posts/week

What you learn:
  - AP-55 dual-criteria walk for a moderate-commitment Skill
  - Why 5 engines (not 7) was the right answer here
  - R3 register enforcement and pollution-word scanning
  - How E07 SC-03 (sycophancy) catches "inflated output" tendencies

Location: examples/case-01-creative-A2-R3/
Read time: ~20 minutes
```

### case-02 · Engineering-A3-R2 · API Documentation Generator

```
Paradigm:     Engineering (primary), R1 register
Tier:         A3 (9 engines)
Domain:       Developer tooling — generates API reference docs
User:         Backend team maintaining 30+ API endpoints

What you learn:
  - When A3 is justified (multi-mode + TWR mechanism)
  - How TWR three-paths handle external service URLs
  - R1 register and AP-49 pollution detection
  - E04 Gate 3 deep-format review for code samples

Location: examples/case-02-engineering-A3-R2/
Read time: ~30 minutes
```

### case-03 · Strategy-A2-R2 · Architecture Decision Recorder

```
Paradigm:     Strategy (primary), R2 register
Tier:         A2 (7 engines)
Domain:       Engineering management — ADR-style decision documentation
User:         Tech lead recording architectural choices for 5-person team

What you learn:
  - Strategy paradigm's inversion-thinking pattern (Munger seat heavy)
  - R2 register: tradeoff phrasing, hedging acceptable
  - Why E10 court is critical for strategy Skills
  - Honest-reservation rule when documenting decisions

Location: examples/case-03-strategy-A2-R3/
Read time: ~25 minutes
```

### case-04 · Educational-A2-R4 · Domain Onboarding Tutor

```
Paradigm:     Educational (primary), R4 register
Tier:         A2 (5 engines)
Domain:       Engineering onboarding — new-hire technical orientation
User:         Engineering manager onboarding 3-5 new hires/quarter

What you learn:
  - Educational paradigm's concept→example→exercise sequence
  - R4 register and the "let's try this" tone calibration
  - Why progressive disclosure works (vs information dump)
  - E07 comprehension testing (not just functional testing)

Location: examples/case-04-educational-A2-R4/
Read time: ~25 minutes
```

### case-05 · Creative-A3-R5 · Brand Voice Multi-Channel Skill

```
Paradigm:     Creative (primary) + Commercial (secondary), R3 + R5
Tier:         A3 (9 engines)
Domain:       Marketing — generates voice-consistent copy across channels
User:         Brand team running social + email + landing pages

What you learn:
  - When A3 is justified for CREATIVE Skills (cross-channel = effective cross-domain)
  - Hybrid paradigm: primary R3 dominates, R5 admitted in copywriting sub-passes
  - Engine count 9 for creative is rare; teaches when it's right
  - Variation engines + register enforcement working together

Location: examples/case-05-creative-A3-R5/
Read time: ~35 minutes
```

### case-06 · Dogfood · skill-forge Auditing Itself

```
Paradigm:     Meta (skill-forge applied to itself)
Tier:         A3 (10 engines including E10)
Domain:       skill-forge's own quality audit
User:         skill-forge maintainers

What you learn:
  - The dogfood loop: skill-forge runs L1 court on its own design
  - Where Carmack seat returned yellow (cross-domain validation pending)
  - AP-58 lesson made teachable (when modifications recur, cooldown enforced)
  - Honest reservations preserved across iterations

Location: examples/case-06-l1-dogfood/
Read time: ~40 minutes (most pedagogically dense case)
```

---

## §3 · Selection Guide · "Which case should I read first?"

| Your situation | Read first |
|---------------|-----------|
| First time using skill-forge | **case-01** (simplest, most common pattern) |
| Building cross-domain Skill | **case-02** (TWR mechanism demonstrated) |
| Decision-support Skill | **case-03** (strategy paradigm + inversion) |
| Teaching / training Skill | **case-04** (educational paradigm) |
| Multi-channel content / brand work | **case-05** (hybrid paradigm) |
| Want to see skill-forge in adversarial mode | **case-06** (recursive audit) |

---

## §4 · Cross-Reference to Schema

The six-stage structure of each case follows `schemas/case-study.schema.md`. If you're building a NEW case for your own collection, conform to that schema or your case will fail validation.

---

## §5 · Anti-Case Section (currently empty in Genesis Edition)

```
The library SHOULD include anti-cases (case-XX-*-failed) showing:
  - What an over-architected Skill looks like (AP-55 in the wild)
  - What an under-architected Skill misses (AP-51 in the wild)
  - What AP-56 contamination produces (verdict drift after history-read)
  - What an AP-53 mutual-praise audit ships (defects that L1 missed)

This is known tech debt. Anti-cases will arrive in v1.1 — see
CHANGELOG.md for the pending entry.

Why this matters: AP-39 (case category imbalance) is a P2 warning
that's actively triggered by Genesis Edition's library. Address in v1.1.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：参考层 · references/case-library　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Pick a case to read | → `examples/INDEX.md` (Phase 7; case-XX READMEs) |
| Want to write your own case | → [`../compilers/how-to-build-examples.md`](../compilers/how-to-build-examples.md) |
| Want abstract best practices | → [`./practice-handbook.md`](./practice-handbook.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

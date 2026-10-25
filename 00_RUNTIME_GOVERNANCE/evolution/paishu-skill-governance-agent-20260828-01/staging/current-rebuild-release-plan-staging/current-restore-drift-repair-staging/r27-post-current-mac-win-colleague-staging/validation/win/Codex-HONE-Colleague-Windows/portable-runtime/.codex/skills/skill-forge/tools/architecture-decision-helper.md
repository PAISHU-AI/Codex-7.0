# Architecture Decision Helper

> Helps you decide: A2 (3-7 engines) or A3 (9+ engines)?
> Decision matrix below.

---

## When to Use This Tool

You've decided to build a Skill (per `playbooks/decide-or-not.md`). Now you need to pick the architectural tier. This tool runs the decision in under 2 minutes.

---

## The Decision Tree

```
Start →

  Q1: Does the Skill operate in MORE THAN ONE domain
      (e.g., produces output AND verifies external resources)?

        YES → likely A3
        NO  → ↓

  Q2: Does the Skill need MORE THAN ONE delivery mode
      (e.g., M1 Create AND M2 Upgrade AND M4 Diagnose)?

        YES (3+ modes) → likely A3
        NO  → ↓

  Q3: Will the Skill be invoked LESS THAN ONCE per week?

        YES → reconsider building (AP-55 R1 red line)
        NO  → ↓

  Q4: Can the base model already handle 80%+ of the work?

        YES → reconsider building (AP-55 R2 red line)
        NO  → ↓

  Q5: Is the core commitment ≤ 200 words?

        YES → A2 (probably 5 engines)
        NO  → ↓

  Default → A2 with 7 engines
```

---

## Quick-Look Decision Matrix

| Your situation | Pick |
|---------------|------|
| Single-domain, single-mode, simple commitment | **A2 with 5 engines** |
| Single-domain, single-mode, complex commitment | **A2 with 7 engines** |
| Multi-mode (3+) but single-domain | **A3 with 9 engines** |
| Multi-domain (needs mechanisms/) | **A3 with 9-12+ engines** |
| Heavy external integration (TWR, APIs) | **A3 with 12+ engines** |
| Producing artifacts you'd review in chat (not save) | **Reconsider — maybe a Prompt instead** |

---

## When in Doubt

```
Default to A2.

Reasoning:
  - The cost of starting A2 and upgrading to A3 later is small
    (M2 Upgrade mode handles it)
  - The cost of starting A3 unnecessarily is large
    (AP-55 over-architecting; engineering overhead; user confusion)

Build the smaller version. If you find you need more in production,
M2 upgrades cleanly. The reverse — downsizing A3 to A2 — is much
harder because it requires M3 Rebuild.
```

---

## Common Mis-Decisions

| What people pick | What they should pick | Why |
|------------------|----------------------|-----|
| A3 because "we want to be thorough" | A2 | AP-55 fires; thoroughness is for genuine complexity |
| A2 because "it's just a quick thing" | Reconsider building | If it's quick, a Prompt may suffice |
| A3 with 12+ engines for a single-domain | A3 with 9 | Engine bloat hurts more than helps |
| A2 with 4 engines | A2 with 5 | Engine count is in {3, 5, 7, 9, 12+}; never in-between |

---

## After You Decide

```
Decided A2?
  → tell skill-forge "create an A2 Skill with X engines for [purpose]"
  → it will run AP-55 dual-criteria self-check and may downgrade if warranted

Decided A3?
  → tell skill-forge "create an A3 Skill for [purpose]"
  → it will pick engine count (9 or 12+) based on cross-domain requirements

Still unsure?
  → tell skill-forge "create a Skill for [purpose]" without specifying tier
  → it will run E02 Surveyor and pick for you (with reasoning shown)
```

---

## Want more depth?

The formal AP-55 dual-criteria spec lives in `compilers/how-to-design-engine-count.md` §2. The architecture gallery (paradigm patterns) lives in `shared/architecture-gallery.md`.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：工具层 · tools/architecture-decision-helper　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Should I build at all? | → [`../playbooks/decide-or-not.md`](../playbooks/decide-or-not.md) |
| Need paradigm gallery | → [`../shared/architecture-gallery.md`](../shared/architecture-gallery.md) |
| Formal engine-count spec | → [`../compilers/how-to-design-engine-count.md`](../compilers/how-to-design-engine-count.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

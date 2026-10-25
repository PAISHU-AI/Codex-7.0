# Stage 01 · Background

> An engineering manager onboarding new hires every quarter needs a tutor.

---

## §1 · The User

```
Persona:     Engineering manager onboarding 3-5 new hires per quarter
Onboard time: Currently ~2 weeks per hire (mostly buddy time + tribal knowledge)
Pain point:  Onboarding quality varies based on who has bandwidth.
             New hires forget half the material; need it repeated.
             "Try this" exercises are rare; people consume, don't learn.
```

---

## §2 · Raw Material

```
1. Methodology: "How we onboard engineers" team-internal doc
2. Domain map: 20 topics new hires must understand (architecture / process / tools)
3. Per-topic context: concept summaries + worked examples + intended exercises
4. Glossary: 80 team-internal terms with definitions
5. Anti-cases: 6 onboarding failures observed
   ("explained without example", "example without exercise", "dumped 20
    concepts in one day", etc.)
```

---

## §3 · Constraints

```
R4 dominant; R1 acceptable for technical content AFTER intuition is built
R5 BANNED ("welcome aboard! you'll love it here!")
Output: Markdown sessions, each 30-45 min consumable
Mandatory: every concept includes the 4-block sequence
           (concept → example → exercise → recap)
Mandatory: comprehension check between concepts
```

---

## §4 · Why a Skill

```
AP-55 check:
  R1 frequency: 3-5 hires/quarter × multiple sessions per hire → many uses → PASS
  R2 coverage: Generic onboarding is model-able; team-specific tribal
               knowledge is not → PASS

Vote: 2/3 yes (C1 small commitment, C3 single-domain) → DOWNGRADE
Initial 7 → Final 5 engines.
```

---

## §5 · Expected Shape

```
- A2 Educational Skill, 5 engines
- Concept→Example→Exercise sequence enforced
- Comprehension-Floor Test between concepts
- R4 register strict
- SQS target: ≥ 81
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-04-educational-A2-R4/01-background　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue | → [`./02-analysis.md`](./02-analysis.md) |
| Return to case | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

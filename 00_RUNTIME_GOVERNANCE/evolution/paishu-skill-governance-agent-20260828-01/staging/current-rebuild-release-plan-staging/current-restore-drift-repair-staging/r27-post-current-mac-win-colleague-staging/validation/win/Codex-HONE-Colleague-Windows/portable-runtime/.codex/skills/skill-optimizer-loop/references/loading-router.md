# Loading Router · Mode → File Map

| Mode | Read in order |
|------|---------------|
| FULL-LOOP | methodology → e01 → e02 → anti-patterns → e03 → e04 → (repeat) → e05 → final-check → log validator |
| DIAGNOSE | methodology → e02 |
| EDIT | e03 → anti-patterns → optimization-log.schema |
| GATE | e04 → optimization-log.schema |
| QUICK | methodology(§6) → e02(light) → e03(≤2) |

Load `anti-patterns.md` before an edit or gate. Load `final-check.md` and run the log validator only before Standard/Pro delivery. This keeps standalone diagnosis progressive instead of preloading unrelated modules.

Routing boundary: structural/architecture requests (no tasks, no scoring) → hand off to **skill-forge**, do not QUICK them here. See master `Boundary` section.

---

## 📍 Next-Read
| Context | Next |
|---------|------|
| Return to master | → `../SKILL.md` |

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**

# Templates Index

> Replicable scaffolds for building skill-forge Skills.
> When to use templates vs examples vs playbooks:
>
> - Use **TEMPLATES** when: you want a scaffold to fill in
> - Use **EXAMPLES** when: you want to see a complete worked artifact (`examples/`)
> - Use **PLAYBOOKS** when: you want a process to follow (`playbooks/`)

---

## §1 · Quick-Look Table

| Template | When to use | Where |
|----------|------------|-------|
| `SKILL.md` skeleton | Building any new Skill's master control | [`architectural-skill-base/SKILL-md-skeleton.md`](./architectural-skill-base/SKILL-md-skeleton.md) |
| Engine skeleton | Building any new engine file | [`architectural-skill-base/engine-skeleton.md`](./architectural-skill-base/engine-skeleton.md) |
| Shared resource skeleton | Building any new `shared/` file | [`architectural-skill-base/shared-skeleton.md`](./architectural-skill-base/shared-skeleton.md) |
| Creative-paradigm variant | Customize base for creative Skills | [`creative-type/`](./creative-type/) |
| Engineering-paradigm variant | Customize base for engineering Skills | [`engineering-type/`](./engineering-type/) |
| Strategy-paradigm variant | Customize base for strategy Skills | [`strategy-type/`](./strategy-type/) |
| Educational-paradigm variant | Customize base for educational Skills | [`educational-type/`](./educational-type/) |
| Leadership audit report | Recording L1 Strategic Court output | [`leadership-audit-report.md`](./leadership-audit-report.md) |

---

## §2 · Selection Guide

```
Decision flow:

  Building a new Skill from scratch?
    ↓
  Start with architectural-skill-base/ (the universal foundation)
    ↓
  Match your paradigm:
    Creative      → augment with creative-type/ README
    Engineering   → augment with engineering-type/ README
    Strategy      → augment with strategy-type/ README
    Educational   → augment with educational-type/ README
    Hybrid        → load TWO paradigm READMEs; primary dominates 70/30

  Producing an L1 audit report?
    ↓
  Use leadership-audit-report.md directly (standalone)
```

---

## §3 · Placeholder Syntax Conventions

All templates use consistent placeholder syntax:

| Syntax | Meaning |
|--------|---------|
| `<UPPERCASE-HYPHENATED>` | REQUIRED user input |
| `[bracketed-descriptive-text]` | Guidance / instructions to the user |
| `{lowercase-snake}` | Optional or computed values |
| `// ... //` | Comments inline (remove before shipping) |

---

## §4 · Authority Note

```
Templates are SCAFFOLDS, not specifications.
The canonical specs live in compilers/:
  - SKILL.md format → compilers/how-to-compile-SKILL-md.md §3
  - Engine format   → compilers/how-to-build-engines.md §2
  - Shared format   → compilers/how-to-build-shared.md §2

If a template appears to contradict its compiler-spec → compiler wins.
Templates are updated to match specs in next-version M2 cycles.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：模板层 · templates/INDEX　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Starting from scratch | → [`architectural-skill-base/README.md`](./architectural-skill-base/README.md) |
| Need worked examples instead | → [`../examples/INDEX.md`](../examples/INDEX.md) (Phase 7) |
| Need process guides | → [`../playbooks/decide-or-not.md`](../playbooks/decide-or-not.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

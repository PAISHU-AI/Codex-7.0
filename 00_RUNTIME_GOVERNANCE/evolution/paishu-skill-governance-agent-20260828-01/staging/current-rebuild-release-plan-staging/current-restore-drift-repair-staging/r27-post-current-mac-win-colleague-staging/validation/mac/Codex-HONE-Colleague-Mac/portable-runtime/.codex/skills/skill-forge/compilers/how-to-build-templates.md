# How to Build Templates · External-Template-Library Compilation Spec

> **Role**: Recipe for compiling files in `templates/` — the **outward-facing pattern library**. Templates give users replicable scaffolds; they are NOT examples (which are fully-worked artifacts) or playbooks (which are process guides).
>
> **Read order**: On-demand · loaded when E03 produces `templates/`.

---

## §1 · What Belongs in templates/

```
templates/ contains REPLICABLE SCAFFOLDS:

  ✓ Architectural skeleton (SKILL.md skeleton, engine skeleton, shared skeleton)
  ✓ Paradigm-specific templates (creative / engineering / strategy / educational)
  ✓ Report templates (leadership-audit-report, diagnostic-report)
  ✓ Document templates with explicit `<placeholder>` markers
  ✗ Worked-out cases                  → examples/
  ✗ Step-by-step learning guides      → playbooks/
  ✗ Interactive helper tools          → tools/
  ✗ Rules and protocols                → shared/
```

The defining test: **can the user copy this file and replace placeholders to produce a working artifact?** If yes — template. If user has to read and understand it first — playbook or reference.

---

## §2 · The Standard Templates Tree

```
templates/
├── INDEX.md                                  ← Entry, lists all templates
├── architectural-skill-base/                 ← Universal base (any paradigm)
│   ├── README.md
│   ├── SKILL-md-skeleton.md                 ← Master control skeleton
│   ├── engine-skeleton.md                    ← Per-engine skeleton
│   └── shared-skeleton.md                    ← Shared resource skeleton
├── creative-type/                             ← Creative paradigm
│   └── README.md
├── engineering-type/                          ← Engineering paradigm
│   └── README.md
├── strategy-type/                             ← Strategy paradigm
│   └── README.md
├── educational-type/                          ← Educational paradigm
│   └── README.md
└── leadership-audit-report.md                ← Single report template
```

Each paradigm subdirectory contains a README (description + when-to-use) and any paradigm-specific skeletons. The four paradigms map 1:1 to the four entries in `shared/architecture-gallery.md`.

---

## §3 · INDEX.md Pattern

The INDEX is the entry point — users start here:

```markdown
# Templates Index

> Role: Quick reference for all skill-forge templates.
> When to use templates vs examples vs playbooks:
> - Use TEMPLATES when: you want a scaffold to fill in
> - Use EXAMPLES when: you want to see a complete worked artifact
> - Use PLAYBOOKS when: you want a process to follow

## §1 · Quick-Look Table

| Template | When to use | Where |
|----------|------------|-------|
| SKILL.md skeleton | Building a new Skill master | architectural-skill-base/SKILL-md-skeleton.md |
| Engine skeleton | Building a new engine file | architectural-skill-base/engine-skeleton.md |
| ... | ... | ... |

## §2 · Selection Guide
[How to pick: by paradigm / by complexity / by need]

[Version + License + Next-Read]
```

---

## §4 · Skeleton File Pattern (the most important template type)

A skeleton template is a near-complete file with explicit `<placeholder>` markers:

```markdown
---
name: <SKILL-NAME-LOWERCASE-HYPHENATED>
description: >-
  <ONE-SENTENCE VALUE PROPOSITION>. <DEFENSE MECHANISMS>. <CORE PIPELINE>.
  <MODE LIST>. Triggers: <TRIGGER PHRASES>.
metadata:
  version: "v0.1 · <YYYY-MM>"
  author: <AUTHOR>
---

# <Skill Title>

[BANNER BLOCK GOES HERE — see how-to-compile-SKILL-md.md §2]

## Three Beliefs
| # | Belief |
|---|--------|
| ① | <BELIEF 1> |
...

## Core Vision
| Dimension | Content |
|-----------|---------|
| Problem solved | <PROBLEM> |
...

[All 18 required sections, each with placeholder content]
```

**Placeholder syntax conventions**:
- `<UPPERCASE-HYPHENATED>` for required user input
- `[bracketed-descriptive-text]` for guidance / instructions
- `{lowercase-snake}` for optional or computed values

---

## §5 · Paradigm-Specific Template Subdirectory Pattern

Each `{paradigm}-type/` subdirectory contains:

```
{paradigm}-type/
├── README.md                          ← What this paradigm is + when to pick
├── {paradigm}-SKILL-md-variant.md    ← (optional) Paradigm-customized master skeleton
├── {paradigm}-engine-pattern.md      ← (optional) Common engine patterns for this paradigm
└── {paradigm}-anti-patterns.md       ← (optional) Paradigm-specific AP additions
```

The README is mandatory; the rest are optional based on paradigm complexity.

---

## §6 · Report Template Pattern (leadership-audit-report.md)

Standalone report templates use a different pattern:

```markdown
# {Report Type} Template

> Role + when to use this template

## §1 · Required Sections
[Numbered list of must-have sections]

## §2 · The Template
\`\`\`markdown
# {REPORT TITLE} · {SUBJECT}

## Verdict Summary
- <CARD DISTRIBUTION>
- <PASS/BLOCK>
- <SCORE>

## Per-Section Detail
### <SECTION 1 NAME>
[<INSTRUCTION FOR WHAT TO PUT HERE>]
...
\`\`\`

## §3 · Filling Instructions
[Per-section guidance]

## §4 · Example Filled Report
[Brief reference: see examples/case-XX for full]

[Version + License + Next-Read]
```

---

## §7 · Length Guidelines

| Template type | Target lines |
|---------------|--------------|
| INDEX.md | 80-130 |
| Skeleton files | 100-200 (longer if Skill master skeleton) |
| Paradigm README | 60-100 |
| Report templates | 80-150 |

---

## §8 · Template vs Example vs Playbook (decision matrix)

| Question | Template | Example | Playbook |
|----------|----------|---------|----------|
| Has `<placeholder>` markers? | YES | NO (fully filled) | NO (no scaffolding) |
| Can user copy-paste and modify? | YES | NO (it's already done) | NO (it's a guide) |
| Walks through process steps? | NO (just structure) | NO (shows result) | YES |
| References real domain? | NO (paradigm-abstract) | YES (specific case) | YES (case-driven) |

If a file you're building checks "YES" for multiple columns — split it.

---

## §9 · Common Failures

| Failure | AP | Fix |
|---------|----|----|
| Template lacks placeholders (already filled) | (it's an example, not template) | Move to `examples/` |
| Placeholders ambiguous (`<X>` without explanation) | AP-23 (P1) | Add `[instruction: ...]` adjacent |
| Skeleton omits required sections | AP-09 (P1) | Add missing sections per `how-to-compile-SKILL-md.md §3` |
| Paradigm template contradicts base skeleton | AP-01 (P0) | Defer to base skeleton; paradigm adds, never contradicts |
| Templates loaded when examples were needed | (user confusion) | Improve INDEX selection guide |

---

## §10 · Self-Check Before Handoff

```
☐ INDEX.md present, lists all templates with selection guide
☐ Placeholders use consistent syntax (<UPPER> / [instruction] / {snake})
☐ Each skeleton matches its target file's spec (e.g., SKILL-md-skeleton follows how-to-compile-SKILL-md.md §3)
☐ Paradigm READMEs reference shared/architecture-gallery.md entries
☐ Report templates include example-pointer to examples/
☐ No file mixes template + example + playbook
☐ Length within targets
☐ Cross-references resolve
☐ 📍 Next-Read · 下一步 v2 footer (🧭 breadcrumb + 契约回执 + ≤4 trail; AP-59/62)
```

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/how-to-build-templates　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Building report template | → `templates/leadership-audit-report.md` (reference example, Phase 5+) |
| Need worked example | → `examples/INDEX.md` (Phase 7) |
| Building process guide instead | → `compilers/how-to-build-playbooks.md` |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

# How to Build Tools · External Helper-Tool Compilation Spec

> **Role**: Recipe for compiling files in `tools/` — the **outward-facing helper layer** for end users. Tools are different from `scripts/` (which is for developers / automation) — `tools/` content is for humans to read and apply directly.
>
> **Read order**: On-demand · loaded when E03 produces user-facing helpers.

---

## §1 · What Tools Are (vs scripts/)

```
tools/  = HUMAN-FACING helpers (cards, checklists, decision aids)
         Read by: end users, learners, evaluators
         Format: Markdown, often visual / tabular
         Goal: "I can apply this right now without coding"

scripts/ = MACHINE-EXECUTABLE utilities (Python files)
         Read by: developers, CI pipelines
         Format: .py files
         Goal: "Run this and get a result"

A file that requires technical setup to use → scripts/
A file the user can read and act on directly → tools/
```

---

## §2 · The Standard tools/ Set

```
tools/
├── quick-start-card.md            ← 30-second onboarding
├── architecture-decision-helper.md ← Helps user pick A0/A1/A2/A3 mentally
├── trigger-word-tester.md         ← Self-check trigger words before shipping
├── user-checklist.md              ← Pre-shipping user-side checks
└── resource-recommendations.md    ← External resources (links / books / specs)
```

Additional tools may exist for specific Skills. The five above are recommended baseline.

---

## §3 · Tool File Patterns

Three common patterns:

### Pattern A · Quick-Reference Card

```markdown
# {Tool Name} · Quick-Reference Card

> Read time: <30 seconds
> When to use: [single sentence trigger]

## The Card

[A single tight visual / table / numbered list that fits one screen]

## Apply in 3 Steps

1. [verb] [noun]
2. [verb] [noun]
3. [verb] [noun]

[Version + License + Next-Read]
```

Quick-reference cards favor brevity over completeness. If a card exceeds 80 lines, it's no longer a "card."

### Pattern B · Decision Helper

```markdown
# {Tool Name} · Decision Helper

> Helps you decide: [the specific decision]
> Decision matrix below

## The Decision Tree

[Mermaid or text decision tree]

## When in doubt

[Default choice + rationale]

## Common Mis-Decisions

[Table: what people pick / what they should pick / why]

[Version + License + Next-Read]
```

Decision helpers replace "ask a senior" with a self-serve flow.

### Pattern C · Self-Check Tester

```markdown
# {Tool Name} · Self-Check Tester

> Test your {thing} before shipping

## The Test

\`\`\`
1. [Test action]
   → Expected result: [...]
   → Failure indicator: [...]

2. [Test action]
   → ...
\`\`\`

## Failure Recovery

[If test fails: what to do]

[Version + License + Next-Read]
```

---

## §4 · The User-Layer Language Rule

Tools are read by end users — many of whom are NOT skill engineers. Apply:

| Use | Avoid |
|-----|-------|
| "Pick the closest one" | "Match against the architectural paradigm taxonomy" |
| "Your Skill is too heavy" | "AP-55 dual-criteria over-architecting" |
| "Run this check before you ship" | "Execute the pre-delivery verification protocol" |
| "If it feels wrong, it probably is" | "If the heuristic triggers low confidence, the artifact likely fails" |

Tools may **point to** technical files (`see compilers/how-to-design-engine-count.md for the formal spec`), but should not require that vocabulary to use the tool itself.

---

## §5 · Length Guidelines

| Tool type | Target lines |
|-----------|--------------|
| Quick-reference card | 30-80 |
| Decision helper | 60-120 |
| Self-check tester | 50-100 |
| Resource list | 40-100 |

Tools should be **shorter** than reference docs. If a tool exceeds 150 lines → it's no longer a tool, it's a guide (move to playbooks/).

---

## §6 · Visual Affordance

Tools benefit from visual elements more than other file types:

```
✓ Numbered steps with bold action verbs
✓ Decision tables with checkmarks / x-marks
✓ Mermaid diagrams for decision trees
✓ "TL;DR" callouts at top
✓ Color-coded outcomes (🟢🟡🔴) where appropriate

✗ Long paragraphs
✗ Nested bullet lists > 2 levels
✗ Dense tables > 6 columns
```

Tools are designed to be **glanced at**, not read.

---

## §7 · Linking to Deeper Sources

Tools should always include a "Want more depth?" link:

```markdown
> **Want the formal version?** → See `compilers/how-to-design-engine-count.md` §2
```

This pattern lets the tool stay light while preserving the depth path.

---

## §8 · Common Failures

| Failure | Fix |
|---------|-----|
| Tool exceeds 150 lines | Move to playbooks/ — it's no longer a tool |
| Tool uses jargon without translation | Apply §4 user-layer language rule |
| Tool duplicates content from technical doc | Tool should be the user-friendly *gateway* to technical doc, not a copy |
| Tool has no clear "apply" steps | Pattern A/B/C all end with concrete action steps; add them |
| Tool lacks "when to use" line | Add at top — when to use is the single most important meta-info |

---

## §9 · Self-Check Before Handoff

```
☐ File fits one of three patterns (Card / Helper / Tester)
☐ "When to use" line at top
☐ Length within tool target (≤ 150 lines)
☐ Plain language (no jargon without translation)
☐ Concrete action steps present
☐ "Want more depth?" pointer to technical source
☐ Visual affordance (table / tree / step-list)
☐ 📍 Next-Read · 下一步 v2 footer (🧭 breadcrumb + 契约回执 + ≤4 trail; AP-59/62)
```

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/how-to-build-tools　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Building quick-start-card specifically | → `tools/quick-start-card.md` (Phase 6 reference) |
| Tool grew too large — move to playbook | → `compilers/how-to-build-playbooks.md` |
| Building Python utility (not Markdown tool) | → `compilers/how-to-build-scripts.md` |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

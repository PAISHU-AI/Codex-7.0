# How to Build Engines · Per-Engine File Compilation Spec

> **Role**: The recipe for compiling a single engine file (`engines/eXX-{name}.md`). Loaded by E03 Crystallizer when producing the `engines/` directory.
>
> **Read order**: On-demand · loaded once per engine being produced.

---

## §1 · What an Engine Is (and Isn't)

```
An engine is a self-contained, invocable unit of work in a Skill's pipeline.

IS:
  - Has a clear input contract
  - Has a clear output contract
  - Owns a specific stage of production / audit / refinement
  - Can be loaded on demand by hard routing

IS NOT:
  - A generic "helper" module
  - A bag of utility functions
  - A standalone Skill (it's a part, not the whole)
```

A file qualifies as an engine only if its responsibilities meet all four "IS" criteria.

---

## §2 · The 8 Required Sections (in order)

Every engine file MUST contain these sections:

| # | Section | Purpose |
|---|---------|---------|
| 1 | **§Role** declaration | What the engine owns (in 1-3 sentences); read-order trigger |
| 2 | **§Engine Position** | ASCII diagram showing where in the pipeline this engine sits |
| 3 | **§Core Responsibilities** | Table or numbered list of 2-5 specific duties |
| 4 | **§Input / Output Contract** | YAML or structured table; what comes in, what goes out |
| 5 | **§Detailed Methodology** | The actual rules / protocols / decision trees the engine applies |
| 6 | **§Anti-Patterns Bound** | Which APs this engine defends against; which it itself can violate |
| 7 | **§Failure Modes & Recovery** | Common failures + how to recover |
| 8 | **§Handoff** | Next engine + payload schema |

**Closing required**: Version footer + License + 📍 Next-Read · 下一步 v2 footer (🧭 breadcrumb + 契约回执 + ≤4 trail; next-read-protocol.md).

---

## §3 · §Role Declaration Pattern

```markdown
# EXX · {Capitalized-Name} — {Function} Engine

> **Role**: [1-3 sentences describing what this engine does, written in active voice]
> Where [comparison to other engines or stages], [this engine] is [distinguishing function].
>
> **Read order**: On-demand · loaded in [M-modes] [stage description].
>
> **Stage-Engine Mapping**: Implements PASTED Stage X ({Stage Name}).
```

The Role declaration is the first thing readers see — it must answer "why does this engine exist?" in under 100 words.

---

## §4 · §Engine Position ASCII Pattern

```markdown
## §1 · Engine Position

\`\`\`
[Previous Engine] → EXX {Name} → [Next Engine]

Position: [Specific position description in the pipeline]
[Why this position matters / what depends on this engine]
\`\`\`

[1-paragraph explanation of position significance]
```

The ASCII diagram is non-negotiable — it gives readers spatial intuition for the pipeline.

---

## §5 · §Detailed Methodology Section Guidelines

This is the largest section (usually 30-60% of file length). Common patterns:

| Engine type | Methodology pattern |
|------------|---------------------|
| **Production engines** (E01, E03) | Step-by-step protocol with explicit ordering |
| **Decision engines** (E02) | Decision trees / criteria matrices |
| **Audit engines** (E04, E05) | Check lists + scan procedures |
| **Strategic engines** (E10) | Question templates + judgment frameworks |
| **Repair engines** (E06) | Patch generation + safety protocols |
| **Test engines** (E07) | Test taxonomies + execution sequences |
| **Optimization engines** (E08) | Tradeoff frameworks + metric definitions |
| **Style engines** (E09) | Classification rubrics + density thresholds |

Pick the pattern matching your engine's job. Don't mix patterns.

---

## §6 · §Input / Output Contract YAML Pattern

```yaml
# Input from upstream engine (E[X-1])
input:
  field_1: type | description
  field_2: type | description

# Output to downstream engine (E[X+1])
output:
  field_1: type | description
  ...

# Side-effects (if any)
side_effects:
  - "files written / logs emitted / state changes"
```

Use YAML over English prose — engineers reading this need structure, not paragraphs.

---

## §7 · §Anti-Patterns Bound Table Pattern

```markdown
## §X · Anti-Patterns Bound to E{XX}

| AP | Risk | Defense at this engine |
|----|------|------------------------|
| AP-XX (P0) | [What goes wrong] | [How this engine prevents it] |
```

Two categories to cover:
- **APs this engine defends against** (caught here, not elsewhere)
- **APs this engine itself can violate** (if applicable; with self-defense mechanism)

---

## §8 · Length and Density Targets

| Engine complexity | Target line count |
|-------------------|-------------------|
| Simple (single-stage, narrow domain) | 100-130 lines |
| Standard (multi-stage, single-domain) | 150-200 lines |
| Complex (multi-stage, cross-domain or strategic) | 200-250 lines |
| Critical (e.g., E10 Strategic Court) | up to 280 lines |

**Density check**: Lines ÷ sections. If > 30 lines per section average → consider splitting. If < 8 → engine may be anemic (AP-16 risk).

---

## §9 · The Self-Check Before Handoff

```
☐ §Role declaration ≤ 100 words
☐ §Engine Position ASCII diagram present
☐ All 8 required sections present in order
☐ §Input/Output Contract uses YAML structure
☐ §Anti-Patterns Bound table includes both "defends against" and "can violate"
☐ §Failure Modes lists ≥ 3 modes with recovery
☐ §Handoff payload schema present
☐ Version + License footer
☐ 📍 Next-Read · 下一步 v2 footer: 🧭 breadcrumb + 契约回执 + ≤4 trail (next-read-protocol.md; AP-59/62)
☐ Line count within target range for engine complexity
☐ Cross-references to other engines / compilers / shared resolve
```

---

## §10 · Common Failures (and the AP that catches each)

| Failure | AP |
|---------|----|
| Engine has 2+ unrelated responsibilities | AP-02 (P1) |
| Engine file < 80 lines (anemic) | AP-16 (P1) |
| Engine file > 280 lines (bloated) | AP-15 derivative |
| §Input/Output Contract missing | AP-09 (P1) — missing Final Check equivalent |
| Engine claims authority over routing (master's job) | AP-01 (P0) |
| Engine doesn't define its position in the pipeline | AP-02 (P1) — boundary unclear |

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/how-to-build-engines　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Building a specific engine — check reference examples | → `engines/e01-stethoscope.md` (intent-capture pattern) |
| Need engine count decision | → `compilers/how-to-design-engine-count.md` |
| Run module quality gate after compile | → `compilers/compiler-quality-gate.md` |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

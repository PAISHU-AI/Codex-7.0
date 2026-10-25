# How to Build References · Cognitive-Foundation Compilation Spec

> **Role**: Recipe for compiling files in `references/` — the cognitive foundation and horizontal-reference layer. Where `shared/` carries rules and protocols, `references/` carries **understanding, vocabulary, and history**.
>
> **Read order**: On-demand · loaded when E03 produces references/ files.

---

## §1 · What Belongs in references/

```
references/ contains conceptual / lexical / historical resources:

  ✓ knowledge-map.md                  (cognitive foundation, philosophical)
  ✓ state-engineering-foundation.md  (theoretical layer, SC-01~05)
  ✓ loading-router.md                  (routing matrix, central index)
  ✓ register-glossary.md              (R1~R5 vocabulary, on-demand by chapter)
  ✓ glossary.md                        (terms / acronyms / domain words)
  ✓ faq.md                              (recurring questions answered)
  ✓ practice-handbook.md              (best practices distilled)
  ✓ case-library.md                    (anonymized real-world cases)
  ✓ schemas.md (if not split into schemas/)
  ✓ CHANGELOG-archive.md              (historical evolution)
  ✓ quality-audit-archive.md          (historical audits, ⚠️ AP-56 isolated)

  ✗ Hands-on tools                    → tools/
  ✗ Step-by-step workflows            → workflows/
  ✗ Rules and red lines                → shared/
  ✗ Replicable patterns                → templates/
```

The test: if the file primarily **teaches** or **defines** rather than instructs action → references/.

---

## §2 · The Three Tiers of references/ Files

### Tier R1 · Cognitive Foundation (required tier of the Skill)

```
knowledge-map.md
state-engineering-foundation.md

These are loaded on every Skill trigger. They establish the worldview.
Read before any production / diagnosis / decision.
```

### Tier R2 · Operational Reference (on-demand)

```
register-glossary.md (load chapter by chapter)
glossary.md
loading-router.md
faq.md
practice-handbook.md
case-library.md

Loaded when a specific question / context arises.
```

### Tier R3 · Historical Archive (optional, ⚠️ AP-56 isolated)

```
CHANGELOG-archive.md
quality-audit-archive.md

NEVER loaded during M4 self-audit (AP-56 contamination risk).
Loaded only for evolution-trend analysis AFTER current verdict is formed.
```

---

## §3 · Reference File Patterns

### Pattern A · Conceptual Foundation (knowledge-map.md style)

```markdown
# {Name} · Cognitive Foundation

> Role + read order

## §1 · Field Manifesto
[ASCII-banner statement of core philosophy]

## §2 · The {Domain} Equation
[Core equation or formula]

## §3-N · Conceptual Building Blocks
[Each concept in its own section]

## §M · Anti-Patterns to Internalize (summary)
[5-7 highest-impact APs, brief]

## §M+1 · Recursive Application
[How the Skill itself must obey these principles]

[Version + License + Next-Read]
```

### Pattern B · Operational Reference (loading-router.md, glossary.md style)

```markdown
# {Name} · {Function} Reference

> Role + when to consult

## §1 · Index or Master Table
[Quick-lookup table — usually the centerpiece]

## §2-N · Detailed Entries / Sections
[Per-entry detail or per-topic deep-dive]

## §M · Cross-Reference Map
[How this reference relates to others]

[Version + License + Next-Read]
```

### Pattern C · Historical Archive (CHANGELOG-archive.md style)

```markdown
# {Name} · Historical Archive

> ⚠️ AP-56 Anti-Contamination Notice
> Do NOT consult during current-version audit. For evolution trend only.

## Entries (newest first)

### [vX.Y · Date] — Brief

[Entry details]

---

### [vX.Y-1 · Date] — Brief

[Entry details]

[...continued...]
```

Pattern C does NOT have a Next-Read footer (it's terminal — you go back to master).

---

## §4 · Cross-Reference Density (references/ specific)

| references/ file | Expected reference pattern |
|------------------|---------------------------|
| knowledge-map.md | Referenced by every engine + master |
| state-engineering-foundation.md | Referenced by E07, anti-patterns AP-44~48 |
| loading-router.md | Referenced by master Progressive Loading section |
| register-glossary.md | Referenced by E09; loaded per-chapter not whole |
| glossary.md / faq.md | Referenced sparsely; entry points for users |
| Historical archives | Referenced minimally; ⚠️ NOT during M4 |

---

## §5 · The register-glossary Special Rule

`register-glossary.md` is a **chapter-loadable** reference. E09 loads only the chapter for the active register (R1-R5), never the full file.

This requires:
- Clear chapter headers (`## §R1 · Engineering Register`, etc.)
- Self-contained chapters (no chapter-to-chapter dependencies)
- An index at top mapping registers to chapter line numbers (for fast load)

Other references/ files do NOT need this chapter pattern — only register-glossary.

---

## §6 · Length Guidelines

| references/ file type | Target lines |
|----------------------|--------------|
| knowledge-map.md (foundation) | 150-220 |
| state-engineering-foundation.md | 120-180 |
| loading-router.md | 100-150 |
| register-glossary.md (with R1-R5 chapters) | 200-300 |
| glossary.md | 80-150 |
| faq.md | 60-120 |
| practice-handbook.md | 100-180 |
| case-library.md | 100-200 |
| Historical archives | unbounded (grows over time) |

---

## §7 · Common Failures in references/ Files

| Failure | AP | Fix |
|---------|----|----|
| references/ file contains action protocols | AP-02 (P1) | Move protocols to shared/; keep concepts in references/ |
| Conceptual file becomes too abstract to apply | (no AP, but useless) | Add concrete examples / recursive application sections |
| Historical archive consulted during M4 | **AP-56 (P0)** | Procedural defense: M4 SOP order enforcement |
| register-glossary loaded whole | (no AP, but wasteful) | E09 must load by chapter, not entire file |

---

## §8 · Self-Check Before Handoff

```
☐ File fits one of the three patterns (Foundation / Operational / Archive)
☐ Tier classification clear (R1/R2/R3)
☐ Cross-references resolve
☐ register-glossary uses chapter pattern if applicable
☐ Historical archives carry ⚠️ AP-56 warning at top
☐ Length within target range
☐ 📍 Next-Read · 下一步 v2 footer present (except archives): 🧭 breadcrumb + 契约回执 + ≤4 trail (AP-59/62)
☐ Version + License footer
```

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/how-to-build-references　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Building knowledge-map | → `references/knowledge-map.md` (reference example) |
| Building register-glossary chapters | → `engines/e09-register.md` (chapter-loading rules) |
| Worried about AP-56 archive contamination | → `shared/anti-patterns.md` (AP-56 deep) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

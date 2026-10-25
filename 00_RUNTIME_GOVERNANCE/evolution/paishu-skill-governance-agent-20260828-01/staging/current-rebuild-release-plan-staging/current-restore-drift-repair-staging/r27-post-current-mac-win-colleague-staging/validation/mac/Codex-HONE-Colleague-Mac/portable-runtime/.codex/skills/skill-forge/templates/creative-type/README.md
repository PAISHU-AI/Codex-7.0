# Creative-Type Paradigm Template

> Paradigm-specific guidance for Skills whose primary output is creative artifacts with variation (blog posts / images / scripts / designs).

---

## §1 · When to Pick Creative Paradigm

```
Choose Creative when:
  ✓ Output is content (not decisions, not analysis)
  ✓ Two runs on same input produce DIFFERENT valid outputs
  ✓ Quality judged by aesthetic + functional criteria
  ✓ Variation is a feature, not a bug

Don't pick Creative when:
  ✗ Output must be deterministic / reproducible → Engineering instead
  ✗ Output is a decision recommendation → Strategy instead
  ✗ Output's primary purpose is teaching → Educational instead
```

---

## §2 · Primary Register

```
Primary: R3 (Creative)
Secondary acceptable: R4 (Educational) if the Skill explains its choices
                       R5 (Commercial) if the Skill writes for conversion

Pollution-word concerns:
  - R1 invaders: clinical precision dropped in artistic context
  - R2 invaders: tradeoff phrasing where flow should carry
  - R5 invaders: marketing intensifiers where craft is wanted
```

See `references/register-glossary.md` §R3 for full vocabulary field + density target.

---

## §3 · Recommended Engine Pattern

```
Standard 5-engine A2 Creative:
  E1 Intent Capture         (E01 Stethoscope role)
  E2 Type Selection          (E02 Surveyor role)
  E3 Generate Variants       (creative-paradigm specific)
  E4 Quality Audit           (E04 Gatekeeper role)
  E5 Register Pass           (E09 Register role)

If 7 engines needed:
  + E6 Variant Selection     (pick from N candidates)
  + E7 Polish                (final refinement)
```

The defining engine is "Generate Variants" — Creative Skills produce MULTIPLE outputs and let the user pick, or produce ONE with explicit aesthetic choices visible.

---

## §4 · Creative-Specific Anti-Patterns

| AP | Risk | Defense |
|----|------|---------|
| AP-49 (P0) | Register drift toward generic blog voice | E09 enforces 70% R3 dominance |
| AP-53 case-level | All variants similar; appearing creative but actually uniform | E07 variant-test enforces diversity |
| Creative-specific | Output too aggressive variation; loses coherent voice | Honest reservation: user's voice must be recognizable |

---

## §5 · Creative Skill Examples

```
case-01: Productivity blog (A2, 5 engines, R3 primary)
case-05: Brand voice multi-channel (A3, 9 engines, R3+R5 hybrid)

See examples/case-library.md for detailed walkthroughs.
```

---

## §6 · The Voice-Recognition Test

```
Jobs-seat L1 question for Creative Skills:
  "Would the user recognize their own voice in this output?"

If the answer is "the output sounds generic blog voice" → register drift
If the answer is "the output sounds like another writer the model trained on" → identity issue
If the answer is "yes, this sounds like me" → voice recognition achieved

This test is harder than functional correctness. A Creative Skill that
generates technically-correct prose nobody would attribute to you = failure.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：模板层 · templates/creative-type/README　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Paradigm gallery reference | → [`../../shared/architecture-gallery.md`](../../shared/architecture-gallery.md) |
| R3 register details | → [`../../references/register-glossary.md`](../../references/register-glossary.md) |
| Universal base skeleton | → [`../architectural-skill-base/README.md`](../architectural-skill-base/README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

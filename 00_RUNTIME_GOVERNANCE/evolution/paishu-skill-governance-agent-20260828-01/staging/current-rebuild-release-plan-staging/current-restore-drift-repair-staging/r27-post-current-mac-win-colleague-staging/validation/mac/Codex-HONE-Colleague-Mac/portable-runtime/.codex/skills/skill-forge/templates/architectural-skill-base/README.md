# Architectural Skill Base · Universal Foundation

> Role: The paradigm-agnostic foundation for any new skill-forge Skill.
> Three skeletons here cover the most-replicated structures.

---

## §1 · What's in This Directory

```
architectural-skill-base/
├── README.md                  ← this file
├── SKILL-md-skeleton.md       ← master control skeleton
├── engine-skeleton.md         ← single-engine skeleton
└── shared-skeleton.md         ← shared/ resource skeleton
```

These three cover the highest-frequency authoring tasks. Other file types (references / templates / workflows / etc.) follow their `how-to-build-*.md` specs directly without skeleton scaffolding.

---

## §2 · How to Use

### Step 1 · Copy the relevant skeleton

```bash
# For a new Skill's master control:
cp templates/architectural-skill-base/SKILL-md-skeleton.md path/to/your-skill/SKILL.md

# For a new engine:
cp templates/architectural-skill-base/engine-skeleton.md path/to/your-skill/engines/e0X-name.md

# For a new shared resource:
cp templates/architectural-skill-base/shared-skeleton.md path/to/your-skill/shared/your-resource.md
```

### Step 2 · Fill placeholders

Walk through each `<UPPERCASE-HYPHENATED>` placeholder; replace with actual content. Each `[bracketed instruction]` tells you what kind of content belongs in that spot.

### Step 3 · Augment with paradigm-specific variant

If your Skill's paradigm is Creative / Engineering / Strategy / Educational, also consult the matching paradigm subdirectory for paradigm-specific guidance.

### Step 4 · Verify against compiler spec

After filling, cross-check against the compiler spec (`compilers/how-to-compile-SKILL-md.md`, `compilers/how-to-build-engines.md`, `compilers/how-to-build-shared.md`). The skeleton is a starting point; the spec is the contract.

---

## §3 · What These Skeletons Cover

| Skeleton | Covers | Doesn't cover |
|----------|--------|---------------|
| `SKILL-md-skeleton` | Frontmatter + 18 required sections + footer | Skill-specific content (your domain knowledge) |
| `engine-skeleton` | 8 required sections + input/output contract + AP bindings | Engine-specific methodology |
| `shared-skeleton` | 3 patterns (Catalog / Protocol / Gallery) + authority hierarchy | Specific catalog entries or protocol details |

---

## §4 · Engine File Naming Convention

```
engines/eXX-{name}.md

XX = two-digit zero-padded engine number (e01, e02, ..., e10, e11)
name = lowercase-hyphenated descriptive name

Examples:
  engines/e01-stethoscope.md    (intent capture)
  engines/e02-surveyor.md       (type selection)
  engines/e09-register.md       (register pass)
  engines/e10-strategic-court.md (L1 audit)

Skipped numbers (e.g., engines without E06) are intentional, not gaps.
```

---

## §5 · Don't Skip Sections

```
A template that's missing required sections will fail compiler-quality-gate
Check 2 (spec match). Common mistakes:

  ✗ Removing "Anti-Patterns Bound" because "I don't have any APs yet"
    → Every engine has APs it defends against; identify them

  ✗ Removing "Failure Modes" because "errors won't happen"
    → They will; documenting recovery is engineering, not paranoia

  ✗ Removing "Handoff" because "I'll figure out the contract later"
    → Later = never; specify input/output now while context is fresh
```

If a section truly doesn't apply to your case, leave the section header with a brief justification ("Failure modes: none — this engine is pure transformation with no I/O dependencies"). Compiler-quality-gate accepts justified omissions; it rejects silent skips.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：模板层 · templates/architectural-skill-base/README　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Starting master control | → [`./SKILL-md-skeleton.md`](./SKILL-md-skeleton.md) |
| Adding an engine | → [`./engine-skeleton.md`](./engine-skeleton.md) |
| Adding a shared resource | → [`./shared-skeleton.md`](./shared-skeleton.md) |
| Return to templates index | → [`../INDEX.md`](../INDEX.md) |

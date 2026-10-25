# Shared Resource Skeleton · Cross-Engine Resource Template

> Copy to `<YOUR-SKILL>/shared/<resource-name>.md`. Pick the pattern matching your file type.
> Verify against [`../../compilers/how-to-build-shared.md`](../../compilers/how-to-build-shared.md) §2 (three patterns).

---

## Three Patterns to Choose From

Pick ONE pattern based on what your shared/ file does:

| Pattern | Use when | Example |
|---------|----------|---------|
| **A · Rule Catalog** | Listing rules / defects / items in a table | `anti-patterns.md`, `audit-checklist.md` |
| **B · Protocol Specification** | Defining a multi-step protocol with iron rules | `packaging-protocol.md`, `delivery-protocols.md` |
| **C · Reference Gallery** | Cataloging variants / paradigms / patterns | `architecture-gallery.md` |

---

## Pattern A · Rule Catalog (copy below this line)

```markdown
# <Catalog Name>

> **Role**: <WHAT-THIS-CATALOG-DOES>. Invoked by <WHICH-ENGINES>.
> **Read order**: On-demand · loaded when <TRIGGER-CONDITION>.

---

## §1 · Categorization

[Tier / Category / Severity breakdown explanation]

| Tier | Definition |
|------|-----------|
| <TIER-1> | <DESCRIPTION> |
| <TIER-2> | <DESCRIPTION> |

---

## §2 · Catalog Table

| ID | Name | Trigger | Detection | Resolution |
|----|------|---------|-----------|-----------|
| <ID-1> | <NAME> | <WHEN-IT-FIRES> | <HOW-TO-DETECT> | <RECOVERY> |
| <ID-2> | <NAME> | <WHEN-IT-FIRES> | <HOW-TO-DETECT> | <RECOVERY> |

---

## §3 · Deep Definitions for Critical Items

### <ID-1> · <NAME>

[Detailed prose for the 3-5 most important entries. Include:
 - Why this matters
 - Common manifestations
 - How to prevent
 - How to repair if triggered]

---

## §4 · Cross-Reference Index

| Catalog entry | Engines / scripts that reference it |
|---------------|-------------------------------------|
| <ID-1> | <ENGINE-OR-SCRIPT-1>, <ENGINE-OR-SCRIPT-2> |

---

**Version**: v0.1 · <EDITION> · <YYYY-MM>
**Author**: <YOUR-NAME> | **License**: <LICENSE-REFERENCE>

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：<MODE/ZONE> · <this-file>　|　回主控校准 → SKILL.md
> 契约回执：<本文件产出一句话> → <下一步一句话>

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| <CONTEXT> | → `<FILE>` |
| 走了 ≥<K> 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |
```

---

## Pattern B · Protocol Specification (copy below this line)

```markdown
# <Protocol Name>

> **Role**: <WHAT-THIS-PROTOCOL-DOES>. Iron rule (if any) below.

---

## §0 · Iron-Rule Hard Constraint

\`\`\`
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
              <PROTOCOL-NAME> IRON RULE:

   <SPECIFIC-IMMUTABLE-RULE>

   Any violation = AP-<XX> P0 Blocker.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
\`\`\`

[Why this rule exists]
[How it's enforced]

---

## §1 · Protocol Layers

| Layer | Purpose | Owner |
|-------|---------|-------|
| <LAYER-1> | <PURPOSE> | <RESPONSIBLE-ENGINE> |
| <LAYER-2> | <PURPOSE> | <RESPONSIBLE-ENGINE> |

---

## §2 · Step-by-Step Procedure

### Step 1 · <ACTION>
<DETAILS>

### Step 2 · <ACTION>
<DETAILS>

### Step 3 · <ACTION>
<DETAILS>

---

## §3 · Failure Modes & Recovery

| Mode | Trigger | Recovery |
|------|---------|----------|
| <MODE-1> | <TRIGGER> | <RECOVERY> |

---

## §4 · Final Check

\`\`\`
☐ <CHECK-1>
☐ <CHECK-2>
☐ <CHECK-3>
\`\`\`

---

**Version**: v0.1 · <EDITION> · <YYYY-MM>
**Author**: <YOUR-NAME> | **License**: <LICENSE-REFERENCE>

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：<MODE/ZONE> · <this-file>　|　回主控校准 → SKILL.md
> 契约回执：<本文件产出一句话> → <下一步一句话>

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| <CONTEXT> | → `<FILE>` |
| 走了 ≥<K> 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |
```

---

## Pattern C · Reference Gallery (copy below this line)

```markdown
# <Gallery Name>

> **Role**: <WHAT-THIS-GALLERY-DOES>. Use cases below.

---

## §1 · Gallery Index

[Quick-look table of all entries]

| Entry | When to use | Hallmark |
|-------|-------------|----------|
| <ENTRY-1> | <SCENARIO> | <DEFINING-CHARACTERISTIC> |
| <ENTRY-2> | <SCENARIO> | <DEFINING-CHARACTERISTIC> |

---

## §2 · <ENTRY-1>

**Use when**: <SPECIFIC-CONDITION>
**Defining characteristics**:
- <CHAR-1>
- <CHAR-2>

**Typical applications**:
- <APP-1>
- <APP-2>

**Structure pattern**:
\`\`\`
<ASCII-OR-CODE-STRUCTURE>
\`\`\`

**Common pitfalls**:
- <PITFALL-1>
- <PITFALL-2>

---

## §3 · <ENTRY-2>

[Same structure as §2 for next entry]

---

## §N · Selection Decision Tree

\`\`\`
<DECISION-TREE-FOR-PICKING-AMONG-GALLERY-ENTRIES>
\`\`\`

---

**Version**: v0.1 · <EDITION> · <YYYY-MM>
**Author**: <YOUR-NAME> | **License**: <LICENSE-REFERENCE>

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：<MODE/ZONE> · <this-file>　|　回主控校准 → SKILL.md
> 契约回执：<本文件产出一句话> → <下一步一句话>

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| <CONTEXT> | → `<FILE>` |
| 走了 ≥<K> 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |
```

---

## Choosing Among Patterns

```
You're listing items with severity tiers          → Pattern A (Rule Catalog)
You're defining a step-by-step procedure          → Pattern B (Protocol)
You're cataloging variants for selection          → Pattern C (Gallery)
Your file has ONE iron rule + multi-step content  → Pattern B
Your file is a lookup table for engine reference  → Pattern A
None of these fit                                  → reconsider: maybe it's
                                                      not a shared/ file
                                                      (try references/?)
```

---

## Authority Principle for All Three Patterns

```
shared/ files declare rules; they DO NOT override SKILL.md.

If SKILL.md says X and shared/ says not-X → shared/ is wrong (AP-01 violation).
```

This authority hierarchy is non-negotiable. Document it explicitly in your file.

---

## Length Guidelines

| Shared file type | Target lines |
|------------------|--------------|
| Rule Catalog (small) | 80-130 |
| Rule Catalog (large, e.g., anti-patterns) | 150-220 |
| Protocol Specification | 130-180 |
| Reference Gallery | 120-200 |

---

## Verification Checklist

- [ ] Pattern selected and matches the file's purpose
- [ ] All required sections present per chosen pattern
- [ ] Cross-references to other shared/ files or compilers/ resolve
- [ ] No `<PLACEHOLDER>` markers remain
- [ ] Iron rule §0 present if Pattern B
- [ ] Length within target range
- [ ] Authority hierarchy declared (subordinate to SKILL.md)
- [ ] 📍 Next-Read · 下一步 v2 footer: 🧭 breadcrumb + 契约回执 + ≤4 trail (`references/next-read-protocol.md`)

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：模板层 · 共享资源骨架 · templates/architectural-skill-base/shared-skeleton　|　回主控校准 → SKILL.md
> 契约回执：已套共享资源骨架(三种 Pattern + v2 footer) → 下一步套主控/引擎或对照规范

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 套主控骨架 | → [`./SKILL-md-skeleton.md`](./SKILL-md-skeleton.md) |
| 套引擎骨架 | → [`./engine-skeleton.md`](./engine-skeleton.md) |
| footer / 链式自导航标准 | → [`../../references/next-read-protocol.md`](../../references/next-read-protocol.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

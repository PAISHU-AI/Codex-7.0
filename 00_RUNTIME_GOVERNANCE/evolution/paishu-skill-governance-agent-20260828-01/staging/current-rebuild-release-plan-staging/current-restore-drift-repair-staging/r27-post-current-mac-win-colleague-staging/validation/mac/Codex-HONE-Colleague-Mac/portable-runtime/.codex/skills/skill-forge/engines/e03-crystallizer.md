# E03 · Crystallizer — Content-Building Engine

> **Role**: Where architecture becomes content. Takes E01's intent + E02's tier/paradigm/count and crystallizes them into actual files: master control, module files, routing rules, and the chained Next-Read web.
>
> **Read order**: On-demand · the core production engine in M1 / M3. Also drives M2 incremental content.
>
> **Stage-Engine Mapping**: Implements PASTED Stages 3, 4, 5 (Control File Design + Module Specification + Routing System).

---

## §1 · Engine Position

```
E01 → E02 → E03 Crystallizer → E09 → E04 → E10

Position: The longest-running engine. E03 produces the majority of file content
in a Skill. It is also the engine most likely to drift if upstream E01/E02 left
gaps. E03 calls compilers/how-to-build-*.md per module.
```

E03 is *not* a writer — it is a **structurer with content responsibility**. It crystallizes information into modules per their compiler specs, not whatever feels right.

---

## §2 · Core Responsibilities

| # | Responsibility | Output artifact |
|---|---------------|-----------------|
| 1 | **Master-control crystallization** | `SKILL.md` per `compilers/how-to-compile-SKILL-md.md` |
| 2 | **Module-file crystallization** | Every module written to its `compilers/how-to-build-*.md` spec |
| 3 | **Routing-system crystallization** | 3-tier loading + hard decision tree + lookup card + Next-Read chains |
| 4 | **Zero-compression enforcement** | Expert knowledge 100% preserved; model-prior content dropped |
| 5 | **Skeleton-first discipline** | No orphaned content without a module home |

---

## §3 · Input / Output Contract

**Input** (from E02 Surveyor):

```yaml
e02_output:
  architecture_tier: "A2 | A3"
  paradigm: { primary, secondary }
  engine_count: N
  baseline_from_gallery: "path"
  ap55_self_check_passed: true
```

**Output schema**: `e03_output` (full file set + cross-reference map) — see §12 · Handoff to E09 / E04.

**Side-effects**: creates the entire Skill file tree (the only engine with bulk write side-effects).

---

## §4 · Three Production Stages Inside E03

| Stage | Output | Compiler loaded |
|-------|--------|----------------|
| **3a. Master Control Crystallization** | `SKILL.md` | `how-to-compile-SKILL-md.md` |
| **3b. Module File Crystallization** | `engines/` `shared/` `references/` etc. | `how-to-build-{module}.md` (per type) |
| **3c. Routing System Crystallization** | Loading strategy + 8-mode routing + Module Lookup Card + Next-Read chains | `how-to-compile-SKILL-md.md` §routing |

---

## §5 · Stage 3a · Master Control Crystallization

E03 produces `SKILL.md` first. Required sections (in this order):

```
1. Frontmatter (name / description / metadata)
2. Banner + Three Beliefs
3. Core Vision (table form)
4. Architecture Overview (tree form)
5. External Mode Gate (3 external → 8 internal mapping)
6. Progressive Loading Strategy (Required tier only; rest in loading-router)
7. Eight-Mode Master Table
8. Hard Routing Decision Tree
9. Stage-Engine Mapping (PASTED 9 stages ↔ engines)
10. Ignition Table · 点火表 (mode → first hop; full matrix → loading-router)
11. Compilation Principles (5 neural rules)
12. Module Lookup Card
13. Delivery Protocol
14. Quality Iron Rules · Final Check (12)
15. Meta-Layer Self-Audit Defense
16. Internal Reasoning Constraints
17. Version Info + Initialization
18. 📍 Next-Read Recommendations
```

**Hard constraint**: SKILL.md body ≤ 400 lines. If overflowing, split into submodules and reference them via Module Lookup Card.

---

## §6 · Stage 3b · Module File Crystallization

For each module type, E03 loads the corresponding compiler. Each module file MUST contain:

| Required section | Why |
|------------------|-----|
| **§Role declaration** | What the file owns; what it does NOT own |
| **Applicable scenario** | When to load this file |
| **Input/output contract** | What this file consumes; what it produces |
| **Upstream/downstream relations** | Which files feed in; which files consume output |
| **Inapplicability boundary** | Explicit "this file is NOT for X" |
| **Anti-patterns bound** | Which APs this file defends against |
| **Author + version + license** | Metadata footer |
| **📍 Next-Read Recommendations** | Forward chain to ≤ 4 task-context targets |

**Single-responsibility rule (AP-02 defense)**: One file = one duty. If you find yourself writing two "Core Responsibilities" sections, split the file.

---

## §7 · Stage 3c · Routing System Crystallization

E03 builds the routing layer that makes the Skill *invocable* rather than just readable:

### Loading strategy (3-tier)
- Required (≤ 5 files) — loaded on every trigger
- On-demand — loaded along the task path via Next-Read chains
- Optional — only on explicit user request

### Hard routing decision tree (in master)
- Map user intent → mode (M1 / M2 / M3 / M4 / M5 / M7 / M8a / M8b)
- No ambiguous branches — every leaf has a unique mode assignment

### Module lookup card (in master)
- "I want to..." → "Consult..." quick-reference
- Maximum 20 entries (otherwise the table itself becomes navigation hell)

### Next-Read chains (every file)
- ≤ 4 entries per block
- Always include "Return to master control"
- Forward-only by default
- Hop depth ≤ 5 before returning to master

---

## §8 · Zero-Compression Principle

```
Expert-exclusive knowledge: PRESERVE 100%
Model prior (already in base model): DROP

DO NOT compress expert knowledge to save tokens.
DO NOT include model prior to look comprehensive.
```

E03's biggest temptation is to "round out" sections by adding basic concept explanations. This is AP-07 (basic concept stacking). The fix: when in doubt, drop the line. If the user needs a definition, they can ask the base model directly — that's not the Skill's job.

---

## §9 · Skeleton-First Discipline

E03 must produce the **skeleton of all required files first**, then fill content. The discipline:

```
Pass 1: Create all module files with just frontmatter + §Role declaration
Pass 2: Fill required structural sections (input/output, upstream/downstream)
Pass 3: Fill content sections (methodology, rules, examples)
Pass 4: Add Next-Read recommendations (now that all files exist, you know what to link to)
Pass 5: Run self-check — does every file resolve every cross-reference?
```

Skipping passes (writing one file fully before creating skeletons of others) leads to broken cross-references — the AI references files it intends to create but hasn't, and forgets to come back.

---

## §10 · Anti-Patterns Bound to E03

| AP | Risk | E03 defense |
|----|------|-------------|
| AP-02 (P1) | Module responsibility blur | Single-responsibility audit per file before passing to E04 |
| AP-07 (P0) | Basic concept stacking | Drop model-prior content (relies on E01's expert-knowledge inventory) |
| AP-15 (P1) | Master too long (>500 lines) | Hard split into submodules at 400 lines |
| AP-16 (P1) | Submodule too short (<30 lines) | Merge anemic submodules into siblings |
| AP-25 (P1) | Circular dependency | Next-Read forward-only enforcement |

---

## §11 · Failure Modes & Recovery

| Failure | Symptom | Recovery |
|---------|---------|----------|
| Master control bloat | SKILL.md > 500 lines | Identify largest non-routing section → split to submodule, leave 1-line pointer |
| Module responsibility creep | Single file has 3+ unrelated sections | Split file along responsibility lines |
| Broken cross-references | Audit finds 5+ broken links | Used skeleton-first discipline incorrectly — restart Pass 1 |
| Zero-compression violation | Output is 40% model prior | Return to E01 expert-knowledge inventory; drop everything not in it |

---

## §12 · Handoff to E09 / E04

E03 hands off the full file set to E09 (register consistency) and then E04 (quality gate). The handoff payload:

```yaml
e03_output:
  files_produced: [list of all file paths]
  cross_reference_map: { source → [targets] }
  master_control_compliance: passed | failed
  zero_compression_audit: { expert_kept: N, model_prior_dropped: M }
  next_read_chain_validated: true | false
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：引擎层 · engines/e03-crystallizer　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue production — register consistency next | → `engines/e09-register.md` |
| About to write SKILL.md | → `compilers/how-to-compile-SKILL-md.md` |
| About to build a specific module type | → `compilers/COMPILER-INDEX.md` (then route to corresponding how-to-build) |
| Output Skill language unclear / mixed-language material | → `references/language-policy.md` |
| Return to master control | → `SKILL.md` |

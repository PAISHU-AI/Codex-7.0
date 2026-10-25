# How to Design Engine Count · Architecture-Tier Decision Tree

> **Role**: Decides how many engines a produced Skill should have (3 / 5 / 7 / 9 / 12+). Loaded by E02 Surveyor after type-selection. Carries the **AP-55 dual-criteria reverse guardrail** — the single most important defense against over-architecting.
>
> **Read order**: On-demand · loaded in M1 / M3 right after E02 tier selection.

---

## §1 · The Engine-Count Spectrum

```
3-engine  : A2 minimal. Single transformation chain.       (input → process → output)
5-engine  : A2 standard. Adds quality + a specialty.       (+ verify + specialty)
7-engine  : A2 rich. Adds register and audit layers.       (+ register + audit)
9-engine  : A3 standard. The skill-forge / skill-builder pattern (minus E10).
12+-engine: A3 complex. Multi-stage with cross-domain mechanisms.
```

**No fractional counts**. Pick from {3, 5, 7, 9, 12+}, never 4 or 6 or 8. The jumps reflect natural complexity boundaries; intermediate counts hide a duty-blurring problem.

---

## §2 · The AP-55 Dual-Criteria Self-Check (MANDATORY)

After tentatively selecting an engine count, E02 MUST run this two-layer check. Any failure forces downgrade.

### Layer 1 · Red-Line Tests (any "yes" → mandatory downgrade)

```
R1. Would the user invoke this Skill less than 1x per WEEK?
    YES → Skill Asset(t) is sub-threshold. The depreciation rate exceeds usage rate.
          Downgrade or abandon.

R2. Does the base model's prior knowledge cover ≥ 80% of the content?
    YES → Expert Knowledge(t) − Model Prior(t) ≈ 0.
          Building a Skill here is token-waste. Downgrade or abandon.
```

### Layer 2 · Vote Layer (≥ 2 "yes" → mandatory downgrade)

```
C1. Can the core commitment fit in ≤ 200 words?
    "Forge methodology into Skill assets, with 10 engines, 61 anti-patterns, L1 court,
     ZIP/.skill format, ..."
    If yes — the commitment is small. Heavy architecture is over-engineered.

C2. Does the Skill need fewer than 3 engines?
    If yes — you're below A2 minimal. This is genuinely a Prompt or a script, not
    a Skill.

C3. Is there NO cross-domain collaboration?
    Cross-domain = mechanisms (e.g., TWR task-website resolver) / external API calls
    / multi-platform protocols.
    If yes — single-domain Skills rarely need 9+ engines.
```

**Voting verdict**:
- 0 yes  → current count is right
- 1 yes  → review but probably right
- 2+ yes → DOWNGRADE one tier (e.g., 9 → 7, or 7 → 5)
- 3 yes  → DOWNGRADE two tiers (e.g., 9 → 5, or 7 → 3)

---

## §3 · The Downgrade Actions

When AP-55 fires, E02 has three options:

```
Option A · Reduce engine count
  Stay in skill-forge, but drop to lower tier (9 → 7, etc.).
  Use when the Skill's value is real but the architecture was over-projected.

Option B · Send user to Prompt-engineering
  This isn't a Skill — it's a tuned Prompt.
  Use when both R1 AND R2 fail (low usage + high model coverage).

Option C · Send user to legacy A0/A1 tooling
  This is a Skill but a thin one (out of skill-forge Genesis scope).
  Use when 3+ vote-layer fails but red-line is clean.
```

E02 communicates the chosen option clearly to the user with reasoning. Never silently downgrade — the user must understand why.

---

## §4 · Reference Skill Designs (calibration anchors)

### 3-Engine Skill (A2 minimal)

```
Example: "Markdown beautifier" Skill
- E1: Read input
- E2: Apply transformations
- E3: Output formatted result

Use case: Single transformation, no quality / audit / register concerns.
Total file count: ~10-15 files.
```

### 5-Engine Skill (A2 standard)

```
Example: "API documentation generator" Skill
- E1: Parse source
- E2: Extract semantic structure
- E3: Generate doc content
- E4: Validate completeness
- E5: Format and output

Use case: Single-domain, needs validation. No register diversity, no strategic audit.
Total file count: ~25-35 files.
```

### 7-Engine Skill (A2 rich)

```
Example: "Code refactor advisor" Skill
- E1: Analyze codebase
- E2: Identify refactor candidates
- E3: Propose refactor patterns
- E4: Validate against tests
- E5: Verify register (consistent code style)
- E6: Self-audit (anti-patterns)
- E7: Deliver report

Use case: Single-domain, but enough complexity to need register + self-audit.
Total file count: ~35-50 files.
```

### 9-Engine Skill (A3 standard — the skill-forge / skill-builder pattern minus E10)

```
Example: skill-forge itself (minus E10 = 9; with E10 = 10)
- E1: Intent capture
- E2: Type selection
- E3: Content production
- E4: Quality gate
- E5: System audit
- E6: Precision compilation
- E7: Iterative testing
- E8: Description optimization
- E9: Register control

Use case: Multi-mode (M1/M2/M3/M4/M5/M7/M8a/M8b), production-grade.
Total file count: ~80-100 files.
```

### 12+-Engine Skill (A3 complex)

```
Example: Hypothetical "multi-platform deployment orchestrator"
- All 9 engines above PLUS
- E10: Platform detection
- E11: Credential management
- E12: Rollback coordination
- E13: Cross-platform schema mediation

Use case: Cross-domain mechanisms required. Likely involves external APIs or
multi-platform protocols.
Total file count: ~120+ files.
```

---

## §5 · Anti-Pattern Bindings

| AP | Risk | Defense in this compiler |
|----|------|--------------------------|
| **AP-55 (P0)** | Over-architecting | Dual-criteria self-check (§2) |
| **AP-51 (P0)** | Single-file mis-product | Genesis tier rubric in §1 (3 is the floor) |
| AP-13 (P0) | Architecture without evidence | Reference designs in §4 anchor decisions |
| AP-16 (P1) | Submodule too short | If engine count is too high, individual engines become anemic |

---

## §6 · Worked Decision Example

User input: "I want a Skill that helps me write engaging blog posts about productivity."

```
E01 sufficiency: 80% (clear domain, clear deliverable, clear user)
E02 type selection: Creative paradigm
E02 tentative engine count: 7 (engaging blog requires register + audit)

AP-55 dual-criteria self-check:
  R1: User frequency? "Maybe 1-2 posts per week" → NO (passes)
  R2: Model prior coverage? "Base model writes decent blog posts" → ~70% → NO (passes)

  C1: Core commitment ≤ 200 words?
      "Write engaging productivity blog posts with consistent register, anti-cliché
       scanning, and structural pacing" — ~25 words → YES
  C2: Engines < 3? No → NO (passes)
  C3: No cross-domain? Yes (just blog content, no external APIs) → YES

  Vote tally: 2 yes (C1 + C3) → DOWNGRADE one tier

Final decision: 5-engine Skill (A2 standard), not 7-engine.

Communication to user:
  "Your Skill's core commitment is concise and single-domain. A 7-engine architecture
   would be over-built. Recommending 5 engines: intent / generate / register / cliché-
   scan / output. If you find you need more sophistication later, M2 Upgrade can add
   engines."
```

---

## §7 · The Self-Check Before Handoff

After engine count is locked, E02 verifies:

```
☐ Count is in {3, 5, 7, 9, 12+}
☐ AP-55 dual-criteria self-check executed (R1/R2 + C1/C2/C3 all answered)
☐ Final count justified with reference to §4 calibration anchors
☐ User informed of count + reasoning (especially if downgraded)
☐ Architecture tier set (A2 for 3-7; A3 for 9-12+)
☐ Paradigm + count combination present in shared/architecture-gallery.md (or flagged as novel)
```

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/how-to-design-engine-count　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| User says "but I want more engines anyway" | → `playbooks/decide-or-not.md` |
| Need paradigm gallery reference | → `shared/architecture-gallery.md` |
| Now ready to compile master control | → `compilers/how-to-compile-SKILL-md.md` |
| Worried about AP-55 / AP-51 | → `shared/anti-patterns.md` |

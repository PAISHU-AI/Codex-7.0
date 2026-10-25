# E08 · Calibrator — Description-Optimization Engine

> **Role**: Tunes the `description` field of a Skill — the single most consequential string in any architectural Skill, because it determines whether the Skill triggers at all. E08 optimizes for trigger precision (no overlap, no missing scenarios) while defending against overfitting to specific test cases.
>
> **Read order**: On-demand · primary engine in M8b Optimize · invoked when E07 recommendations target the trigger layer.
>
> **Stage-Engine Mapping**: Implements PASTED Stage 8 (Maintenance & Evolution · description tuning).

---

## §1 · Engine Position

```
[Skill with trigger problems] → E08 Calibrator → [Optimized description + eval data]

M8b Optimize:        E08 standalone (description-tuning focus)
E07 → E08 forwarding: When E07 finds trigger overlap / missing-trigger problems
```

E08 operates on **one field** — the frontmatter `description`. Its precision matters because:

```
description ≤ 1024 chars (Anthropic hard limit, AP-36 P0)
description determines which Skill the platform invokes
description is the user's first contact with the Skill's identity
```

A few characters here can mean the difference between a Skill that triggers correctly 95% of the time vs 60%.

---

## §2 · Core Responsibilities

| # | Responsibility | Output artifact |
|---|---------------|-----------------|
| 1 | **Description optimization** | Rewritten frontmatter `description` within the 1024-char budget (AP-36) |
| 2 | **Anti-overfitting enforcement** | Trigger generalization beyond the observed failure set |
| 3 | **Eval-set protocol** | Recall / precision / F1 before-after metrics |
| 4 | **Character-budget squeeze** | Inventory-style filler removed; trigger phrases preserved |
| 5 | **Changelog-ready diff** | Pre-written description-change entry |

---

## §3 · Input / Output Contract

**Input**: skill frontmatter + trigger-failure evidence (user reports or E07 forwarding).

**Output schema**: `e08_output` (description diff + eval metrics) — see §11 · Handoff.

**Side-effects**: edits exactly one field — frontmatter `description`. Nothing else.

---

## §4 · The Three Optimization Targets

E08 simultaneously optimizes three properties:

| Target | What it means | Failure if absent |
|--------|---------------|-------------------|
| **Trigger Recall** | The description triggers on all relevant scenarios | Skill misses real use cases |
| **Trigger Precision** | The description does NOT trigger on irrelevant scenarios | Skill triggers on wrong tasks → bad output |
| **Character Budget** | description ≤ 1024 chars (target ≤ 1020 for safety margin) | AP-36 P0 Blocker |

The optimization is **a three-way tradeoff** — squeezing recall often hurts precision; squeezing precision often hurts recall; both compete with the character budget.

---

## §5 · The Anti-Overfitting Rule

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   DO NOT optimize description to pass SPECIFIC test cases at the cost of
   GENERALIZATION CAPACITY.

   If E07 reports "test case X failed to trigger" → DO NOT just add the exact
   wording from test X into the description. That's overfitting.

   Instead: identify the SEMANTIC CATEGORY the test case represents, then
   ensure the description carries a generalized signal for that category.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Example of overfitting:
- ❌ Test "build a customer service Skill for telecom" failed to trigger → add `"telecom customer service"` to description
- ✅ Same test failed → add semantic signal `"customer service workflows across domains"` to description

Overfitting symptoms: a description studded with hyper-specific phrases that work on the eval set but fail on similar-but-not-identical real queries.

---

## §6 · The Eval-Set Protocol

E08 operates against a **versioned eval set** (test cases used for description tuning):

```yaml
eval_set:
  version: "vX.Y"
  positive_cases:
    - { id: P-001, query: "...", should_trigger: true,  reason: "..." }
    - { id: P-002, query: "...", should_trigger: true,  reason: "..." }
    ...
  negative_cases:
    - { id: N-001, query: "...", should_trigger: false, reason: "should route to different Skill" }
    - { id: N-002, query: "...", should_trigger: false, reason: "..." }
    ...
```

E08 measures four metrics:

| Metric | Formula |
|--------|---------|
| Recall | (P cases that triggered) / (total P cases) |
| Precision | (P cases that triggered) / (total triggered cases, P + N) |
| F1 | 2·P·R / (P+R) |
| Char-budget compliance | description ≤ 1020 chars |

Target: F1 ≥ 0.85 AND char-budget = true.

---

## §7 · The Five-Step Calibration Protocol

```
Step 1. Run current description against eval set v(t)
Step 2. Identify miss types:
         - False negative (should trigger, didn't) → recall hole
         - False positive (shouldn't trigger, did)  → precision hole
Step 3. For each miss, identify the SEMANTIC CATEGORY (not the exact wording)
Step 4. Draft description variants:
         - Variant A: add semantic signal for recall hole
         - Variant B: tighten precision-killing language
         - Variant C: rebalance both
Step 5. Test each variant against the FULL eval set; pick best F1 within budget
```

**Never** ship a description variant without running it against the full eval set — narrow optimization on the miss cases alone is how overfitting happens.

---

## §8 · The Character Budget Squeeze

When the optimized description exceeds 1024 chars, E08 has tactics:

| Tactic | Example |
|--------|---------|
| **Combine triggers** | `"create skill, build skill, write skill, forge skill"` → `"create/build/write/forge skill"` |
| **Drop redundant adjectives** | `"comprehensive architectural Skill compiler"` → `"architectural Skill compiler"` |
| **Use codes for known APs** | `"AP-34/51/55/56/58"` instead of spelling each out |
| **Move details to body** | Iron-rule explanations move from description to SKILL.md banner |
| **Consolidate trigger phrases** | Multiple "skill X / skill Y" → `"X/Y skill"` patterns |

**Never** drop trigger words or red-line constraints from description to fit budget. If the only way to fit is to drop a critical constraint → the constraint needs to surface elsewhere AND a "see SKILL.md §X for full constraint list" pointer must remain.

---

## §9 · Anti-Patterns Bound to E08

| AP | Risk | E08 defense |
|----|------|-------------|
| AP-36 (P0) | description > 1024 chars | Character budget check is mandatory final step |
| AP-17 (P0) | Trigger overlap with other Skills | Eval set must include known-overlap N cases |
| AP-18 (P0) | Trigger list too short (< 5 triggers) | Recall hole detection forces broader triggers |
| (no AP code) | **Overfitting to eval set** | Generalization test: hold-out eval subset, ensure F1 doesn't crash |

---

## §10 · Failure Modes & Recovery

| Failure | Symptom | Recovery |
|---------|---------|----------|
| Eval set scores perfect but real-world bad | Overfitting | Add held-out eval subset; re-tune for generalization |
| Character budget exceeded | AP-36 fires | Apply §8 squeeze tactics |
| Recall up but precision crashed | Description too broad | Identify the triggering language; replace with narrower semantic signal |
| Precision up but recall crashed | Description too narrow | Identify what's missing semantically (not lexically) |

---

## §11 · Handoff

```yaml
e08_output:
  description_before: "..."
  description_after: "..."
  char_count_before: N
  char_count_after: M
  eval_metrics:
    before: { recall, precision, F1 }
    after:  { recall, precision, F1 }
  changelog_entry: |
    [Pre-written CHANGELOG entry: what changed, why, eval improvement]
```

Handoff target: E04 Gatekeeper for final validation (description ≤ 1024 char-budget check + AP-36 scan).

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：引擎层 · engines/e08-calibrator　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need to validate optimized description | → `engines/e04-gatekeeper.md` (Final Check item 11) |
| Need character budget rules | → `shared/anti-patterns.md` (AP-36 deep) |
| Eval set is sparse — need to build more | → `engines/e07-crucible.md` (test case generation) |
| Return to master control | → `SKILL.md` |

# Trigger-Word Tester

> Tests your Skill's trigger words BEFORE shipping.
> Most common Skill failure: not invoked when it should be.

---

## When to Use This Tool

Right before you run E04 packaging. The trigger words in your `description` decide whether the platform routes user queries to your Skill at all. A perfect engine library behind weak triggers = an unused Skill.

---

## The Test (5 minutes)

### Step 1 · Extract your trigger list

Find the closing portion of your `description` field. It should look like:

```
... Triggers: create skill, build skill, write skill, X skill, X-to-skill,
methodology to skill, SOP to skill, [domain] skill, ...
```

Copy the trigger list to a working scratchpad.

### Step 2 · Run the 3 positive tests

For each test, ask yourself: would a user phrase their request this way?

```
Test P1 · Imperative: "Help me <create/build/forge> a Skill for X"
         → Does your trigger list contain "create"? "build"? "forge"?
         → If yes to ≥1 → PASS

Test P2 · Object-leading: "I need a Skill for X" / "Skill for Y"
         → Does your trigger list contain "skill for" or "[domain] skill"?
         → If yes → PASS

Test P3 · Convert-from: "Turn this [prompt/SOP/methodology] into a Skill"
         → Does your trigger list contain conversion phrases?
         → If yes → PASS
```

If all 3 positive tests pass → positive recall is acceptable.

### Step 3 · Run the 3 negative tests

For each test, ask: should your Skill NOT fire here?

```
Test N1 · Unrelated topic: "Write me a poem about autumn"
         → Does your trigger list contain "write"? alone?
         → If yes → FAIL (too broad; would fire spuriously)

Test N2 · Adjacent topic: "Help me write code that uses an API"
         → Would "code" or "API" alone trigger?
         → If yes → FAIL (false-positive risk)

Test N3 · Conceptual question: "What is a Skill?"
         → Would the bare word "skill" trigger?
         → If yes → FAIL (asking-about ≠ asking-to-build)
```

If all 3 negative tests pass → false-positive risk is acceptable.

---

## Self-Diagnosis Table

| Positive tests | Negative tests | Diagnosis | Action |
|---------------|---------------|-----------|--------|
| 3/3 pass | 3/3 pass | **Healthy** | Ship |
| 3/3 pass | 1-2 pass | False-positive risk | Tighten triggers (add specificity) |
| 1-2 pass | 3/3 pass | Recall risk | Add missing trigger phrases |
| <2 each | mixed | Description weak overall | Rewrite description per `schemas/skill-frontmatter.schema.md` |

---

## The Char-Budget Constraint

Your `description` has a 1024-char hard limit (AP-36). Trigger lists eat budget fast. Use these compression rules:

```
✓ Use / for alternatives:    "create/build/forge skill"  (not "create skill, build skill, forge skill")
✓ Use AP codes for AP groups: "AP-34/55/56/58"  (not spelling each)
✓ Drop redundant words:       "blog skill" (not "blog-writing skill")
✗ Don't over-compress:        "c/b/f/w skill" — too cryptic; platform won't match
```

After compression, count chars. If you're under 1020 → 4-char safety margin satisfied.

---

## When in Doubt

```
Recall (positive tests) > Precision (negative tests).

If you must trade: prefer firing too often over not firing at all.
A spurious trigger costs the user 1 click to dismiss. A missed
trigger costs the user a perceived "doesn't exist" verdict.

But this tradeoff has a ceiling: if every user query fires your
Skill, you've become noise. Aim for both ≥ 0.85.
```

---

## After You Tune

```
Make the changes to your description. Run E08 Calibrator with the new
triggers against your eval set. Compare F1 to baseline. Ship if F1
holds or improves.

Eval cases live in evals/eval-set-v*.yaml. If you don't have eval cases
yet, see compilers/how-to-build-evals.md to build them.
```

---

## Want more depth?

The formal description spec: `compilers/how-to-compile-SKILL-md.md` §4 (Section 1 frontmatter).
The eval format: `schemas/skill-frontmatter.schema.md`.
The M8b Optimize workflow: `workflows/M8-test-optimize-flow.md`.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：工具层 · tools/trigger-word-tester　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need formal description spec | → [`../compilers/how-to-compile-SKILL-md.md`](../compilers/how-to-compile-SKILL-md.md) |
| Need to build eval cases | → [`../compilers/how-to-build-evals.md`](../compilers/how-to-build-evals.md) |
| Running M8b Optimize | → [`../workflows/M8-test-optimize-flow.md`](../workflows/M8-test-optimize-flow.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

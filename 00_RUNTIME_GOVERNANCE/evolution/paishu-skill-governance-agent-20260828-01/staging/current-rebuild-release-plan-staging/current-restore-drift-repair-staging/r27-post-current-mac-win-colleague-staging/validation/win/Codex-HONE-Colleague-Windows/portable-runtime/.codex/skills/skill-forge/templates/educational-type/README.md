# Educational-Type Paradigm Template

> Paradigm-specific guidance for Skills whose purpose is to TEACH the user (not produce content for them).

---

## §1 · When to Pick Educational Paradigm

```
Choose Educational when:
  ✓ Output is structured learning content (concept → example → exercise → recap)
  ✓ Progressive disclosure: complexity increases with reader's grasp
  ✓ Quality judged by USER's resulting understanding, not content polish
  ✓ Goal: user grows in capability, not just receives output

Don't pick Educational when:
  ✗ User wants the work done for them → Creative or Engineering
  ✗ User wants a decision recommended → Strategy
  ✗ User is already expert; just needs reference → references/, not Educational Skill
```

---

## §2 · Primary Register

```
Primary: R4 (Educational)
Secondary acceptable: R1 (Engineering) for technical content AFTER intuition built
                       R3 (Creative) for illustrative metaphors (≤ 10%)

Pollution-word concerns:
  - R1 invaders: dense formalism early ("topologically equivalent under
    the homotopy equivalence" before basic intuition is built)
  - R5 invaders: motivational fluff ("you've got this!", "unlock your potential")
  - R2 invaders: tradeoff hedging where commitment helps learners
    ("on the other hand, maybe..." when a beginner needs a clear path)

Second-person address is FEATURE of R4: "you'll notice", "try this".
```

See `references/register-glossary.md` §R4.

---

## §3 · Recommended Engine Pattern

```
Standard 5-7 engine A2 Educational:
  E1 Level Assessment        (E01 + reader-level inference)
  E2 Concept Selection        (which concept comes next)
  E3 Generate Stage           (concept block → example block → exercise block)
  E4 Comprehension Check      (E07 — but for understanding, not function)
  E5 Recap & Bridge           (close current; open next)

If 7 engines needed:
  + E6 Difficulty Adapter     (re-explain at different level if needed)
  + E7 Cumulative Assessment  (across-session comprehension)
```

The defining engine is "Comprehension Check" — Educational Skills must verify
the user is following, not just produce more content.

---

## §4 · The Concept→Example→Exercise Sequence

```
The core teaching pattern for any concept:

  1. CONCEPT (≤ 100 words)
     Define the concept in plain language. Use one anchor example or
     metaphor to make it concrete.

  2. EXAMPLE (worked through fully)
     Apply the concept to a small case. Show the steps, not just the result.

  3. EXERCISE (user attempts before reading further)
     "Try X yourself before reading on" — gives reader skin in the game.
     Include the answer below, not on a separate page.

  4. RECAP (one sentence)
     Restate what was learned. Bridge to next concept.

Skipping ANY of these breaks the educational loop:
  No concept → user has no framework
  No example → concept stays abstract
  No exercise → user is consuming, not learning
  No recap → no consolidation
```

---

## §5 · Educational-Specific Anti-Patterns

| AP | Risk | Defense |
|----|------|---------|
| AP-42 (P2) | Tier overlap (beginner / intermediate / expert duplicate) | Level Assessment ensures correct routing |
| AP-49 (P0) | Register drift (over-formality alienates) | E09 enforces R4 70/30 |
| Educational-specific | Concept-heavy / example-thin | Force C→E→Exercise sequence per §4 |
| Educational-specific | Skipping level assessment → mismatched complexity | E1 mandatory |

---

## §6 · The Comprehension-Floor Test

```
After each major concept block, the Skill MUST verify comprehension before
proceeding. Options:

  - Quick exercise the reader self-checks
  - Multiple-choice "which of these is X?"
  - Reflective prompt "explain X in your own words"

If the Skill produces 10 minutes of content without a single comprehension
check → the user is consuming, not learning. AP-42-extension fires:
"educational content that's actually pretty prose".

The test is: would a beginner who skimmed half the content notice they
missed something? If the answer is "they'd just continue smoothly" — your
Skill has no comprehension floor.
```

---

## §7 · Educational Skill Examples

```
case-04: Domain onboarding tutor (A2, 5 engines, R4 primary)

skill-forge ITSELF is partly educational in nature — its playbooks/
beginner-guide.md uses this paradigm internally.

See examples/case-library.md for detailed walkthrough.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：模板层 · templates/educational-type/README　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| R4 register details | → [`../../references/register-glossary.md`](../../references/register-glossary.md) |
| Playbook patterns (educational adjacent) | → [`../../compilers/how-to-build-playbooks.md`](../../compilers/how-to-build-playbooks.md) |
| Universal base skeleton | → [`../architectural-skill-base/README.md`](../architectural-skill-base/README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

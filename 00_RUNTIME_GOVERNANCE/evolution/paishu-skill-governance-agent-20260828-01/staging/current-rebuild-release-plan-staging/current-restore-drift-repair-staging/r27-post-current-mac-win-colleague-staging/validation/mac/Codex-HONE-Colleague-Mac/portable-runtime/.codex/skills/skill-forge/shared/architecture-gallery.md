# Architecture Gallery · The Four Paradigm Patterns

> **Role**: Reference catalog of the four canonical Skill paradigms. Loaded by E02 Surveyor during type selection (AP-13 architecture-without-evidence defense).
>
> **Read order**: On-demand · loaded in M1 / M3 after E01 intent capture.

---

## §1 · Why This Gallery Exists

```
AP-13 defense: every architectural decision MUST be evidenced.

E02 cannot invent a new paradigm — it MUST select from this gallery.
If the user's Skill genuinely doesn't fit any of the 4 paradigms,
that's a signal to:
  a) Re-examine whether two paradigms blend (hybrid mode), OR
  b) Re-question whether a Skill is the right form at all (AP-55)
```

The gallery's 4 patterns cover >95% of real Skills. Genuinely novel paradigms are rare; treat with suspicion.

---

## §2 · The Four Paradigms at a Glance

| Paradigm | Hallmark | Typical engines | Primary register |
|----------|----------|----------------|------------------|
| **Creative** | Generates artifacts with rich variation | 5-7 | R3 Creative or R4 Educational |
| **Engineering** | Deterministic output from structured input | 5-9 | R1 Engineering |
| **Strategy** | Decision-support with tradeoff reasoning | 7-9 | R2 Strategy |
| **Educational** | Teaches with progressive disclosure | 5-7 | R4 Educational |

---

## §3 · Paradigm 1 · Creative

**Use when**: The Skill's primary output is artifacts that admit creative variation (text / designs / scripts / images).

**Defining characteristics**:
- Output is content (not decisions, not analysis)
- Two runs on the same input produce different valid outputs
- Quality is judged by aesthetic + functional criteria, not by correctness alone

**Typical Skills**:
- Blog-post writer / Story generator
- Slide deck creator / Marketing copy producer
- Brand naming / Tagline generator
- Image-prompt builder (text → image-gen input)

**Architecture pattern**:
```
E01 Intent → E02 Type/Tier → E03 Generate → E07 Variant-Test → E04 Quality → E10 Strategic
                                                ↑
                                          (Multiple variants; user picks)
```

**Common pitfalls**:
- Over-determinism (output too uniform) — add variation engine
- Under-quality (output incoherent) — add register + audit engines
- Missing register selection — R3 vs R4 matters for tone

---

## §4 · Paradigm 2 · Engineering

**Use when**: The Skill's output must be deterministic, validated, and structurally correct.

**Defining characteristics**:
- Output is structured (code / schema / config / data)
- Two runs on the same input should produce equivalent outputs
- Quality is judged by correctness, not preference

**Typical Skills**:
- API documentation generator
- Code refactor advisor
- Schema migration helper
- Data-pipeline configurator

**Architecture pattern**:
```
E01 Intent → E02 Type/Tier → E03 Parse → E03 Transform → E04 Validate → E04 Output
                                              ↑
                                       (Deterministic transform)
```

**Common pitfalls**:
- Missing validation layer (E04 too thin) — outputs ship broken
- Over-tolerance for ambiguous inputs — AP-44 force-output risk
- R1 register essential; R3 pollution destroys credibility

---

## §5 · Paradigm 3 · Strategy

**Use when**: The Skill's primary value is decision-support: tradeoff analysis, recommendation, scenario modeling.

**Defining characteristics**:
- Output is reasoning + recommendation, not a finished artifact
- User retains the final decision; Skill informs it
- Quality is judged by argument rigor + completeness of considered tradeoffs

**Typical Skills**:
- Investment analysis helper
- Architecture decision recorder
- Risk assessment / threat model
- Vendor selection advisor

**Architecture pattern**:
```
E01 Intent → E02 Frame Problem → E03 Generate Options → E03 Score Tradeoffs → E05 Audit Logic → E10 Strategic → E04 Deliver Recommendation
                                                                                      ↑
                                                                            (Inversion + first-principles checks)
```

**Common pitfalls**:
- Premature recommendation (skipping options enumeration)
- One-sided tradeoff (missing inversion — Munger seat in L1 catches)
- R2 strategy register essential; R1 over-precision misleads

---

## §6 · Paradigm 4 · Educational

**Use when**: The Skill's purpose is to teach the user (not produce content for them).

**Defining characteristics**:
- Output is structured learning content (concept → example → exercise → recap)
- Progressive disclosure: complexity increases with reader's grasp
- Quality judged by user's resulting understanding, not by content polish

**Typical Skills**:
- Concept tutor / Domain onboarding
- Code-review mentor (with explanation)
- Skill builder's beginner-guide playbook (recursive!)
- Workshop design helper

**Architecture pattern**:
```
E01 Intent → E02 Level Assessment → E03 Concept Stage → E03 Example Stage → E03 Exercise Stage → E07 Comprehension Check → E04 Deliver
                                                                                                       ↑
                                                                                              (Recall + transfer tests)
```

**Common pitfalls**:
- Skipping level assessment → mismatched complexity
- Concept-heavy / example-thin → user can't apply
- R4 register essential; R1 over-formality alienates learners

---

## §7 · Hybrid Paradigms

A Skill may blend two paradigms. Examples:

| Hybrid | Why hybrid |
|--------|-----------|
| Strategy + Educational | Decision support that teaches the framework as it advises |
| Engineering + Creative | Code generator that admits stylistic variation (e.g., code comments) |
| Creative + Educational | Story generator that explains its narrative choices |

Hybrid rule: declare **primary** paradigm + **secondary** paradigm. Engine count tends higher (+1 to +2). Register: primary dominates (70/30 rule still holds).

---

## §8 · Selection Decision Tree

```
Output is content artifact admitting variation?    YES → Creative
                                                    NO  → ↓
Output is structured / deterministic?               YES → Engineering
                                                    NO  → ↓
Output is decision-support reasoning?               YES → Strategy
                                                    NO  → ↓
Output is teaching content?                         YES → Educational
                                                    NO  → re-examine; possibly not a Skill (AP-55)
```

---

## §9 · The Selection Compliance Trace

After E02 picks a paradigm, the selection MUST be traced:

```yaml
paradigm_selection:
  primary: "creative" | "engineering" | "strategy" | "educational"
  secondary: null | <same enum>
  gallery_entry_consulted: "shared/architecture-gallery.md §X"
  reasoning: "1-2 sentence justification"
```

Without this trace → AP-13 (architecture without evidence) fires.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：共享层 · shared/architecture-gallery　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Now need engine count for chosen paradigm | → [`../compilers/how-to-design-engine-count.md`](../compilers/how-to-design-engine-count.md) |
| Need register for chosen paradigm | → [`../references/register-glossary.md`](../references/register-glossary.md) |
| Paradigm doesn't fit — reconsider building | → [`../playbooks/decide-or-not.md`](../playbooks/decide-or-not.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

# Register Glossary · The Five-Register Reference

> **Role**: Operational reference for the five registers (R1-R5) that E09 enforces. Each register has its own chapter; chapters are **independently loadable** — E09 loads only the chapter for the active register, not the whole file.
>
> **Read order**: On-demand · loaded chapter-by-chapter by E09 Register engine.

---

## §0 · How to Use This File

**Critical**: do NOT load this entire file when only one register is in play. The chapter-loading discipline is the entire reason for this file's structure.

```
Active register R1 → load §R1 only
Active register R2 → load §R2 only
Active register R3 → load §R3 only
Active register R4 → load §R4 only
Active register R5 → load §R5 only
Hybrid R1+R2     → load §R1 + §R2 only (still skip R3-R5)
```

### Chapter Index

| Register | Chapter | Domain |
|----------|---------|--------|
| R1 | [§R1](#§r1--engineering-register) | Engineering — deterministic, validated, structured |
| R2 | [§R2](#§r2--strategy-register) | Strategy — reasoning, tradeoffs, recommendations |
| R3 | [§R3](#§r3--creative-register) | Creative — generative, variation-tolerant artifacts |
| R4 | [§R4](#§r4--educational-register) | Educational — progressive disclosure, teaching |
| R5 | [§R5](#§r5--commercial-register) | Commercial — persuasion, conversion, brand voice |

---

## §R1 · Engineering Register

**When this register dominates**: Skills emitting code / schemas / configs / structured data. Engineering-paradigm Skills per `shared/architecture-gallery.md` §4.

**Vocabulary field** (sample, not exhaustive):
- Verbs: "validate", "parse", "transform", "emit", "verify", "assert", "halt"
- Adjectives: "deterministic", "idempotent", "atomic", "well-formed", "compliant"
- Nouns: "contract", "schema", "invariant", "constraint", "fixture", "trace"

**Pollution words** (foreign to R1; their appearance drags the register):
- R3 invaders: "feel", "vibrant", "stunning", "elegant" (when describing tech)
- R5 invaders: "amazing", "game-changing", "revolutionary"
- R4 invaders: "let's explore together", "imagine that..."

**Sentence structure conventions**:
- Active voice preferred
- Imperative mood for instructions ("Validate the input. Emit if compliant.")
- Avoid hedging adverbs ("perhaps", "maybe", "somewhat")
- Code samples lead, prose follows

**Density target**:
- Primary register share: ≥ 70%
- R3 pollution tolerance: ≤ 10%
- R5 pollution tolerance: ≤ 5%

**Sample passage**:
> "Parse the input as JSON. Validate against schema v2. If validation fails, halt and return the error trace. The transformer is idempotent — re-running on identical input produces identical output."

---

## §R2 · Strategy Register

**When this register dominates**: Skills providing decision-support, tradeoff analysis, recommendations. Strategy-paradigm Skills per `shared/architecture-gallery.md` §5.

**Vocabulary field**:
- Verbs: "consider", "weigh", "favor", "trade off", "prioritize", "infer", "recommend"
- Adjectives: "asymmetric", "reversible", "leveraged", "first-order", "second-order"
- Nouns: "option", "tradeoff", "hypothesis", "constraint", "leverage", "downside"

**Pollution words**:
- R1 invaders: rigid precision where uncertainty should be acknowledged ("the answer is exactly ...")
- R3 invaders: dramatic flourishes ("imagine if..." in decision context)
- R5 invaders: salesmanship language ("the obvious choice", "you'll love this")

**Sentence structure conventions**:
- Conditional / probabilistic phrasing accepted ("likely", "tends to", "in most contexts")
- Comparison structures common ("Option A favors X; Option B favors Y")
- Inversion thinking phrased ("What could break this?", "What would make this fail?")
- Recommendations include tradeoffs acknowledged

**Density target**:
- Primary register share: ≥ 70%
- R1 acceptable for precise sub-points: up to 20%
- R3/R5 pollution: ≤ 5% each

**Sample passage**:
> "Option A favors reversibility — you can back out at low cost if assumptions change. Option B favors leverage — small commitment produces outsize effect, but the downside (if the assumption breaks) is harder to undo. In contexts where confidence is below ~70%, prefer A. Above 70%, B's leverage justifies the irreversibility."

---

## §R3 · Creative Register

**When this register dominates**: Skills generating content artifacts with creative variation. Creative-paradigm Skills per `shared/architecture-gallery.md` §3.

**Vocabulary field**:
- Verbs: "evoke", "render", "weave", "sketch", "amplify", "soften", "anchor"
- Adjectives: "vivid", "spare", "rhythmic", "textured", "muted", "luminous"
- Nouns: "tone", "cadence", "image", "thread", "tension", "release"

**Pollution words**:
- R1 invaders: clinical precision in artistic context ("the optimal lexical choice")
- R2 invaders: tradeoff language where flow should carry ("considering the option of...")
- R5 invaders: marketing-y intensifiers when craft is wanted

**Sentence structure conventions**:
- Variable rhythm (short + long sentence interplay)
- Sensory anchors ("the cold morning air", "the dim hum of...")
- Showing > telling
- Repetition allowed when intentional

**Density target**:
- Primary register share: ≥ 70%
- R2 strategic notes acceptable in editorial/critique sections: ≤ 15%
- R1 invasion: ≤ 5%

**Sample passage**:
> "Open in motion. A line of dialogue or a smell or the wrong kind of silence — anything except scene-setting. Pull the reader in mid-stride and explain only what they can't proceed without. Stop explaining the moment they stop asking."

---

## §R4 · Educational Register

**When this register dominates**: Skills teaching the user. Educational-paradigm Skills per `shared/architecture-gallery.md` §6.

**Vocabulary field**:
- Verbs: "consider", "notice", "compare", "build on", "extend", "test yourself"
- Adjectives: "intuitive", "foundational", "applicable", "transferable"
- Nouns: "concept", "example", "exercise", "intuition", "prerequisite", "extension"

**Pollution words**:
- R1 invaders: dense formalism early ("topologically equivalent under the homotopy equivalence")
- R5 invaders: motivational fluff ("you've got this!", "unlock your potential")
- R2 invaders: tradeoff hedging where commitment helps learners ("on the other hand, maybe...")

**Sentence structure conventions**:
- Concept → example → application sequence
- Second-person address ("you'll notice", "try this")
- Worked examples preferred over abstract theorems
- Recap at section boundaries

**Density target**:
- Primary register share: ≥ 70%
- R1 acceptable for technical content (after intuition built): up to 20%
- R3 illustrative metaphors: ≤ 10%

**Sample passage**:
> "Consider a simple case first. You have three buttons; pressing any one lights a different bulb. This is what we mean by 'mapping': a rule that takes each input to exactly one output. Notice we don't need every output to have an input — the rule just guarantees each input has somewhere to go. Try drawing your own with five inputs and three outputs before reading further."

---

## §R5 · Commercial Register

**When this register dominates**: Skills producing marketing copy, persuasion content, sales material. Note: rare in production-grade Skills; usually a sub-register inside Creative.

**Vocabulary field**:
- Verbs: "convert", "compel", "anchor", "promise", "deliver", "transform"
- Adjectives: "compelling", "premium", "proven", "trusted", "essential"
- Nouns: "benefit", "outcome", "value", "differentiator", "proof", "credibility"

**Pollution words**:
- R1 invaders: clinical specs where benefit-language sells ("CPU clock at 3.8 GHz" without translating to user outcome)
- R3 invaders: artistic ambiguity where clarity sells
- R2 invaders: hedging language ("you might find this somewhat useful")

**Sentence structure conventions**:
- Benefit-first then feature ("Sleep 1 hour more — supported by [feature]")
- Active voice mandatory
- Specific over vague ("3x more durable" not "very durable")
- Social proof when honest ("Used by 200+ teams" if true)

**Density target**:
- Primary register share: ≥ 70%
- R1 acceptable for spec callouts: ≤ 15%
- R2 acceptable for comparison sections: ≤ 10%

**Sample passage**:
> "Cut audit time from 4 hours to 20 minutes. The 12-point Final Check runs automatically — you review only the items that need judgment. No more spreadsheets. No more 'where did we leave off'. Just the artifacts ready to ship, and the few issues left to think about."

---

## §1 (Final) · Why Chapters Don't Cross-Reference

```
This file deliberately has NO inter-chapter dependencies.
Each chapter is self-contained so it can be loaded standalone.

If R1 needs to reference R3 (e.g., to define "what counts as R3 pollution
in R1 context"), the reference is named explicitly inline ("R3 invaders:
...") rather than via a §R3 hyperlink. This preserves chapter
independence.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：参考层 · references/register-glossary　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need to enforce the register | → [`../engines/e09-register.md`](../engines/e09-register.md) |
| Need paradigm-to-register mapping | → [`../shared/architecture-gallery.md`](../shared/architecture-gallery.md) |
| AP-49 register drift detection | → [`../shared/anti-patterns.md`](../shared/anti-patterns.md) |
| Cross-language register / AP-LANG mixed-language | → [`./language-policy.md`](./language-policy.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

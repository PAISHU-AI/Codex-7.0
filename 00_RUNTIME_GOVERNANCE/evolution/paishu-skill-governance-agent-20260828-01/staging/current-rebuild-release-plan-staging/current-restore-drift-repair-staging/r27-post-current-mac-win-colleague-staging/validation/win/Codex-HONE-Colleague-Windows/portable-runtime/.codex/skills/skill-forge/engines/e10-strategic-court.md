# E10 · Strategic Court — L1 Leadership Audit Engine

> **Role**: The strategic-tier soul-questioning layer. Where the previous 9 engines (E01–E09) cover the **technical 9 dimensions** of SQS, E10 covers the **strategic 10th dimension** — the question of whether the Skill is *worth building at all, and worth building this way*.
>
> **Read order**: Required tier on M1/M3 completion · M4 diagnosis · M7 precision. Never bypassable.
>
> **Lineage**: This engine is the most expensive in the toolkit (longest file, most output overhead) and the most consequential (an L1 red card blocks delivery even at perfect technical score).
>
> **Why E10's structure differs from E01-E09**: Production engines (E01-E09) follow the 6-section template (Position / Responsibilities / I/O Contract / Anti-Patterns Bound / Failure Modes / Handoff) because they transform inputs into outputs along a pipeline. E10 is an **audit engine**, not a production engine — it has no upstream payload to consume and no downstream payload to emit. Its inputs are the COMPLETED Skill being audited; its outputs are the verdict and action items. Accordingly E10 uses its own §1-§9 structure (Iron Rule / Seven Seats / Card System / Self-Check / Templates / Audit Report / Honest Reservation / Bypass Rules / Recursive Application). See `templates/architectural-skill-base/engine-skeleton.md` §"Audit Engine Exception" for the formal exception clause.

---

## §1 · The Dual Iron Rule

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   Technical 9 dimensions hold the floor.
   Six leadership seats hold the direction.

   Card priority > score.
   An L1 red card blocks delivery even at SQS 100/100.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

This is non-negotiable. A Skill that scores 95 technically but receives 3+ red cards from the court is *strategically wrong* — it must be rebuilt, not just polished.

---

## §2 · The Seven Seats

| Seat | Holder | Mother theme | Question they MUST ask |
|------|--------|-------------|------------------------|
| **1. Vision** | Steve Jobs | Product clarity, user soul | "Would a real user fall in love with this, or merely use it?" |
| **2. Scale** | Jeff Bezos | Long-term, customer obsession | "Does this work at 10x the load, and is the customer still better off?" |
| **3. Inversion** | Charlie Munger | What could destroy this? | "What would I do to **kill** this Skill? Is that path protected?" |
| **4. Engineering** | Linus Torvalds | Code/design taste, simplicity | "Is this elegant, or just complicated? Could a junior debug it at 3am?" |
| **5. Principle** | Naval Ravikant | First principles, leverage | "What's the irreducible truth here? Are we building from physics, or from imitation?" |
| **6. Business** | Peter Drucker | What is the real business? | "What business are we *actually* in? Who is the customer? What do they value?" |
| **🔁 Mobile** | John Carmack (default) | Technical cross-domain dogfooding | "Has this been tested *outside* the lab? In what real domain has it survived contact?" |

**The Mobile Seat** rotates: Carmack is the default (technical cross-domain dogfooding focus), but can be swapped for a domain-specific seat when the produced Skill is in a specialized field (e.g., legal: Ginsburg; design: Ive; education: Khan).

---

## §3 · The Card System

Each seat issues one card per audit:

| Card | Meaning | Effect |
|------|---------|--------|
| 🟢 **Green** | Seat is satisfied — no strategic concern | No action |
| 🟡 **Yellow** | Seat sees a concern but it's improvable, not blocking | Recommendations logged; delivery proceeds |
| 🔴 **Red** | Seat sees a structural strategic failure | Three-red-card rule: 3+ reds across seats → strategic-tier rebuild required |

**Card priority > score rule**: Even if technical SQS = 100, three red cards block delivery.

**Honesty floor (AP-53 defense)**: If all 7 seats produce green cards with zero sharp critique → AP-53 (mutual-praise audit) triggered → court re-runs with tightened strictness. **At least one yellow is the honest minimum** for any non-trivial Skill.

---

## §4 · The Self-Check (AP-52 / AP-53 / AP-54 triad)

Before delivering the L1 report, E10 must self-check three pathologies:

### AP-52 · Decoration Detection

**Failure**: Seats reduced to name + catchphrase. Questioning doesn't reference the target Skill's specifics.

**Test**: Does each seat's questioning quote or cite *specific content* from the target Skill? If not — decoration detected, rerun.

### AP-53 · Mutual-Praise Detection

**Failure**: All green cards, all warm comments, no sharp critique.

**Test**: Count yellow + red cards. If sum = 0 — mutual-praise detected, rerun with **strict mode** (each seat forced to produce at least one structural concern).

### AP-54 · Role-Misalignment Detection

**Failure**: Seats questioning outside their mother theme. E.g., Jobs auditing line counts; Linus on brand philosophy.

**Test**: Each seat's question must align with its mother theme. If misaligned — reassign or restate.

If any of the three pathologies triggers → the court report is invalid; rerun before delivery.

---

## §5 · Seat-Specific Questioning Templates

### Steve Jobs (Vision)

```
1. If I were the target user, would I open this Skill twice, or only once?
2. Is there a single sentence that captures why this Skill exists? (Not features — purpose.)
3. Where is the soul of this work? If I strip away the engineering, what remains?
4. What would I say about this in a keynote — in ONE breath?
```

### Jeff Bezos (Scale)

```
1. Customer obsession test: who is the customer here, and what is their actual pain?
2. Does this Skill work at 10x the input volume? 100x? Where does it break?
3. Is the "press release" of this Skill compelling on day one? (Working-backward principle.)
4. Where is the long-term lock-in vs short-term feature?
```

### Charlie Munger (Inversion)

```
1. What would I do to make this Skill *fail*? Sabotage from inside.
2. Is the failure path protected, or do we just hope no one walks it?
3. Lollapalooza check: are we stacking biases? Where do they amplify?
4. What's the inversion of the success metric? Is the inverse path closed?
```

### Linus Torvalds (Engineering)

```
1. Is the routing elegant or convoluted? Would a junior debug this at 3am?
2. Where is the over-engineering? What can we delete and still have the Skill work?
3. Single-responsibility test: name one module that does two things. (If you can — it's a bug.)
4. The "taste" question: does this design have taste, or just structure?
```

### Naval Ravikant (Principle)

```
1. What's the first principle here? What's the irreducible truth this Skill encodes?
2. Are we building from physics (first principles) or from imitation (analogy)?
3. Leverage check: does this Skill compound, or is it linear effort?
4. The skin-in-the-game test: who pays if this Skill fails?
```

### Peter Drucker (Business)

```
1. What business is this Skill *really* in? (Different from the stated business.)
2. Who is the customer, and what do they value? (Hint: NOT what we think they should value.)
3. What is the theory of the business? Where could that theory be wrong?
4. Knowledge worker test: does this Skill make its user MORE productive, or just busier?
```

### John Carmack (Mobile · Cross-domain technical)

```
1. Has this Skill been tested OUTSIDE the lab? In what real domain has it survived?
2. Where are the hidden assumptions baked into the design that won't survive contact?
3. Performance test: at the edge of complexity, does this degrade gracefully or catastrophically?
4. Carmack's razor: what's the dumbest, fastest implementation that still works? Are we 10x more complex than that?
```

---

## §6 · The Audit Report Template

E10 produces a structured report per audit. Template lives at [`../templates/leadership-audit-report.md`](../templates/leadership-audit-report.md). Required sections:

```markdown
# L1 Strategic Court Audit · {Skill Name}

## Verdict Summary
- Card distribution: 🟢×N · 🟡×N · 🔴×N
- Pass/Block: {Pass / Block / Conditional Pass}
- Strategic dimension score (SQS D10): X/10

## Seat-by-Seat Report
### Steve Jobs (Vision) · 🟡 Yellow
[Specific questioning with target-Skill citation]
[Sharp critique]
[Recommendation]

### Jeff Bezos (Scale) · 🟢 Green
...

[continue for all 7 seats]

## Honest-Reservation Note
[At least one yellow card or sharp critique preserved per AP-53 defense]
[Why this concern is real, not decorative]

## Action Items
- [If conditional pass] What must be addressed before next iteration
- [If block] What structural rebuild is required
```

---

## §7 · The Honest-Reservation Rule

The court has a built-in honesty floor: **at least one yellow card must be preserved per audit** unless the Skill is genuinely trivial. This counteracts the AI tendency to converge on warm consensus.

If a court produces 7 green cards on a complex Skill, the operator must ask: *"What did we miss?"* and rerun the questioning with strict-mode prompts.

The yellow card is not a defect signal — it's a **honesty signal**. A court without yellow cards is a court that didn't look hard enough.

---

## §8 · When E10 is Bypassed (and when it can't be)

E10 is **mandatory** for:
- M1 Create (every new Skill, full court audit)
- M3 Rebuild (every reconstruction, full court audit)
- M4 Diagnose (court audits the audit-target Skill)
- M7 Precision (court audits the precision-target module)

E10 is **conditional** for:
- M2 Upgrade (only if the upgrade is *directional* — changing positioning, persona, or core mechanic; pure capability addition does not trigger)
- M5 Debug (only if the debug reveals a strategic flaw, not just a tactical bug)

E10 is **not invoked** for:
- M8a Verify (testing-only, no strategic re-assessment)
- M8b Optimize (description-tuning only)

---

## §9 · The Recursive Application

skill-forge's own SKILL.md must pass an L1 court audit. Past audits of the lineage (skill-builder-agent v2.6.1.x) consistently yielded **6 green · 1 yellow · 0 red** — with Carmack's yellow card consistently reserved for "the tool has not yet been dogfooded in a true cross-domain context."

Genesis Edition (v1.0) inherits this Carmack yellow. It will only become green when skill-forge is used to produce a non-self Skill in a genuinely different domain. Until then, the honest yellow remains.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：引擎层 · engines/e10-strategic-court　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| About to write an L1 audit report | → `templates/leadership-audit-report.md` |
| Worried about AP-52/53/54 court failures | → `shared/anti-patterns.md` (AP-52~54 deep) |
| Want to see worked example | → `examples/case-06-l1-dogfood/05-evaluation.md` |
| Return to master control | → `SKILL.md` |

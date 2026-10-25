# Practice Handbook · Distilled Field Wisdom

> **Role**: Best practices distilled from skill-forge production experience. Not rules (those live in `shared/`) — these are heuristics earned from real Skill builds.
>
> **Read order**: On-demand · loaded when applying skill-forge in practice.

---

## §1 · The Four Habits of Productive Skill Builders

### Habit 1 · Capture Intent Twice

```
First capture: "What does the user say they want?"
Second capture: "What do they ACTUALLY want?"

The gap between the two is where 70% of Skill defects live.

A user says "I want a Skill that writes blog posts."
What they actually want: "I want a Skill that writes blog posts
   in MY voice with MY recurring themes that my readers expect."

The Skill that ignores the second capture passes E07 functional tests
but fails E10 strategic court — Jobs seat asks: "Would the user
recognize their own voice in this output?"
```

### Habit 2 · Build the Skeleton Before the Walls

E03 has a 5-Pass protocol. Pass 1 is skeleton (all files exist as empty stubs with frontmatter only). Pass 2 onward fills content.

```
Why this order:
  - Cross-references work from Pass 1 (no broken links)
  - You discover authority conflicts EARLY (when fixing is cheap)
  - You see the shape before getting lost in details
  - You stop writing files no one will reference
```

The temptation to write the first file completely before moving on is the
single most common time-sink.

### Habit 3 · L1 Court Before Self-Approval

```
Bad sequence:
  1. Build Skill
  2. Self-check ("I think this looks good")
  3. Ship
  → Inevitable hidden defects.

Good sequence:
  1. Build Skill
  2. L1 court convenes (E10)
  3. EACH SEAT cites specific Skill content + sharp critique
  4. Card distribution: at minimum 1 yellow
  5. Address yellows; ship if green-light
  → Defects surfaced at production time, not user-discovery time.
```

The two extra hours of L1 court save 10x in user-debugging downstream.

### Habit 4 · Promise Words Are Debts

```
Every "TODO" / "to-add" / "next-version" / "coming-soon" is a debt.

scripts/self_audit.py finds them. They MUST resolve before ship:
  - Either fulfill the promise (do the work)
  - Or remove the promise (delete the placeholder)

NEVER ship with "next-version: ..." live in production text. Users
treat documentation as truth; promised features that never arrive
break trust.
```

---

## §2 · Production Mistakes and Their Lessons

### Mistake · "I'll add the AP scan after L1 court"

```
Wrong order. AP scan is static (scripts/self_audit.py); L1 court is
live (E10). The static checks are cheaper and faster — run them FIRST
to filter obvious defects before the expensive court convenes.

If self_audit fails P0 — L1 court is wasted; nothing about L1 will
change a P0 verdict. Save the live audit cost for what only live
audit can catch (strategic alignment, taste, audience fit).
```

### Mistake · "I'll fix the description after the body"

```
Wrong order. The description determines whether your Skill is
INVOKED in the first place. A perfect body behind a vague description
= an unused Skill.

Iterate description FIRST. Test triggers (E08 eval-set). Then build
the body that fulfills what the description promises.
```

### Mistake · "I'll add examples in v2"

```
Skipping examples in v1 is fine — IF you note this explicitly in
metadata and CHANGELOG. AP-08 (cases absent) is P1, not P0.

But the cost compounds: v2 builders won't have v1 cases to reference,
so they re-invent decisions; v3 builders won't have v1-v2 cases, so
the case library never bootstraps.

Better: ship v1 with 1-2 cases minimum (even thin ones). It's much
cheaper to extend a case library than to start one.
```

### Mistake · "More engines = more rigorous"

```
False. More engines = more cross-references = more authority conflicts
= more fragility.

AP-55 dual-criteria catches this. If the C-vote shows 2+ yes →
DOWNGRADE one tier. The Skill with 5 well-defined engines beats the
Skill with 9 vaguely-bounded engines on every dimension.
```

### Mistake · "L1 critique was harsh — let me re-run softer"

```
That's exactly the mistake to NOT make. AP-53 (mutual praise audit)
catches re-runs that "soften" until they reach all-green.

If L1 was harsh:
  - Read the critiques carefully
  - Fix the strongest 2-3 critiques (not all — diminishing returns)
  - Re-run with the SAME strictness, not lower
  - Accept yellows that survive after fix; ship anyway if no reds

The honest reservation rule isn't reluctance — it's calibration.
```

---

## §3 · Pacing Heuristics

### When to slow down

```
- Multiple stakeholders disagreeing → STOP. Pacing accommodates alignment.
- You catch yourself "explaining away" a P0 finding → STOP. P0 doesn't negotiate.
- Pressure to ship before audit completes → STOP. Lite tier exists for pressure;
  use it transparently or wait.
- Modify-then-overreact pattern (3+ structural changes in short window) → STOP.
  AP-58 24h cooldown.
```

### When to speed up

```
- Sufficiency ≥ 70% AND user has authorization → MOVE. Don't gold-plate.
- L1 court returns all-green on a genuinely trivial Skill → MOVE. Trivial
  is allowed when context is trivial.
- M2 Upgrade for a Skill already at production grade → MOVE. The hard work
  is in v1; v1.1 is calibration.
```

---

## §4 · Communication with Users

### Pattern · "Here's what I shipped + here's what I assumed"

Every delivery (especially Lite tier) should include an explicit assumption block:

```markdown
## Delivery Notes

Information I assumed (since you didn't specify):
  - Target audience: senior engineers (inferred from technical vocabulary)
  - Tone: precise but not academic (R1 register selected)
  - Update cadence: monthly (typical for engineering methodologies)

If any of these assumptions are wrong, run M2 Upgrade to adjust.
```

This transparency prevents the trust-loss spiral: user discovers wrong
assumption → wonders what else was wrong → loses confidence in Skill.

### Pattern · "I refused to include X — here's why"

For TWR refusals (AP-TWR-01 risk):

```markdown
## Identifiers I refused to embed

- "https://newservice.io/api" — couldn't verify; Path 1/2/3 all failed
  → recommendation: confirm the URL with the service, then re-run with
    `--user-confirm-list` containing it

Embedding unverified identifiers would risk fabrication. I'd rather
flag this than mislead you.
```

Users overwhelmingly prefer this over silent fabrication. The temporary
friction is the price of trust.

---

## §5 · The Long Game

```
A Skill builder isn't aiming for one perfect Skill.

They're aiming for:
  - A pipeline that produces dozens of decent Skills cheaply
  - A library where Skill N benefits from Skills 1 through N-1
  - A practice where audits surface real defects, not ceremonial findings
  - A team that trusts the framework enough to ship without endless debate

Habits 1-4 compound. Mistakes in §2 are tuition paid for the long game.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：参考层 · references/practice-handbook　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Want specific Q&A | → [`./faq.md`](./faq.md) |
| Want to see worked cases | → [`./case-library.md`](./case-library.md) |
| Want full beginner-to-expert journey | → `playbooks/beginner-guide.md` (Phase 6) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

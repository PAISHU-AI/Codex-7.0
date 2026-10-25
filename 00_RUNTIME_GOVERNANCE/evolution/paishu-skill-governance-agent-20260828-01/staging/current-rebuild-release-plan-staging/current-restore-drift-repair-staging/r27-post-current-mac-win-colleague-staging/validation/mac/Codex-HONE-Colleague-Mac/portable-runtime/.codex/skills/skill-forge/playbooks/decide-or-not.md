# Decide or Not · The AP-55 Reverse-Guardrail Playbook

> Read this BEFORE starting any Skill production.
> Goal: confirm a Skill is the right solution — not over-architecting.

---

## §1 · The Question

```
You're thinking about building a Skill.

Before investing 30 minutes to 4 hours into the build, answer:
"Is a Skill actually the right shape for what I'm trying to do?"

Three possible answers:
  YES → proceed to beginner-guide.md
  PROMPT → use prompt engineering instead; this isn't a Skill
  LEGACY → out of skill-forge scope; explore other Skill tooling
```

The cost of building the wrong thing is high. This playbook keeps the cost low.

---

## §2 · The Dual-Criteria Walkthrough

skill-forge's E02 will run this check itself, but running it BEFORE asking skill-forge to start saves time.

### Red Lines (any "yes" = don't build a skill-forge Skill)

```
R1 · Frequency
   "Will I invoke this less than once per WEEK?"
   YES → Skill Asset(t) depreciation rate exceeds usage rate
   → Don't build. The Skill won't pay back its construction cost.

R2 · Model coverage
   "Does the current base model already handle 80%+ of this work
   from a well-crafted Prompt alone?"
   YES → Expert knowledge minus model prior ≈ zero
   → Don't build. Use the Prompt directly.
```

If both red lines are clear → continue to the vote layer.

### Vote Layer (≥ 2 "yes" = downgrade)

```
C1 · Commitment scope
   "Can I describe the Skill's core commitment in ≤ 200 words?"
   YES → commitment is small; large architecture is over-built

C2 · Engine count needed
   "Do I genuinely need fewer than 3 engines?"
   YES → that's below A2 minimal; this is a Prompt or script,
         not a Skill

C3 · Cross-domain
   "Does the Skill work entirely within a single domain
   (no external APIs, no platform-specific protocols)?"
   YES → mechanisms/ not needed; engine count tends lower
```

```
Vote tally:
  0 yes → A2 with 7 engines (full skill-forge)
  1 yes → A2 with 5 engines
  2 yes → A2 with 3 engines (skill-forge minimum)
  3 yes → reconsider: this is probably a Prompt
```

---

## §3 · Alternative Outcomes

### A · Prompt is enough

```
You've concluded R2 fires (model covers ≥ 80%) OR vote shows 3/3 yes.

Don't build a Skill. Instead:
  1. Write a single, well-structured Prompt
  2. Use clear sections (context / instructions / examples / format)
  3. Iterate the Prompt directly when results miss
  4. Save the Prompt in a personal library (not a Skill)

For prompt-engineering depth: see `tools/resource-recommendations.md` §2.
```

### B · Legacy single-file Skill

```
You want a Skill but at A0/A1 tier (single-file, no architecture).

skill-forge Genesis Edition only produces A2/A3 (AP-51 enforcement).
For A0/A1:
  → Look for other Skill tooling (e.g., simpler frameworks)
  → OR build the methodology as a Prompt + a tiny helper script
  → OR upgrade to A2 if you're willing to invest the structure

skill-forge's stance: A0/A1 Skills are deprecated because their
trust signal is weak (no audit trail, no L1 court, no SQS).
```

### C · Yes, build a Skill

```
You've cleared red lines + have 0-2 vote-layer yes responses.

→ Tell skill-forge: "create a Skill for [your purpose]"
→ skill-forge will run E01 + E02 (re-running this check internally)
→ Then proceed through the M1 pipeline

Continue: playbooks/beginner-guide.md
```

---

## §4 · The 5-Question Pre-Mortem

Before final commit to build, ask yourself:

```
1. If I ship this Skill and use it for 6 months, what's the most
   likely reason I'll STOP using it?
   (If the answer is "I'll lose interest" — frequency may be lower
   than R1 estimate.)

2. If a model upgrade ships in 3 months that subsumes this Skill's
   value, will I have lost more than I gained?
   (If yes — R2 may be closer to firing than estimated.)

3. Who else (besides me) might use this Skill?
   (If "no one" — that's fine. If "I expected a team" but it's just
   me — adjust delivery tier expectation downward.)

4. What's the cheapest viable version of this idea?
   (If "a 3-engine A2 Lite delivery" — start there; don't over-build.)

5. If I'm wrong about needing this Skill, what's the recovery cost?
   (Should be low. If recovery is hard — slow down further.)
```

---

## §5 · When in Doubt → Don't Build

```
Default to NOT building.

Reasoning:
  - Building is reversible (M3 Rebuild later) but expensive
  - Not building is reversible (build later when you've validated the need)
    and cheap
  - The cost of regret on "I built and didn't use" is higher than
    "I didn't build and could have"

Confidence threshold:
  ~60% → don't build yet; gather more signal first
  ~70% → marginal; consider A2 minimum
  ~85%+ → build

Don't confuse "I want to build" with "I should build". Wanting to
build is often the desire to FEEL productive. Building is productive
only when invoked.
```

---

## §6 · Sign-Off

```
After this playbook, you should have:
  ☐ R1/R2 red lines both clear
  ☐ C1/C2/C3 vote tally counted
  ☐ Decision: BUILD / PROMPT / LEGACY
  ☐ If BUILD: tier estimate (Lite / Standard / Pro)
  ☐ If BUILD: engine count estimate (3 / 5 / 7 / 9 / 12+)

You're ready to invoke skill-forge. Move to beginner-guide.md
(or intermediate / expert per your experience).
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：手册层 · playbooks/decide-or-not　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Decided to build (first time) | → [`./beginner-guide.md`](./beginner-guide.md) |
| Decided to build (some experience) | → [`./intermediate-guide.md`](./intermediate-guide.md) |
| AP-55 formal spec | → [`../compilers/how-to-design-engine-count.md`](../compilers/how-to-design-engine-count.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

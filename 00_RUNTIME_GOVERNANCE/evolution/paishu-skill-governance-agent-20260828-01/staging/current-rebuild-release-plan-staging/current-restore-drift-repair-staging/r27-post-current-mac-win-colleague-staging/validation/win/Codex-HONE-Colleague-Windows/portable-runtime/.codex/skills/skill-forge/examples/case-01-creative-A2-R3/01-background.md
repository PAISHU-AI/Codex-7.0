# Stage 01 · Background

> Context: who the user is, what they brought, what constrained the build.

---

## §1 · The User

```
Persona:        Solo content creator on productivity / self-improvement
Posting rate:   1-2 blog posts per week
Channels:       Personal blog (primary), email newsletter (cross-post)
Audience:       Knowledge workers, mostly tech / consulting
Voice:          Direct, specific, evidence-leaning, mildly contrarian
Pain point:     Drafts feel generic after the first 3 paragraphs;
                personal voice fades; topic recurrence creates "I already
                wrote this" déjà vu when the user can't easily recall.
```

The user has been writing for ~2 years. They have a backlog of 60+ published posts and a clear sense of what works — they just want the cognitive load of drafting reduced without losing voice.

---

## §2 · Raw Material Provided

```
What the user brought:
  1. A "voice document" they'd assembled over time:
     - Words they reach for ("specifically", "the wrinkle", "what actually...")
     - Words they avoid ("revolutionary", "game-changing", "amazing")
     - Sentence patterns ("X, but Y" contrasts; short rhythm)
     - Structural habits (lead with anecdote, end with question)

  2. A list of 12 "anti-thesis" templates:
     Things common in productivity writing they actively avoid
     (e.g., "X morning routine of successful people")

  3. 5 posts they consider their "best work" — for E01 to study

  4. 5 posts they consider "fell flat" — for E01 to recognize patterns
     to avoid
```

This raw material is unusually rich. Most users bring a single prompt + a vague target. This user came with a near-complete voice spec. That richness shaped the case downstream.

---

## §3 · Constraints

```
Time:        User wanted Standard tier; was willing to wait 1-2 hours for build
Privacy:     Voice document contains personal references; no external sharing
Compliance:  None (personal blog, no regulatory tier)
Tone:        R3 Creative dominant; R5 Commercial NOT acceptable
             (this was an explicit user constraint — "I don't sell anything;
              don't make my voice sound like a course pitch")
```

The R5 prohibition was significant. Most Creative Skills allow R5 sub-register for headline / hook generation. Here, R5 was banned entirely.

---

## §4 · Why a Skill (Not a Prompt)

The AP-55 pre-check ran cleanly:

```
R1 (frequency)            : 1-2 posts/week → well above weekly threshold → PASS
R2 (model coverage)       : Voice-specific output ≠ generic blog output;
                            base model produces generic blog by default → PASS

C1 (commitment ≤ 200 words): ~180 words; borderline → YES (small commitment)
C2 (engines < 3)           : Need at least 3 (intent, generate, register) → NO
C3 (no cross-domain)       : Single-domain (writing, no APIs) → YES

Vote: 2 yes (C1 + C3) → DOWNGRADE one tier
Direction: started thinking 7-engine; downgrade to 5-engine
```

The 5-engine answer came from the AP-55 check, not from instinct. Without
that check, the natural tendency would have been to build 7 engines (more
feels more thorough). The Skill ships smaller than the builder's first
impulse.

---

## §5 · Expected Deliverable Shape

```
At kickoff, the projected deliverable was:
  - A2 architectural Skill (5 engines)
  - Voice-doc baked into a reference layer
  - Generate engine that produces 2-3 variants for user pick
  - Register engine enforcing R3 dominance + R5 hard ban
  - Anti-pattern scanner for "common productivity-blog tropes"
  - Lite or Standard delivery tier
  - SQS target: ≥ 81 (Pass)
```

This projection was kept honest — the actual deliverable matched it within
2 engines and ~80 SQS points (see Stage 05).

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-01-creative-A2-R3/01-background　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue the walkthrough | → [`./02-analysis.md`](./02-analysis.md) |
| Skip to L1 court report | → [`./05-evaluation.md`](./05-evaluation.md) |
| Return to case index | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

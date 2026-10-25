# Stage 02 · Analysis (E01-E02 Walk)

> The intent-capture and type-selection journey, shown explicitly.

---

## §1 · E01 Stethoscope · The Four Questions

### Q1 · What does the user LITERALLY say they want?

```
"I want a Skill that drafts blog posts in my voice on productivity topics,
 producing 2-3 variants per topic so I can pick the strongest opening."
```

Surface intent: voice-preserving draft generator with variant selection.

### Q2 · What do they ACTUALLY want (deep intent)?

```
Beyond drafting, they want:
  - Reduced cognitive load when starting a post (the blank-page problem)
  - Trust that the output sounds like THEM, not a generic productivity voice
  - A pattern catcher: when they've already written about X, the Skill should
    notice (using the 60-post backlog as a reference)
```

Surface vs deep gap: surface is "draft generator"; deep is "voice-preserver
+ déjà vu prevention". The Skill must do both, not just the surface.

### Q3 · Hidden constraints?

```
- R5 BANNED entirely (no marketing voice ever leaking in)
- Voice document is private; cannot be exposed in error messages
- User runs this 1-2 times per week; engine load must not feel ceremonial
- User reads each draft attentively; output bloat is worse than under-output
- The "fell-flat" posts must be PATTERN-MATCHED, not just stored — the Skill
  must recognize the failure mode, not just remember which posts failed
```

Q3 surfaced the R5 ban and the "fell-flat pattern recognition" requirement
that wasn't explicit in Q1.

### Q4 · Where is this MOST LIKELY to go wrong?

```
The likely failure modes, in order of probability:

  1. Voice drift toward generic productivity tone (R3 → leaked R5)
  2. Variant-similarity (3 outputs that aren't meaningfully different)
  3. Pattern miss (déjà vu post slips through because the topic phrasing
     differed from prior posts but the SUBSTANCE was the same)
  4. Output bloat (long drafts that feel "complete" but aren't tight)
```

These four became the testing focus in Stage 05.

---

## §2 · Raw-Material Classification

```
Type matrix:
  □ prompt        - Has elements of prompt-engineering but not pure prompt
  □ agent-spec    - No
  ■ methodology   - YES: the voice document IS a methodology
  ■ existing-posts - YES: 60+ posts function as positive/negative examples
  □ SOP            - No formal SOP
  □ pure-intent    - No

Classification: methodology + reference-corpus hybrid
```

This classification mattered because methodology-type Skills produce
different architecture than prompt-type Skills. Methodology needs an
internalization engine; prompt would just need an instantiation engine.

---

## §3 · Information Sufficiency

```
Sufficiency dimensions:
  - User identity:       100% (very specific persona)
  - Domain:              100% (productivity blog)
  - Constraints:         90% (R5 ban explicit, time budget known)
  - Raw material:        95% (voice doc + 60-post reference)
  - Failure tolerance:   75% (Q4 surfaced 4 likely failures; uncertainty
                              about which is highest-impact)
  - Output shape:        80% (variant count known; per-variant length not)

Aggregate: ~90% sufficient → STANDARD TIER eligible. No clarifications
required from user before proceeding.
```

This is unusually high. The user's pre-investment in the voice document
paid off here — most cases start at 60-75% sufficiency and require 1-2
clarification rounds.

---

## §4 · E02 Surveyor · Paradigm Selection

```
Consult shared/architecture-gallery.md:

  Creative paradigm test:
    ✓ Output is content (blog posts) — YES
    ✓ Variation is feature (3 variants requested) — YES
    ✓ Quality is aesthetic + functional — YES (voice match is aesthetic)
  Creative paradigm: SELECTED.

  No secondary paradigm. Some Educational sub-register might appear in
  "explainer posts" but doesn't justify hybrid.
```

Single-paradigm Creative. R3 register confirmed as primary.

---

## §5 · E02 Surveyor · Engine Count + AP-55 Self-Check

```
Initial instinct: 7 engines (Creative-paradigm rich)

AP-55 dual-criteria self-check:

  R1 · "Will user invoke < 1x/week?"
    NO → 1-2 posts/week is clearly above threshold → PASS

  R2 · "Does base model already cover 80%+?"
    NO → Base model produces generic productivity tone; user's voice IS
         the value being added by the Skill → PASS

  Vote layer:
    C1 · Core commitment ≤ 200 words?
      "Generate productivity-voice blog drafts in N variants with
       voice-preservation, déjà-vu detection against backlog, R5 ban,
       fell-flat pattern avoidance." ≈ 180 words → YES (small)

    C2 · Engines < 3?
      Need at least intent + generate + register → NO (passes)

    C3 · No cross-domain?
      Single domain (writing only, no external APIs) → YES (small scope)

  Vote tally: 2 yes (C1 + C3) → DOWNGRADE one tier

Final decision: 5-engine A2 (downgraded from initial 7).
```

User informed: "I'm going to build this as 5 engines, not 7. Your
commitment is concise and single-domain — 7 would be over-built. M2
Upgrade can add engines later if you find you need them."

User accepted. 5 engines locked.

---

## §6 · Engine Plan

```
E1 Intent + Material:
   Capture topic from user; load voice-doc reference; load post-backlog
   for déjà vu detection.

E2 Generate Variants:
   Produce 2-3 distinct openings + drafts. Variants must differ in
   approach (not just in word choice).

E3 Register Pass:
   Enforce R3 70/30. Hard-ban R5 pollution words (per voice-doc avoid-list).

E4 Déjà-Vu Scan:
   Pattern-match against 60-post backlog. Flag if topic-substance overlap
   exceeds threshold; suggest angle pivot.

E5 Deliver:
   Present 2-3 variants with brief annotation per variant ("this one
   leans on the X angle"; "this one is more contrarian"). Let user pick.
```

The fifth engine (Deliver) is unusual for Creative paradigm — usually
delivery is implicit. Here it's explicit because the variant-annotation
step matters for user efficiency (picking from 3 unannotated drafts is
slower than picking from 3 annotated ones).

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-01-creative-A2-R3/02-analysis　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue to production walk | → [`./03-execution.md`](./03-execution.md) |
| Skip to evaluation | → [`./05-evaluation.md`](./05-evaluation.md) |
| Return to case index | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

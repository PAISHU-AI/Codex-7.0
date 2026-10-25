# Stage 06 · Retrospective

> Honest reflection: what to do differently, surprises, near-misses.
> Per AP-53 case-level rule: at least one specific reservation REQUIRED.

---

## §1 · If I Started Over, I'd...

### Reservation 1 · I'd build the déjà-vu corpus FIRST, not last

```
What we did: Built engines E01-E03 first. Built déjà-vu corpus
             (shared/deja-vu-corpus.md) at Pass 4, treating it as a
             support resource for E04.

What we should have done: Built the corpus FIRST. The corpus dictates
             what E04 can detect; designing E04 before knowing the
             corpus shape forced two passes of E04 revision.

Cost: ~30 minutes wasted on E04 revisions that wouldn't have happened
      if we'd thought about data-before-engine.

Lesson: For Skills consuming external reference data (corpora /
        databases / archives), build the data layer FIRST. Engines are
        easier to fit to data than data to fit to engines.
```

### Reservation 2 · I'd run AP-55 BEFORE writing the engine spec, not after

```
What we did: Wrote the engine count "7" in early notes, ran AP-55 check
             in §5 of analysis, downgraded to 5.

What we should have done: Run AP-55 BEFORE writing any engine count
             into notes. The "7" felt natural and creating it created
             a sunk-cost commitment that the downgrade had to overcome.

Cost: ~10 minutes of "but I already thought of 7" friction.

Lesson: AP-55 is faster to run than to argue with. Default-run it before
        any engine count enters the conversation.
```

### Reservation 3 · I underestimated register-pass simplicity

```
What we did: Built e03-register-pass as 98 lines, flagging AP-16
             (submodule too short) but justifying it.

What we should have done: Embraced the simplicity. AP-16 fires for
             SUBSTANTIVELY short engines. The register pass IS simple
             (load chapter, scan, flag). Adding ceremony to "make it
             feel sized" would have been worse than the AP-16 flag.

Cost: ~15 minutes considering whether to inflate.

Lesson: AP-16 is a P1 advisory, not a P0 block. When the engine is
        genuinely small, document why and accept the warning. Engineers
        who pad code to "feel substantial" produce worse code.
```

---

## §2 · Surprises Encountered

### Surprise · The "fell-flat" pattern detection wasn't pattern-matching

```
Expected: E04 would scan the 5 "fell-flat" posts the user marked and
          learn to recognize their failure mode.

Reality: The fell-flat posts had different surface patterns — they
         failed for DIFFERENT reasons (one was too long, one was too
         theory-heavy, one ended without specificity, etc.).

What this meant: Pattern matching across them wasn't feasible. Instead,
         E04 catches déjà-vu (topic repeat) — which IS pattern-detectable.
         The "fell-flat avoidance" became user judgment + variant
         differentiation, not Skill detection.

Surprise value: HIGH. This is the kind of thing that's invisible until
         you try to implement it. Re-shaped the Skill's value prop.
```

### Surprise · R5 ban list was easier than expected

```
Expected: Detecting marketing-tone leak would require subtle pattern
          recognition (rhythm, intensifier density, etc.).

Reality: User's specific avoid-list (12 words/phrases) covered ~85%
         of actual R5 leakage risk. The remaining 15% was rhythm-based
         and would require deeper register work — but the 85% caught
         by simple word matching was enough for v1.

Surprise value: MEDIUM. Demonstrates the 80/20 of register enforcement:
         word lists catch most leakage; rhythm-based detection is a
         next-version refinement.
```

---

## §3 · Near-Miss Anti-Pattern Triggers

### Near-miss · AP-58 (modify-then-overreact)

```
At Pass 3 mid-engine writing, user changed "5 variants" → "2-3 variants".
This was 1 structural change.

Then instinct fired: "while I'm here, let me also revise..."
This would have been change 2 within the day.

The AP-58 check caught the pattern BEFORE the second change. Stopped,
deferred to future M7, only made the 1 confirmed change.

If AP-58 hadn't caught it → would have made changes 2 and 3 in the same
session → triggered 24-hour cooldown → cost 1 day of delivery delay.

Lesson: AP-58 isn't paranoid; it's load-bearing for build velocity.
```

### Near-miss · AP-49 (register drift)

```
First draft of SKILL.md description included "compelling" once. R5
pollution.

The pollution-word scanner in E03 caught it. One-word fix; description
recompressed to fit budget.

If the scanner hadn't run → user-side review would have caught it
(they're voice-strict) but at the cost of a re-delivery cycle.

Lesson: Register pollution catches at production time save delivery
cycles. They're worth the scanning overhead.
```

---

## §4 · Decisions Second-Guessed

### Second-guess · 5 engines or 7?

```
The AP-55 downgrade said 5. The build worked at 5.

But: was 5 really the right answer, or was it AP-55's bias toward
     conservative scope?

Counter-argument: a 7-engine version would have had:
  - Separate "voice extraction" engine before "generate"
  - Separate "annotation" engine before "deliver"

Would these have added value? Probably marginal. The annotations in
the 5-engine version are good enough.

Verdict: stand by 5. But this is the kind of decision worth revisiting
at v1.1 if user feedback indicates engines are doing too much.
```

### Second-guess · Including 60-post corpus in shared/, not references/

```
Initial decision: shared/deja-vu-corpus.md — corpus is "rules and data"
                  used by E04.

Counter-argument: corpora are CONCEPTUAL — they're "what we know" —
                  arguably belong in references/.

Verdict: ambiguous. shared/ won because E04 directly invokes it as
         operational data, not conceptual reference. But the case
         could be argued either way.

Lesson: shared/ vs references/ split needs clearer guidance for
        operational-data files. Note for v1.1.
```

---

## §5 · Net Outcome

```
Time invested: ~2.5 hours of build + ~30 minutes audit + ~20 minutes packaging
Final SQS:     94/100 (Excellent)
User uptake:   Used Skill 3x in first week post-delivery; voice match
               consistent; déjà-vu caught 1 genuine repeat (would have
               shipped without catching).
Lessons saved: 3 reservations documented above. Reusable for next Creative
               Skill build.

Worth the build? Unambiguously yes. Cost ~3 hours; saves ~30 min per post.
Payback: 6 posts (~3 weeks at user's posting rate).
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-01-creative-A2-R3/06-retrospective　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Compare with engineering case | → [`../case-02-engineering-A3-R2/README.md`](../case-02-engineering-A3-R2/README.md) |
| Return to case index | → [`./README.md`](./README.md) |
| Return to examples index | → [`../INDEX.md`](../INDEX.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

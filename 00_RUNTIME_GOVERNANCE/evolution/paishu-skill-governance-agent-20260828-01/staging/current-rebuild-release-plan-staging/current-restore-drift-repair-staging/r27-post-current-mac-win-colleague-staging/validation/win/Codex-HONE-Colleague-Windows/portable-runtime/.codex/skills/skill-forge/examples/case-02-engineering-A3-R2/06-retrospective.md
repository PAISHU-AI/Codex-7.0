# Stage 06 · Retrospective

> Honest reflection on the API doc generator build.
> Per AP-53 case-level rule: at least one specific reservation REQUIRED.

---

## §1 · If I Started Over, I'd...

### Reservation 1 · I'd build E07 Determinism Check FIRST

```
What we did: Built E1 → E2 → E3 → E4 → E5 → E6 → THEN added E07
             Determinism Check at Pass 4.

What I'd do: Build E07 SECOND, right after E01. Why? Because:
             - The determinism requirement was THE most important constraint
             - E07's existence shapes every other engine (sorted serialization,
               explicit ordering, no timestamps in output)
             - Building E1-E6 without E07 in mind required retrofitting

Cost: ~45 minutes retrofitting sorted-by-key serialization across E05
      after E07 caught the determinism failure.

Lesson: For Skills with non-negotiable cross-cutting constraints
        (determinism, security, latency), build the VERIFIER for that
        constraint first. Other engines then design around it.
```

### Reservation 2 · I'd document the TWR customization more visibly

```
What we did: Built `twr-build-time-verifier.md` as a quiet replacement
             for `twr-dual-script.md`.

What I'd do: Put a callout at the TOP of TWR's main entry saying:
             "THIS SKILL CUSTOMIZED TWR — see §X for differences from
             standard skill-forge TWR."

Reason: A future team member maintaining this Skill won't naturally
        know the customization. They'll grep for `twr-dual-script.md`,
        not find it, and be confused.

Cost: Possibly 30 minutes of future maintenance confusion. Cheap to
      prevent now.

Lesson: When customizing skill-forge defaults, declare the customization
        loudly. The audit trail is the gift to your future self.
```

### Reservation 3 · I should have asked about CI variant earlier

```
What we did: At kickoff, asked about general CI integration.

What I missed: The team has TWO CI variants — fast (per-PR) and full
               (nightly). Doc regeneration was planned for fast, but
               full would have been more appropriate.

Discovery time: Mid-evaluation, when SC tests revealed the Skill takes
               ~30s per doc. 18 services × 30s = 9 minutes added to
               every PR. The team flagged this and we moved to nightly.

Cost: One round of M2 Upgrade to pipeline change. ~1 hour rework.

Lesson: For CI-integrated Skills, ASK about the specific pipeline variant
        and time budget. "Will run in CI" isn't specific enough.
```

---

## §2 · Surprises Encountered

### Surprise · Path 2 removal was a feature, not a workaround

```
Initial framing: "We have to remove Path 2 because CI has restricted
                  network. This is a limitation."

Real value: Removing Path 2 forced separation of generation-time and
            build-time. This separation produced:
              - Deterministic generation (clean CI diffs)
              - Auditable URL changes (whitelist diff is committed)
              - Decoupled failure modes (network issues don't block doc gen)

What started as constraint accommodation became architectural advantage.
The team now prefers this pattern for OTHER cross-domain Skills.

Surprise value: HIGH. Reframed how the team thinks about TWR generally.
```

### Surprise · R1 register required no enforcement effort

```
Expected: R5 marketing leak would be a real risk in technical docs
          ("amazing performance characteristics", "industry-leading
          throughput").

Reality: Technical OpenAPI specs don't HAVE marketing content. R1 was
         natural. E09 pollution scan returned 0 flags.

Contrast: Case-01 (Creative) had to ACTIVELY suppress R5 leak.
          Case-02 (Engineering) had no such risk.

Lesson: Register concerns are paradigm-specific. R1 polices itself in
        Engineering content; R3 needs vigilance in Creative; R4 needs
        active simplification in Educational. Adapt enforcement intensity
        to paradigm.
```

---

## §3 · Near-Miss Anti-Pattern Triggers

### Near-miss · AP-44 (force-output despite insufficiency)

```
During Pass 3 of E03 Style Inject, a tempting shortcut appeared:
  "If the OpenAPI spec is missing the `examples` field for a response,
   just generate a generic example like {'status': 'ok'}."

This would have been AP-44 — forcing output when input is insufficient.

Caught by: E01 Parse OpenAPI's validation rules (which required `examples`
           per team style-guide Rule 2).

Result: E03 properly halts with "missing examples for endpoint X"
        diagnostic. Doesn't fabricate.

If AP-44 had fired: docs would have shipped with FAKE examples that
                    users would copy into their code, then wonder why
                    requests failed.

Lesson: AP-44 in Engineering Skills is silent-killer territory. The fake
        output looks valid; users trust it; they get burned in production.
        Iron rule against fabrication isn't optional.
```

### Near-miss · AP-55 R2 reconsidered mid-build

```
During Pass 4, a colleague asked: "Doesn't Claude 4.7 already generate
decent API docs from OpenAPI specs?"

Question prompted: Are we past R2 (model coverage ≥ 80%)?

Honest re-check: For GENERIC API doc, yes — model coverage is high.
                 For OUR team's STYLE GUIDE + TWR + DETERMINISM, no —
                 those are the Skill's value-add. Without those, a
                 model alone is sufficient.

Conclusion: AP-55 R2 stays clear. The Skill's value is in the layered
            customizations, not generic doc generation.

Documented this re-check in QUALITY-AUDIT.md to prevent future "why
do we have this Skill?" questions.
```

---

## §4 · Decisions Second-Guessed

### Second-guess · 9 engines, not 7?

```
The PASTED 9-engine reference design includes register pass + audit
trail + determinism check.

Could we have done it in 7? Probably:
  - Merge audit trail (E08) into determinism check (E07)
  - Skip register pass (E09) — R1 self-polices

But: the 9-engine separation makes maintenance clearer. When
determinism breaks (future), it's clearly an E07 issue, not "the audit
section of an E08 hybrid". Separation pays maintenance dividends.

Verdict: stand by 9. But this is the kind of call where reasonable
people could disagree.
```

### Second-guess · Pro tier or Standard?

```
Team requested Pro. Honest reflection: was it warranted, or were they
just optimizing for ceremony?

Arguments for Pro:
  - Regulated industry-adjacent (financial APIs in their docs)
  - 30+ services = high blast radius if doc generator is buggy
  - Team wanted audit trail for compliance reasons

Arguments against:
  - First-version, no production proof
  - Could have started Standard, upgraded to Pro at v1.1

Verdict: Pro was right. The audit ceremony surfaced 3 yellows that
         would have been invisible in Standard, and those yellows are
         actionable. Pro paid for itself.
```

---

## §5 · Net Outcome

```
Time invested:    ~5 hours build + ~1.5 hours audit + ~30 min packaging
Final SQS:        97/100 (Excellent)
Deployment:       In team CI as of 2026-05-20
First-week ROI:   3 doc drifts caught, 1 stale URL flagged
                  (saved estimated 4 hours of manual review)

Lessons saved:    3 reservations documented above. Reusable for other
                  Engineering-paradigm Skill builds (especially cross-
                  domain ones requiring TWR customization).

Worth the build?  Yes. ~6.5 hours invested; payback under 2 weeks at
                  current team usage. Plus the audit-trail value (hard
                  to quantify but real for compliance).
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-02-engineering-A3-R2/06-retrospective　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Compare with creative case | → [`../case-01-creative-A2-R3/06-retrospective.md`](../case-01-creative-A2-R3/06-retrospective.md) |
| Return to case index | → [`./README.md`](./README.md) |
| Return to examples index | → [`../INDEX.md`](../INDEX.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

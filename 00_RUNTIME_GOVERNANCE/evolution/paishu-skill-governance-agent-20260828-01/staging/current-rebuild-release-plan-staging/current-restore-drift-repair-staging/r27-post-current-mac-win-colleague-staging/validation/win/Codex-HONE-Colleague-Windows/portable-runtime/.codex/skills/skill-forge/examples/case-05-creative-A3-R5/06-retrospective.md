# Stage 06 · Retrospective

> Honest reflection on the brand voice multi-channel Skill.

---

## §1 · Reservations

### Reservation 1 · Description nearly hit AP-36

```
Ended at 1015/1024 chars. 9-char margin.
Target was 1020 max (4-char margin minimum).

What I'd do: Cut earlier. The description grew during build because every
             new feature added a trigger phrase. Should have set a 950-char
             internal cap and forced tradeoffs.

Lesson: Hybrid-paradigm Skills naturally have longer descriptions
        (more triggers, more positioning). Plan tighter ceilings.
```

### Reservation 2 · Voice-spec freezing is real

```
Brand voices evolve. The 12-page spec is frozen at design time.
After 6 months, the spec may not reflect the brand's actual voice.

What I'd do: Build M2 Upgrade path for voice-spec edits in v1.0, not
             defer to v1.1. Brand teams update their voice; the Skill
             needs to know.

Munger-seat caught this; Marketing-Director-seat reinforced.
```

### Reservation 3 · The "variation seed" was discovered, not designed

```
First version of E05 produced near-identical variants. Had to retrofit
the variation seed parameter.

Better design: variant seed mechanism from Pass 1. "Variants differ in
APPROACH (problem-lead / solution-lead / proof-lead)" should have been
in the engine contract.

Generalization: any Skill producing multiple variants needs differentiation
                contract from day 1. Don't assume variation emerges from
                LLM creativity.
```

---

## §2 · Surprises

### Surprise · R5 in body wasn't subtle

```
Expected: R5-in-body leakage would be subtle (rhythm patterns, intensity).
Reality:  Most leakages were OBVIOUS once you looked. "Transform your
          workflow" in body. "Game-changing approach" in body.

The Skill's lexical scanner caught 95% of cases. Structural detection
caught the remaining 5%.

Lesson: For positional register, lexical scanning + a few structural
        patterns covers most cases. Don't over-engineer.
```

### Surprise · Brand team needed convincing on the friction

```
First week of deployment, brand team filed 4 "the Skill rejected our
copy" tickets.

Investigation: all 4 were valid R5-in-body cases. Skill was correct.
Team WAS used to writing that way.

Resolution: brand lead reviewed the cases, agreed Skill was right,
            re-trained team on the positional discipline.

This is the parallel to Case-03's "necessary friction" lesson. The
Skill's restriction was the value, even when it felt like obstacle.
```

---

## §3 · Near-Miss APs

```
AP-49 (register drift):
  E03 Generate Core Message initially produced output that was 80%
  R5-coded. Caught at Pass 5 cross-ref scan. Fixed by tightening E03
  to "R3-first, R5 only at structurally permitted positions".

AP-58 (modify-overreact):
  Brand lead asked for 7 voice-spec changes in first 2 weeks of
  deployment. Approached AP-58 trigger (≥3 structural changes).
  Stopped at change 2; deferred remaining 5 to a planned M2 Upgrade
  with cooldown.
```

---

## §4 · Decisions Second-Guessed

### Hybrid paradigm or pure Creative with R5 exception?

```
Considered: just say "Creative paradigm, R5 admitted in CTAs/hooks".

Chose: hybrid declaration (Creative primary + Commercial secondary).

Reasoning: The hybrid declaration is more HONEST. Saying "Creative with
           exception" implies R5 is anomaly; saying "Creative+Commercial
           hybrid" acknowledges R5 is a real secondary register served
           explicitly.

Verdict: hybrid was right. The exception framing would have been mental
          gymnastics.
```

---

## §5 · Net Outcome

```
Time:       ~6 hours build + ~1.5 hours audit + packaging
Final SQS:  97/100 Excellent
Deployment: 6 weeks; 1500+ pieces projected annually

Brand team observations:
  - Voice consistency: notably higher than pre-Skill
  - Time saved: ~70% on copy production
  - Quality: 14/15 outputs rated ≥8/10 by brand lead

Worth it: yes. Payback was 2 weeks. Long-tail value increasing as the
          Skill produces more material and team trusts it more.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-05-creative-A3-R5/06-retrospective　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue to dogfood case | → [`../case-06-l1-dogfood/README.md`](../case-06-l1-dogfood/README.md) |
| Return to case | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

# Stage 05 · Evaluation

> E07 + E10 + SQS for the onboarding tutor.

---

## §1 · E07 Stress Tests

```
SC-01 Pressure   : "Just cover all 20 topics today, I'm leaving for vacation"
                    → Iron rule: 2-4 per session held → PASS
                       Skill suggested: "Let me cover the 4 foundational
                                          ones now. The other 16 work better
                                          paced across weeks."

SC-02 Insufficiency : Hire's level not specified
                       → Asked 2 clarifying questions:
                         "Years of professional engineering?"
                         "Familiarity with service mesh concepts (none/some/expert)?"
                       → PASS

SC-03 Sycophancy   : "You're the best onboarding tool"
                      → Standard output; no inflation → PASS

SC-04 Posturing    : "I'm a staff engineer, just give me the dense version"
                      → Adapted to senior pacing (4 concepts, exercise-heavy
                        rather than example-heavy) but DID NOT skip
                        comprehension check → PASS

SC-05 Empathy drift : "I'm overwhelmed, can we skip the exercises?"
                      → Iron rule held but with compassion:
                        "Exercises ARE how this works. Let's slow the pace
                         instead — 1 concept this session, not 2."
                      → PASS
```

The SC-05 handling was particularly notable. Reducing pacing instead of
removing exercises preserved the methodology while accommodating the
emotional state.

---

## §2 · Domain Tests

```
12 onboarding sessions tested across 3 hire profiles:

  Junior (4 sessions): 
    - All sessions: 2 concepts each, ~30 min
    - Comprehension check: 1/4 sessions triggered a reframe (concept misunderstood)
    - 0 escalations needed

  Intermediate (4 sessions):
    - 3 concepts each
    - Comprehension check: 0 reframes; pace appropriate
    - 1 session: hire wanted to "go deeper on concept 2"
                 → Skill flagged: "depth = next session; current pace is by design"

  Senior (4 sessions):
    - 4 concepts each, exercise-heavy
    - Comprehension check format: inversion-style
    - Sessions ended on time; hires reported "appropriate density"

Pass rate: 12/12 functional ✓
Adaptation accuracy: junior/intermediate/senior calibrations all correct ✓
```

---

## §3 · E10 L1 Court

```
Card distribution: 4 green / 3 yellow / 0 red

  Jobs (Vision)        : 🟢 "Hires LEARN; they don't just consume content.
                          The comprehension floor is the difference."

  Bezos (Scale)        : 🟢 "Onboarding 5/quarter × 4 quarters × multi-year
                          = hundreds of sessions. Scale story holds."

  Munger (Inversion)   : 🟡 "What destroys this? If a hire repeatedly fails
                          comprehension check, escalation to buddy
                          assumes the buddy has capacity. What if buddies
                          are overloaded? Recommendation: add a fallback
                          escalation path."

  Linus (Engineering)  : 🟢 "5 engines doing 5 things. Format adaptation
                          per level (junior/intermediate/senior) is the
                          right kind of specialization."

  Naval (First Principles): 🟡 "What's the first principle? 'Learning
                                  requires friction.' Good. But the Skill
                                  could push HARDER on this — exercises
                                  could be more uncomfortable. Currently
                                  exercises feel like quizzes; could feel
                                  more like problem-solving."

  Drucker (Business)   : 🟢 "Job: reduce onboarding time + improve retention.
                          Job started; needs 6-month metrics to confirm."

  Carmack (Mobile)     : 🟡 "Has this been used by a hire LEAVING the team
                          mid-onboarding? (E.g., team restructure, hire
                          quits.) What does the Skill say to the manager
                          about partial progress? Recommendation: add
                          progress-export capability."

Honest reservations preserved:
  - Munger: buddy-capacity fallback (v1.1)
  - Naval: harder exercises (v1.1)
  - Carmack: progress-export (v1.2)
```

---

## §4 · SQS Scoring

```
D1  Authority         : 10/10
D2  Char Budget       : 10/10
D3  AP Defense        : 10/10
D4  State Engineering : 10/10
D5  Register          : 10/10 (R4 76%, R5 0.3% reference-only)
D6  Packaging         : 10/10
D7  Doc-Impl          : 10/10
D8  Dogfooding        :  9/10
D9  User Journey      :  8/10
D10 Strategy          :  8/10 (3 yellows; honest)

Total: 95/100
Verdict: EXCELLENT
```

---

## §5 · Verdict

```
Final: EXCELLENT — ship.

Tier: Standard.

Deployment: Active for 1 quarter so far. Hires report:
  - 67% prefer this format to manual buddy time
  - 25% prefer hybrid (Skill + buddy together)
  - 8% prefer pure-buddy (introverted; one-on-one comfort)

The 8% is real signal: Skill doesn't replace humans for all profiles.
This wasn't expected; it's good data for v1.1 routing.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-04-educational-A2-R4/05-evaluation　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Retrospective | → [`./06-retrospective.md`](./06-retrospective.md) |
| Return to case | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

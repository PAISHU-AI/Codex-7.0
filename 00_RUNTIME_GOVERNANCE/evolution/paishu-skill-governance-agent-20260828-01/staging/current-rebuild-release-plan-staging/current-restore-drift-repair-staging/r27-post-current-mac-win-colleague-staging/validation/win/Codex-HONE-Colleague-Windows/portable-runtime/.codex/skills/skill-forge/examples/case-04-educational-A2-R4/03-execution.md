# Stage 03 · Execution

> E03-E09 production walk for the onboarding tutor.

---

## §1 · Pass 1 Skeleton

```
onboarding-tutor/
├── SKILL.md
├── engines/ (5 stubs)
├── shared/
│   ├── anti-patterns.md
│   ├── topic-map.md           (20 topics with concept summaries)
│   ├── glossary.md            (80 team terms; consultable inline)
│   └── onboarding-anti-patterns.md (6 user-observed failures)
├── references/
│   ├── knowledge-map.md
│   ├── state-engineering-foundation.md
│   ├── register-glossary-r4.md
│   └── pacing-templates.md    (junior/intermediate/senior pacing)
└── compilers/, checklists/, schemas/, scripts/

~22 files total.
```

---

## §2 · Pass 2 Master

```
SKILL.md decisions:
  - Description: 850/1024 chars
  - Routing: M1 default; M2/M4/M7/M8 supported
  - Module Lookup: 16 entries

Special section: "Session-Time Budget" — the master declares 30-45 min
per session as the pacing contract. Engines design around this.
```

---

## §3 · Pass 3 Engines

### E04 Comprehension Check (174 lines, load-bearing)

```
Procedure per concept:
  1. Brief recall question (multiple-choice or short-answer)
  2. Hire responds
  3. Skill evaluates:
     - Strong → proceed to next concept
     - Weak  → REFRAME concept in alternative way
     - Re-test
     - If still weak → halt; flag for buddy intervention

Reframe alternatives (per concept):
  - Concept defined → reframe via example
  - Example given   → reframe via analogy
  - Analogy used   → reframe via diagram (when applicable)

Three reframes max. If hire still struggling → escalate; this isn't
a Skill problem, it's a human-touch moment.
```

### E02 Concept Selection (118 lines)

```
Procedure:
  - Per session: pick 2-4 concepts (NOT more)
  - Order by dependency (foundational first)
  - Respect hire's level (E1 output)

Refusal mode:
  - If user requests "cover all 20 in one session" → refuse
  - Iron rule: 2-4 per session, no more
```

---

## §4 · Pass 4 Shared + References

```
shared/topic-map.md:
  20 topics structured as:
    {topic_id, concept_summary, example_seed, exercise_seed,
     prerequisites, common_misconceptions, glossary_anchors}

  The glossary_anchors field links specific terms to the 80-term
  glossary. E04 uses this to surface "you used term X — here's
  its definition" mid-content.

shared/onboarding-anti-patterns.md:
  6 user-observed failures, each with:
    trigger / detection / repair
    
references/pacing-templates.md:
  Junior:        2 concepts per session, heavy on examples
  Intermediate:  3 concepts per session, balanced
  Senior:        4 concepts per session, exercise-heavy
```

---

## §5 · Mid-Production Surprise

```
During E04 testing with a "senior" hire profile:

  Initial design: All hires get the same comprehension check format.
  
  Surprise: Senior hires found the multiple-choice format INSULTING.
            ("I'm not in grade school.")

  Fix: E04 adapts check format per level:
       - Junior:        Multiple-choice + short answer
       - Intermediate:  Short answer + "explain in your own words"
       - Senior:        "What's the failure mode of this approach?"
                        (inversion check; senior-appropriate rigor)

  This was a real surprise. The original design accidentally created
  age-inappropriate content. Lesson: pacing isn't just about depth;
  it's about format too.
```

---

## §6 · Pass 5 Cross-Ref

```
All references resolve. One issue: glossary_anchors in topic-map referenced
3 terms not in glossary.md. Fixed by adding those terms.

This is a common Educational-Skill bug: the topic content evolves faster
than the glossary, leaving orphan term references.
```

---

## §7 · E09 Register

```
R4 dominance: 76% (target 70%) ✓
R1 acceptable: 18% (technical content sections)
R3 illustrative: 5% (metaphors in concept blocks)
R5 pollution: 0.3% — all in onboarding-anti-patterns.md as banned-list
              (not actual leakage)

E09 clean.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-04-educational-A2-R4/03-execution　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue | → [`./05-evaluation.md`](./05-evaluation.md) |
| See deliverables | → [`./04-deliverables/`](./04-deliverables/) |
| Return to case | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

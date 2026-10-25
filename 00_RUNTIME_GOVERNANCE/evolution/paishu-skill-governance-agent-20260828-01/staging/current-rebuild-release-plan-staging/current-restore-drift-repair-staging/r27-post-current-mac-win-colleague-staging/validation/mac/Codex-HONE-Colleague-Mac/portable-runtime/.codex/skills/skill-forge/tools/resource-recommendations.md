# Resource Recommendations

> External resources for deepening skill-forge expertise.
> All URLs verified per `mechanisms/task-website-resolver.md` Path 1 (whitelist).

---

## When to Use This Tool

You've used skill-forge for a while and want to go deeper into the underlying disciplines: AI engineering, prompt engineering, methodology systematization, quality engineering, decision theory.

---

## Tier 1 · Anthropic Official Resources

```
docs.anthropic.com         — Claude API + Skills documentation
agentskills.io             — Skills ecosystem reference
anthropic.com/research     — Mechanistic interpretability + AI safety papers
```

These are the upstream sources. skill-forge's `metadata.upstream_compliance` field references Anthropic Skills Spec 2026-04. Re-check periodically for spec updates.

---

## Tier 2 · Methodology + Quality Engineering

### Software architecture quality
- "A Philosophy of Software Design" by John Ousterhout — applies directly to module boundaries (AP-02 territory)
- "Building Evolutionary Architectures" by Ford/Parsons/Kua — informs M2 Upgrade thinking
- Tech-leadership writings on decision documentation (ADR pattern)

### Prompt engineering / LLM context engineering
- OpenAI cookbook on Prompt patterns
- Anthropic prompt engineering docs (under `docs.anthropic.com`)
- The "Stateful workflows" patterns from agent frameworks

### Quality / process engineering
- Toyota Production System (lean / one-piece flow) — informs E03's 5-Pass discipline
- "The Checklist Manifesto" — informs `checklists/` structure
- TPM (Total Productive Maintenance) — informs M4 re-audit cycles

---

## Tier 3 · Underlying Disciplines

### Decision theory + judgment
- Daniel Kahneman, "Thinking, Fast and Slow" — System-1 / System-2 mapping to AP-58 pendulum
- Annie Duke, "Thinking in Bets" — informs honest-reservation rule (AP-53 defense)
- Charlie Munger, "Poor Charlie's Almanack" — direct source for Munger-seat inversion thinking

### Systems thinking
- Donella Meadows, "Thinking in Systems" — informs the Asset(t) equation in `references/knowledge-map.md`
- Russell Ackoff on systems vs aggregates — informs why engines are NOT just utility functions

### Pedagogy (for educational-paradigm Skills)
- Bruner, "The Process of Education" — scaffolding patterns relevant to R4 register
- Schön, "The Reflective Practitioner" — informs `06-retrospective.md` discipline

---

## Tier 4 · Communities + Peer Learning

```
Skill engineering is a young discipline. Communities to engage:

  - Anthropic Discord (general AI engineering)
  - r/LocalLLaMA + r/MachineLearning (broader LLM context)
  - Mailing lists on agent frameworks
  - Conference talks: LangChain, MLOps Community, AI Engineer

Treat community advice critically. Anti-patterns (AP-XX) here are
specific to skill-forge philosophy; other frameworks may have different
priorities.
```

---

## Tier 5 · Reading Order Suggestion

```
If you have 2 hours:
  → Anthropic Skills docs (`docs.anthropic.com`)
  → skill-forge's own `references/knowledge-map.md` + `practice-handbook.md`

If you have 10 hours:
  → Above PLUS Ousterhout's "A Philosophy of Software Design"
  → PLUS Kahneman's chapters on heuristics and biases

If you have 50 hours:
  → All of the above
  → PLUS deep dive into mechanistic interpretability (Anthropic research)
  → PLUS Munger + Naval foundational essays
  → PLUS attempt 3-5 different Skill builds yourself (the best teacher)
```

---

## What's NOT On This List (and Why)

```
Specific tutorials / "10 prompts for X" lists:
  → Skill engineering isn't about prompts; it's about architecture.
    These tutorials teach the wrong abstraction level.

Productized "build a Skill in 10 minutes" services:
  → Speed at the cost of audit discipline; usually skip L1 court entirely.
    Use them to learn the surface; skill-forge handles the depth.

Marketing-tier blog posts:
  → Pattern-match for what's substantive vs what's content marketing.
    A trustworthy resource cites primary sources and acknowledges tradeoffs.
```

---

## Maintenance Note

```
This file is a curated reading list. It depreciates fast:
  - Books stay relevant for years
  - Frameworks / docs update every 6 months
  - Communities migrate / die

Re-audit this file every 6 months. Drop dead links. Add genuinely
new resources. Resist the urge to add resources you haven't read.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：工具层 · tools/resource-recommendations　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need skill-forge's own foundation | → [`../references/knowledge-map.md`](../references/knowledge-map.md) |
| Need practice wisdom | → [`../references/practice-handbook.md`](../references/practice-handbook.md) |
| URL verification protocol | → [`../mechanisms/task-website-resolver.md`](../mechanisms/task-website-resolver.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

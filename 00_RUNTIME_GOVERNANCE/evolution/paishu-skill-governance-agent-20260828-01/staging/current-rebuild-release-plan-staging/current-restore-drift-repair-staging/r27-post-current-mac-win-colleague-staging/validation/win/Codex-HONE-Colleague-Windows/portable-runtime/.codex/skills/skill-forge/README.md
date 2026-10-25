# skill-forge · README

> Architectural Skill Compiler · Genesis Edition · **v1.0** · 2026-05
> Author: <UserName> | License: Copyright © 2026 by <UserName>. All rights reserved.

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   ⚡ Expert Knowledge(t) − Model's Prior(t) = Skill Asset(t)
   · t is a time variable; models iterate every 18-24 months
   · Skills depreciate → shared/skill-depreciation.md
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

   📦 Output Format Iron Rule (immutable):
      Package Format = ZIP
      File Extension = .skill
      Details → shared/packaging-protocol.md §0
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

This file is the **quick navigation** for skill-forge. Full methodology and routing rules live in [`SKILL.md`](./SKILL.md).
30-second onboarding → [`tools/quick-start-card.md`](./tools/quick-start-card.md).

---

## One-Line Positioning

**Forge methodology trapped in your team's heads into AI-callable architectural assets (A2/A3 level) — so know-how no longer walks out when people leave.**

---

## Who Are You? (Five-Persona × Five-Scenario Map)

| Persona | What's in your head | What you think when opening skill-forge | Your path |
|---------|--------------------|-----------------------------------------|-----------|
| **Zero-asset Explorer** | Nothing yet, just discovering Skills | "Can I learn this? Where do I start?" | Read `playbooks/decide-or-not.md` first to judge necessity, then `beginner-guide.md` |
| **Prompt Holder** | Well-tuned Prompts scattered in notes / docs / Notion | "How do I solidify these into team assets so colleagues invoke them via AI?" | M1 Create + upgrade-conversion mode |
| **SOP Holder** | A team SOP document (20+ steps, with branches and exceptions) | "How do I make AI run the SOP automatically instead of me re-explaining each time?" | M1 Create + SOP-to-Skill path |
| **Methodology Holder** | A self-distilled methodology (in a book / training deck / internal wiki) | "How do I get the methodology actually used, not just read?" | M1 Create A3 + L1 Strategic Court acceptance |
| **Existing Skill Holder** | Already have a Skill but it has issues | "Doesn't trigger / output degraded / what's the score?" | M4 Diagnose / M5 Debug / M7 Precision / M8a Verify / M8b Optimize |

> Five personas cover the full journey from "zero-asset learning" to "existing-asset optimization." Full self-check → [`playbooks/decide-or-not.md`](./playbooks/decide-or-not.md).

---

## What Version?

| Field | Content |
|-------|---------|
| Version | **v1.0 · Genesis Edition · 2026-05** |
| Lineage | Reborn from skill-builder-agent v2.6.1.4 (Chinese sibling, retained as cross-cultural archive) |
| Positioning | Produces architectural Skills only (A2/A3); A0/A1 single-file deprecated (AP-51); light when light suffices (AP-55); self-audit anti-contamination (AP-56); pendulum guardrails (AP-58) |
| v1.0 Features | All verified mechanisms from the lineage's v2.6.1.4 final state, re-cast in native English |
| Anti-patterns total | **61** core (P0 Blocker 25 + P1 Warning 23 + P2 Suggestion 13) + **3** AP-LANG sub-suite (P2 advisory) |
| SQS scoring | 10-dimension 100-point (D8 includes timestamp freshness) |
| Register system | R1-R5 register enforcement (engineering / strategy / creative / educational / commercial) |
| Cross-domain mechanism | TWR (Task-Website-Resolver) for external platforms / APIs |
| Worked case studies | 6 cases (creative-A2 / engineering-A3 / strategy-A2 / educational-A2 / creative-A3 hybrid / L1 dogfood) |
| Language policy | Five-tier system (interaction / output / identifiers / triggers / system messages) — see `references/language-policy.md` |
| Upstream compliance | Anthropic Skills Spec 2026-04 / agentskills.io |
| Compatibility | Claude Code / Claude.ai / API / Copilot / Codex / Gemini CLI / Cursor |

---

## File Tree (High-Level)

```text
skill-forge/
├── SKILL.md                       ← Master control (Single Source of Truth)
├── README.md                      ← This file
├── CHANGELOG.md
├── QUALITY-AUDIT.md
│
├── engines/                       ← Ten engines (E01~E10)
├── compilers/                     ← Architectural Skill compilation rule set
├── mechanisms/                    ← Task-website resolver (TWR)
├── shared/                        ← Internal shared resources
├── references/                    ← Reference library (incl. language-policy)
├── templates/                     ← External template library
├── schemas/                       ← Output schemas (frontmatter / L1 report / SQS / etc.)
├── checklists/                    ← Quality gates and pre-production checks
├── workflows/                     ← Standard workflows (Mermaid)
├── tools/                         ← External toolkit
├── playbooks/                     ← Three-tier learning manuals
├── scripts/                       ← Python 3.10+ utilities
├── evals/                         ← Eval cases (dev-only; excluded from .skill)
└── examples/                      ← Six deep-teaching cases
```

> Detailed routing and per-file load triggers → [`SKILL.md`](./SKILL.md) "Progressive Loading Strategy" section.

---

## Quick Start (4 Steps)

```text
1. Read tools/quick-start-card.md (30 seconds)
2. Run playbooks/decide-or-not.md to confirm you really need an architectural Skill
3. Pick a mode (M1 Create most common); read the corresponding workflows/M{N}-*-flow.md diagram
4. Execute → run scripts/self_audit.py + scripts/calculate_sqs_score.py → package via scripts/package_skill.py
```

---

## Three Beliefs

1. A Skill is the AI's operations manual — workflow + toolkit + memory body fused.
2. Good Skill = Expert's exclusive knowledge − Model's prior. Stacking basics wastes tokens.
3. Skeleton before flesh; protocol before content. A Skill without routing is prose; a module without protocol is paper.

---

## Output Format Iron Rule

```
Package Format = ZIP
File Extension = .skill
```

Dual hard constraint. Any violation triggers AP-34 P0 Blocker. Details in [`shared/packaging-protocol.md`](./shared/packaging-protocol.md) §0.

---

## Meta-Layer Self-Audit Defense

A tool's greatest blind spot is "watching itself." skill-forge ships eight self-audit defenses by default (AP-34/53/55/56/58 + Skill depreciation tracking + promise-implementation recheck + external dogfooding). Full mechanism table in [`SKILL.md`](./SKILL.md) "Meta-Layer · Self-Audit Defense Mechanism Overview" section.

---

## Related References

- Cognitive map → [`references/knowledge-map.md`](./references/knowledge-map.md)
- State engineering → [`references/state-engineering-foundation.md`](./references/state-engineering-foundation.md)
- Anti-patterns (61) → [`shared/anti-patterns.md`](./shared/anti-patterns.md)
- Packaging protocol → [`shared/packaging-protocol.md`](./shared/packaging-protocol.md)
- Compiler index → [`compilers/COMPILER-INDEX.md`](./compilers/COMPILER-INDEX.md)
- L1 Strategic Court → [`engines/e10-strategic-court.md`](./engines/e10-strategic-court.md)
- Templates → [`templates/INDEX.md`](./templates/INDEX.md)
- **Loading router (mode-to-file matrix)** → [`references/loading-router.md`](./references/loading-router.md)

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：根/主控 · README　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Want to start building immediately | → `tools/quick-start-card.md` |
| Need decision: build or not? | → `playbooks/decide-or-not.md` |
| Want to understand authoring philosophy | → `references/knowledge-map.md` |
| Return to master control | → `SKILL.md` |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**

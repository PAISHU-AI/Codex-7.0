# Knowledge Map · Cognitive Foundation

> **Role**: The bedrock of skill-forge. Internalize before any production, diagnosis, or design judgment. This file answers the four most fundamental questions: *What is a Skill? Why build it? What's "good"? How to think about it semantically?*
>
> **Read order**: Required tier · loaded on every skill-forge trigger.

---

## §1 · Field Manifesto

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   A Skill is not a Prompt.
   A Skill is not an Agent setup.
   A Skill is not a pile of Markdown files.

   A Skill IS the AI's operations manual —
   workflow + toolkit + memory body fused into one
   architectural asset that survives the person
   who wrote it.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## §2 · The Skill Equation (time-variable)

```
   ⚡ Expert Knowledge(t) − Model's Prior(t) = Skill Asset(t)
```

| Variable | Meaning | Time dependency |
|----------|---------|----------------|
| **Expert Knowledge(t)** | What domain experts know but models don't — methodology, edge cases, decision heuristics, anti-patterns | Grows slowly with practice |
| **Model's Prior(t)** | What the base model already knows from training | Grows fast (18-24 month cycles) |
| **Skill Asset(t)** | The differential — what the Skill must encode | **Shrinks over time** |

**Consequence**: Skills depreciate. A Skill built today may be obsolete in 18-24 months if its content is absorbed into the next model generation. See [`../shared/skill-depreciation.md`](../shared/skill-depreciation.md) for the audit cycle.

**Inversion test**: If Expert(t) ≈ Model(t), the Skill Asset(t) ≈ 0 — building a Skill here is waste. This is the AP-55 reverse guardrail's first-principle origin.

---

## §3 · Three-Layer Architecture

| Layer | What it owns | Authority |
|-------|-------------|-----------|
| **Master layer** | Routing, mode gate, red-line guardrails, single source of truth | Cannot be overridden by submodules |
| **Knowledge layer** | Rules, concepts, anti-patterns, FAQ, glossary, knowledge maps | Subordinate to master |
| **Execution layer** | Templates, examples, tools, workflows, scripts, playbooks | Subordinate to knowledge |

**Rule**: Authority flows downward only. A template cannot contradict an anti-pattern; an anti-pattern cannot contradict the master.

**Violation pattern**: When a submodule starts redefining what the master already defined → AP-01 (master authority broken).

---

## §4 · Three-Tier Loading Strategy (semantic)

```
🔴 Required  → loaded every time (5 files, the "cognitive priming")
🟡 On-demand → loaded along the task path (via 📍 Next-Read chains)
⚪ Optional  → loaded only when user explicitly asks
```

**Why chained, not preloaded**: Token budget is finite. The 19-file preload of v0.x designs forced every trigger to drag the full encyclopedia. Genesis Edition uses **lazy semantic walking** — the AI reads the master, follows Next-Read by task context, never reads what it won't use.

**Detailed routing matrix**: [`./loading-router.md`](./loading-router.md).

---

## §5 · The "Good Skill" Formula

```
Good Skill =  Expert-exclusive density (high)
           ×  Routing clarity (no ambiguity)
           ×  Module boundary cleanness (single responsibility)
           ×  Self-audit closure (catches its own drift)
           ×  Invocability (callable, not just readable)
```

A bad Skill fails at least one factor:
- High density but no routing → "encyclopedia that nobody navigates"
- Clear routing but low density → "decision tree that decides nothing"
- Clean boundaries but no self-audit → "drifts in the second iteration"
- All four but not invocable → "academic paper, not operational manual"

---

## §6 · The Three Personas (who builds Skills)

| Persona | Raw material in head | What's missing |
|---------|---------------------|----------------|
| **Prompt Holder** | Well-tuned Prompts scattered in notes | Architecture + persistence |
| **SOP Holder** | A 20+ step team SOP with branches | Compilation into AI-callable form |
| **Methodology Holder** | A self-distilled methodology (book / training deck / wiki) | Engineering — how to make it ACT, not just be read |

All three share one pain: **exclusive knowledge that walks out when people leave**. skill-forge is the solidification tool.

---

## §7 · Five Core Values

1. **Specificity > Generality** — A Skill that does one thing excellently beats one that does ten things vaguely.
2. **Architecture > Content** — Skeleton before flesh. Content without routing is prose.
3. **Protocol > Freedom** — Every module declares its inputs/outputs/preconditions. Freedom in protocol space = chaos.
4. **Verification > Intuition** — SQS scoring + L1 court + anti-pattern scanning. "Feels right" is the enemy.
5. **Light when light suffices** — AP-55 reverse guardrail. Over-architecting is as bad as under-architecting.

---

## §8 · Six Design Principles

| Principle | Manifestation |
|-----------|---------------|
| **Single Responsibility** | One directory = one core duty (AP-02 catches violation) |
| **Progressive Disclosure** | Required → On-demand → Optional. Plus chained Next-Read. |
| **State Decoupling** | SC-01~05 state engineering. Pressure / missing-info / sycophancy don't degrade output. |
| **Self-audit Closure** | Every module has a Final Check. The Skill audits its own outputs. |
| **Dual Iron Rules** | Promise-implementation recheck (catches drift) + External dogfooding (catches blind spots) |
| **AP-55 Reverse Guardrail** | Build only when Skill Asset(t) > 200 words of value |

---

## §9 · Semantic Vector Field (high-dimension intuition)

When you read this Skill, hold these vectors in mind:

```
   ↑ AUTHORITY                    ↑ INVOCABILITY
   Master control owns truth      Modules are callable
   Submodules carry detail        Not just readable

← SPECIFICITY                          GENERALITY →
   skill-forge does ONE thing           Avoid trying to be
   (forges architectural Skills)        a Swiss Army knife

   ↓ DEPRECIATION                  ↓ EXTERNAL VERIFICATION
   Knowledge ages with t           Dogfood vs Anthropic Spec
   Audit annually                  Beats self-praise
```

These four axes form the design coordinate system. Every architectural decision in skill-forge can be plotted here.

---

## §10 · Anti-Patterns to Internalize (red-line summary)

You don't have to memorize 61 anti-patterns. But internalize these 5 categories:

| Category | Examples | Why it matters |
|----------|----------|----------------|
| **Authority drift** | AP-01 (master broken) / AP-35 (doc-impl drift) | Without authority, the system is prose |
| **State failure** | AP-44~48 (sufficiency, pressure, sycophancy) | AI must hold quality under disturbance |
| **L1 court degradation** | AP-52 (decoration) / AP-53 (mutual praise) / AP-54 (role misalignment) | Self-audit must stay sharp |
| **Architecture mis-fit** | AP-51 (single-file when shouldn't) / AP-55 (over-arch when shouldn't) | Both ends of pendulum |
| **Pendulum overreaction** | AP-56 (history suppression) / AP-58 (modify-then-overreact) | Tool's blindest spots — only external view catches |

Full list: [`../shared/anti-patterns.md`](../shared/anti-patterns.md).

---

## §11 · The Recursive Truth

**skill-forge is itself a Skill**. It must satisfy every rule in this map. Failure to do so = AP-55 violation by the tool against itself. This is the meaning of *"工具产工具的递归"* — the tool that produces tools must obey the tools it produces.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：参考层 · references/knowledge-map　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Now grounded — start producing | → `compilers/COMPILER-INDEX.md` |
| Want to understand state engineering | → `references/state-engineering-foundation.md` |
| Want to see anti-patterns in detail | → `shared/anti-patterns.md` |
| Return to master control | → `SKILL.md` |

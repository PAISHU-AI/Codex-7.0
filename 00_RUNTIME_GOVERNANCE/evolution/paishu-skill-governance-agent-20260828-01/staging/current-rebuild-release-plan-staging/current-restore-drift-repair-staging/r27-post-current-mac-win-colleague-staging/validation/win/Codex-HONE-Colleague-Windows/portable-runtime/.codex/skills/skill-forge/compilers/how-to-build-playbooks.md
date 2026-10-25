# How to Build Playbooks · Tiered-Learning-Manual Compilation Spec

> **Role**: Recipe for compiling files in `playbooks/` — the **process guides** layer. Where tools give immediate action and examples show finished artifacts, playbooks walk the user **through** a process step by step.
>
> **Read order**: On-demand · loaded when user is learning or following a process.

---

## §1 · Playbook vs Tool vs Example vs Reference

```
playbooks/  = PROCESS — "do these things in this order"
tools/      = AID     — "use this when you're stuck on X"
examples/   = ARTIFACT — "here's a complete worked case"
references/ = THEORY  — "this is why things work this way"

Test: does this file walk the user through a sequence of decisions and actions?
  If yes → playbook
  If it's just one decision → tool
  If it shows the result, not the process → example
  If it explains rather than instructs → reference
```

---

## §2 · The Standard playbooks/ Set

```
playbooks/
├── decide-or-not.md          ← AP-55 reverse-guardrail entry; "should I even build a Skill?"
├── beginner-guide.md          ← User journey: zero → first working Skill
├── intermediate-guide.md      ← User journey: working Skill → polished + audited
└── expert-guide.md            ← User journey: production-grade + cross-domain
```

The three tiered guides correspond to user-journey stages. `decide-or-not.md` is special — it's a *meta-playbook* that runs BEFORE the user picks a tier.

---

## §3 · The `decide-or-not.md` Special Pattern (AP-55 reverse-guardrail)

This playbook exists to talk users OUT of building Skills when they shouldn't:

```markdown
# Decide or Not · The AP-55 Reverse-Guardrail Playbook

> Read this BEFORE starting any Skill production.
> Goal: confirm a Skill is the right solution — not over-architecting.

## §1 · The Question
[State the decision: should you build a Skill at all?]

## §2 · The Dual-Criteria Walkthrough
[R1/R2 red lines + C1/C2/C3 vote — see how-to-design-engine-count.md §2]

## §3 · Alternative Outcomes
- A: Prompt is enough → guidance to Prompt engineering
- B: Legacy single-file Skill → out of skill-forge scope
- C: Yes, build → proceed to beginner-guide

## §4 · The 5-Question Pre-Mortem
[5 hard questions to ask yourself before committing]

## §5 · When in doubt → don't build
[Default to NOT building. Building is reversible if the doubt clears later.]

[Version + License + Next-Read]
```

This playbook's existence is itself a defense — it makes the AP-55 self-check visible at the user-tier, not buried in compilers/.

---

## §4 · The Tiered Guide Pattern

`beginner-guide.md` / `intermediate-guide.md` / `expert-guide.md` follow this pattern:

```markdown
# {Tier} Guide · The Journey from {Start State} to {End State}

> Role + prerequisites + expected duration

## §1 · Where You Are
[Identify yourself: which symptoms match this tier?]

## §2 · Where You're Going
[End-state description: what you can do after completing this guide]

## §3 · The Journey Map
\`\`\`
Step 1 → Step 2 → Step 3 → ... → End state
\`\`\`

## §4-N · Per-Step Walkthrough

### Step X · {Verb} {Noun}
**What you'll do**: [concrete action]
**Why it matters**: [purpose connection to end state]
**Reference**: [pointer to deeper doc if user wants formal version]
**Common mistake**: [warning + recovery]
**Time estimate**: [≤ 30 min, 1 hour, etc.]

### Step X+1 · ...

## §M · Verification
[How to confirm you've reached the end state]

## §M+1 · Next Tier
[When/how to graduate to the next guide]

[Version + License + Next-Read]
```

---

## §5 · Tier Boundary Definitions

```
Beginner (zero → first Skill):
  - Has never built a Skill
  - Has methodology / SOP / prompts but no architectural form
  - End state: one A2-minimal Skill that loads and triggers correctly

Intermediate (first Skill → polished):
  - Has produced at least one A2 Skill
  - Wants to add audit / register / L1 court layers
  - End state: production-grade Skill scoring SQS ≥ 80

Expert (polished → cross-domain):
  - Has shipped audited Skills
  - Wants to chain Skills / handle cross-domain mechanisms / build multi-mode systems
  - End state: A3 Skills with mechanisms/ and full M1-M8b coverage
```

Don't blur tier boundaries — a user in the wrong tier wastes time on irrelevant material.

---

## §6 · Forward Pointers (the playbook navigation web)

Each playbook should point forward (and sideways) without dragging the user:

```markdown
Forward (graduation):
  beginner-guide.md ends with → "Ready for register + audit? → intermediate-guide.md"
  intermediate-guide.md ends with → "Ready for cross-domain? → expert-guide.md"

Sideways (when stuck):
  Mid-guide: "Need a quick reference for X? → tools/quick-start-card.md"
  Mid-guide: "Need an example? → examples/case-XX-{matching scenario}"

Backward (avoid):
  Don't link back to earlier tiers from mid-tier — users have already passed.
```

---

## §7 · The "Why You'd Stay" Rule

Each step in a tiered guide must justify continuing:

```
Bad step header: "Step 4: Add register glossary"
Good step header: "Step 4: Add register glossary
                   (so your engine vocabulary stays consistent across files)"
```

The parenthetical answers "why am I doing this?" — preventing users from abandoning mid-guide.

---

## §8 · Length Guidelines

| Playbook type | Target lines |
|---------------|--------------|
| decide-or-not.md | 80-130 |
| beginner-guide.md | 120-200 |
| intermediate-guide.md | 150-220 |
| expert-guide.md | 180-260 |

Expert guides are longest because they cover more decision points; beginner guides should stay shorter to avoid overwhelm.

---

## §9 · Common Failures

| Failure | Fix |
|---------|-----|
| Beginner guide jumps to advanced concepts | Identify the tier-skip; relocate to intermediate / expert |
| Steps lack "why it matters" justification | Add per-step parenthetical per §7 |
| Playbook becomes a reference doc | Refocus on action sequences; move theory to references/ |
| Multiple tiers cover overlapping material (AP-42 P2) | Trim overlap; each tier owns distinct steps |
| No verification step | Add §M verification — users need confirmation they've arrived |

---

## §10 · Self-Check Before Handoff

```
☐ Tier boundary clearly stated at top
☐ Journey map at §3 (text or visual)
☐ Per-step pattern: action / why-it-matters / reference / common-mistake / time
☐ Forward graduation pointer at end
☐ Sideways tool/example pointers mid-guide
☐ Verification section before end
☐ Length within tier target
☐ 📍 Next-Read · 下一步 v2 footer (🧭 breadcrumb + 契约回执 + ≤4 trail; AP-59/62)
```

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/how-to-build-playbooks　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Building decide-or-not specifically | → reference `how-to-design-engine-count.md` §2 for AP-55 criteria |
| Tools file grew large — convert to playbook | → `compilers/how-to-build-tools.md` (boundary rules) |
| Need example artifact for playbook step | → `compilers/how-to-build-examples.md` |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

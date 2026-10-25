# How to Build Mechanisms · Cross-Domain Mechanism Compilation Spec

> **Role**: Recipe for compiling files in `mechanisms/` — the **cross-domain bridge** layer. Mechanisms handle interactions with external platforms, third-party services, or domain-specific protocols that the Skill itself doesn't own.
>
> **Read order**: On-demand · loaded only when E03 determines external integration is needed.

---

## §1 · What is a Mechanism?

```
A mechanism is a bounded protocol for handling EXTERNAL interaction:

  ✓ Task-website resolver (TWR)        — verifying external platform identity
  ✓ External API contracts             — calling third-party services
  ✓ Platform-specific schema mediators — translating between standards
  ✓ Authentication / credential flows  — handling external auth
  ✓ Webhook receivers                  — receiving external events

  ✗ Internal pipeline stages           → engines/
  ✗ Internal shared rules              → shared/
  ✗ User-facing onboarding             → tools/
```

The distinguishing question: **does this code/protocol cross the Skill's boundary?** If yes — mechanisms/. If no — engines/ or shared/.

---

## §2 · The Mechanism Architecture · 1 + N

Mechanisms follow a **1 main entry + N submodule** structure:

```
mechanisms/
├── {mechanism-name}.md           ← Main entry (Single Source of Truth for this mechanism)
├── {mechanism-name}-{aspect-1}.md   ← Submodule (one aspect of the mechanism)
├── {mechanism-name}-{aspect-2}.md   ← Submodule
└── {mechanism-name}-{aspect-3}.md   ← Submodule
```

**Example** (skill-forge's TWR):
```
mechanisms/
├── task-website-resolver.md         ← Main entry
├── twr-three-paths.md               ← Submodule: 3 verification paths
├── twr-whitelist.md                  ← Submodule: trusted-domain whitelist
└── twr-dual-script.md                ← Submodule: dual-script verification protocol
```

Submodules are **loaded on demand** by the main entry. They are not loaded en masse.

---

## §3 · The Main Entry File Pattern

The main entry (`{mechanism-name}.md`) MUST include:

```markdown
# {Mechanism Name} · {Function} Mechanism

> Role + when invoked

## §1 · The Boundary
[What external entity does this mechanism interact with?]
[What's the trust model?]

## §2 · The Iron-Rule Constraint
[Critical rule that mechanism MUST enforce — usually safety-related]
[For TWR: "NEVER fabricate site names, domains, or URLs"]

## §3 · The N Submodule Index
[Quick-reference: which submodule for which aspect]

## §4 · The Invocation Protocol
[Step-by-step: when to invoke this mechanism, in what order, what to expect]

## §5 · Failure Modes
[External-system failures + internal-mechanism failures]

## §6 · Anti-Pattern Bindings
[Usually includes AP-TWR-01 or domain-specific APs]

[Version + License + Next-Read with pointers to submodules]
```

---

## §4 · The Submodule File Pattern

Each submodule covers **one specific aspect** of the mechanism:

```markdown
# {Mechanism-Aspect}

> Role: This is a submodule of {Main Entry}.
> Invoked when: [specific condition]

## §1 · What This Submodule Owns
[Single responsibility statement]

## §2 · The Protocol
[Detailed steps for this aspect]

## §3 · Edge Cases / Failure Recovery
[What to do when the protocol's preconditions fail]

[Version + License + Next-Read back to main entry]
```

Submodules:
- Are NEVER cross-referenced directly by master SKILL.md
- Are ALWAYS referenced via main entry
- Never carry the iron-rule constraint themselves (lives in main entry)

---

## §5 · The Iron-Rule Pattern

Mechanisms typically carry **safety-critical iron rules** because they cross boundaries.

Pattern:
```markdown
## §2 · The Iron-Rule Constraint

\`\`\`
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   {Mechanism Name} IRON RULE (immutable):

   {Specific rule, e.g., "NEVER fabricate external identifiers"}

   Any violation = AP-{XX} P0 Blocker.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
\`\`\`

[Why this rule exists]
[How it's enforced]
[Override clauses (if any)]
```

The iron rule must be **enforceable in code**, not just stated. TWR enforces "never fabricate" via the dual-script verification (one script generates candidates, another verifies them against a whitelist).

---

## §6 · Mechanism vs Engine — When Each Wins

```
Engine wins when:
  - The work happens INSIDE the Skill
  - Inputs and outputs stay within the Skill's content world
  - No external truth claims required

Mechanism wins when:
  - The work involves EXTERNAL truth (a real URL, a real service, a real platform)
  - The Skill must verify its claims against an external source
  - Wrong information would mislead the user about the real world
```

A Skill with **no external truth dependencies** doesn't need mechanisms/ at all. This is common — many Skills produce content that lives entirely in the user's domain. AP-55 dual-criteria C3 ("no cross-domain") downgrades these toward 5-7 engines.

---

## §7 · Length Guidelines

| File | Target lines |
|------|--------------|
| Main entry | 100-150 |
| Each submodule | 60-120 |
| Total mechanism (entry + submodules) | 300-500 |

If a single mechanism exceeds 500 lines total → consider splitting into two distinct mechanisms.

---

## §8 · Common Failures

| Failure | AP | Fix |
|---------|----|----|
| Mechanism main entry loaded without invoking submodules | (waste) | Use main entry's §3 submodule index — only load what's needed |
| Submodule writes the iron rule (instead of main entry) | (authority drift) | Move iron rule to main entry; submodule references it |
| Mechanism fabricates external claims | **AP-TWR-01 (P0)** | Mandatory verification protocol; refuse to proceed without verified source |
| Mechanism conflates external truth with internal opinion | (severe credibility risk) | Clearly label: "verified externally" vs "produced internally" |

---

## §9 · Self-Check Before Handoff

```
☐ 1 main entry file present
☐ ≥ 1 submodule file (mechanisms without submodules — reconsider if it's really a mechanism)
☐ Main entry's §3 indexes all submodules
☐ Iron rule present and enforceable
☐ Verification protocol clear (for external-truth mechanisms)
☐ AP bindings declared
☐ Total mechanism size 300-500 lines
☐ 📍 Next-Read · 下一步 v2 footer (🧭 breadcrumb + 契约回执 + ≤4 trail; AP-59/62)s route submodule → main entry; main entry → master
```

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/how-to-build-mechanisms　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Building TWR or similar verifier | → `mechanisms/task-website-resolver.md` (reference example) |
| Skill has no external dependencies | → Skip mechanisms/; revisit `compilers/how-to-design-engine-count.md` (C3 vote) |
| Worried about fabrication | → `shared/anti-patterns.md` (AP-TWR-01 and analogs) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

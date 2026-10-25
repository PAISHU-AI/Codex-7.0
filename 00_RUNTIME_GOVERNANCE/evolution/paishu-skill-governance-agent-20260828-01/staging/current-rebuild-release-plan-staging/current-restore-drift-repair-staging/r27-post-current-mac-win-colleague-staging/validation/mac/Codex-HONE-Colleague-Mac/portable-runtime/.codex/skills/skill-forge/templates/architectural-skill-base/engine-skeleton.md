# Engine Skeleton · Single-Engine Template

> Copy to `<YOUR-SKILL>/engines/eXX-<name>.md`. Replace all `<UPPERCASE-HYPHENATED>` markers.
> Verify against [`../../compilers/how-to-build-engines.md`](../../compilers/how-to-build-engines.md) §2 (8 required sections).

---

## The Skeleton (copy below this line)

```markdown
# E<XX> · <Capitalized-Name> — <Function> Engine

> **Role**: <ONE-TO-THREE-SENTENCE-ROLE-STATEMENT-IN-ACTIVE-VOICE>.
> Where <COMPARISON-TO-OTHER-ENGINES>, this engine is <DISTINGUISHING-FUNCTION>.
>
> **Read order**: On-demand · loaded in <M1-M3-M4-etc> <STAGE-DESCRIPTION>.
>
> **Stage-Engine Mapping**: Implements PASTED Stage <X> (<Stage-Name>) — optional.

---

## §1 · Engine Position

\`\`\`
[<PREVIOUS-ENGINE>] → E<XX> <Name> → [<NEXT-ENGINE>]

Position: <SPECIFIC-POSITION-IN-PIPELINE>
<WHY-THIS-POSITION-MATTERS>
\`\`\`

<ONE-PARAGRAPH-EXPLANATION-OF-POSITION-SIGNIFICANCE>

---

## §2 · Core Responsibilities

| # | Responsibility |
|---|---------------|
| 1 | <RESPONSIBILITY-1-SHORT-VERB-PHRASE> |
| 2 | <RESPONSIBILITY-2> |
| 3 | <RESPONSIBILITY-3> |
| ... (2-5 total) ... | ... |

---

## §3 · Input / Output Contract

\`\`\`yaml
# Input from upstream engine (E<X-1>)
input:
  <field-1>: <type> | <description>
  <field-2>: <type> | <description>

# Output to downstream engine (E<X+1>)
output:
  <field-1>: <type> | <description>
  <field-2>: <type> | <description>

# Side-effects (if any)
side_effects:
  - "<files-written-or-state-changed-or-none>"
\`\`\`

> **Permitted simplification**: For engines with a single clear handoff payload, this section MAY be merged into §7 Handoff (one yaml block serves as both the contract and the payload schema). This is the pattern used by E02-E09 in skill-forge itself. Don't merge if input and output schemas differ substantially.

---

## §4 · Detailed Methodology

<MAIN-METHODOLOGY-PATTERN-HERE>

Pick the pattern matching your engine type:

- **Production engines (E01, E03)**: Step-by-step protocol with explicit ordering
- **Decision engines (E02)**: Decision trees / criteria matrices
- **Audit engines (E04, E05)**: Check lists + scan procedures
- **Strategic engines (E10)**: Question templates + judgment frameworks
- **Repair engines (E06)**: Patch generation + safety protocols
- **Test engines (E07)**: Test taxonomies + execution sequences
- **Optimization engines (E08)**: Tradeoff frameworks + metric definitions
- **Style engines (E09)**: Classification rubrics + density thresholds

### Sub-section 4.1 · <STAGE-OR-PROTOCOL-NAME>

<DETAILED-STEPS-OR-RULES>

### Sub-section 4.2 · <STAGE-OR-PROTOCOL-NAME>

<DETAILED-STEPS-OR-RULES>

---

## §5 · Anti-Patterns Bound

| AP | Risk | Defense at this engine |
|----|------|------------------------|
| AP-<XX> (P0) | <WHAT-GOES-WRONG> | <HOW-THIS-ENGINE-PREVENTS-IT> |
| AP-<YY> (P1) | <WHAT-GOES-WRONG> | <HOW-THIS-ENGINE-PREVENTS-IT> |

[List both:]
- APs this engine DEFENDS AGAINST (catches here, not elsewhere)
- APs this engine itself CAN VIOLATE (with self-defense mechanism)

---

## §6 · Failure Modes & Recovery

| Mode | Trigger | Recovery |
|------|---------|----------|
| <FAILURE-MODE-1> | <WHEN-IT-FIRES> | <WHAT-TO-DO> |
| <FAILURE-MODE-2> | <WHEN-IT-FIRES> | <WHAT-TO-DO> |
| <FAILURE-MODE-3> | <WHEN-IT-FIRES> | <WHAT-TO-DO> |

[At minimum 3 modes. Document recovery action, not just the failure.]

---

## §7 · Handoff

After E<XX> completes, the payload handed to E<X+1>:

\`\`\`yaml
e<XX>_handoff_payload:
  <field-from-output-contract>: <example-value>
  <field-from-output-contract>: <example-value>
  ...
  trace:
    e<XX>_started_at: <ISO-8601>
    e<XX>_completed_at: <ISO-8601>
    decisions_made: [<list-of-key-decisions>]
\`\`\`

---

**Version**: v0.1 · <EDITION> · <YYYY-MM>
**Author**: <YOUR-NAME-OR-<UserName>> | **License**: <LICENSE-REFERENCE>

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：<MODE> · 第 <N> 跳 · engines/e<XX>-<name>　|　回主控校准 → SKILL.md
> 契约回执：<本引擎产出一句话> → <下一引擎要接的一句话>

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 继续流水线 | → `engines/e<X+1>-<next-name>.md` |
| AP-XX deep | → `shared/anti-patterns.md` |
| <CONTEXTUAL-SCENARIO> | → `<RELEVANT-FILE>` |
| 走了 ≥<K> 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |
```

---

---

## Audit Engine Exception

The 6-section template above applies to **production engines** — engines that consume an upstream payload and emit a downstream payload along a pipeline (E01-E09 in skill-forge).

**Audit engines** (e.g., E10 Strategic Court, or any engine whose role is verdict-rendering rather than transformation) follow a different structure because they have:

- No upstream payload to consume (the input is the COMPLETED Skill being audited)
- No downstream payload to emit (the output is the verdict + action items, not a payload for the next engine)
- No "Failure Modes / Recovery" in the production sense (instead: misverdict modes, with re-audit protocol)

### Permitted audit-engine structure

```markdown
## §1 · Iron Rule(s) and Authority
## §2 · The Audit Method (seats / dimensions / criteria)
## §3 · The Decision System (cards / verdicts / overrides)
## §4 · Self-Checks (defenses against the engine's own failure modes)
## §5 · Templates and Examples
## §6 · Report Schema
## §7 · Honest-Output Rules (e.g., AP-53 yellow-card quota)
## §8 · When Bypassable
## §9 · Recursive Application (if any)
```

Skip Position / Responsibilities / Handoff if they don't apply. Replace I/O Contract with **Verdict Schema** if appropriate.

### When to use which

```
Engine produces content / data / artifacts          → use the 6-section template above
Engine renders verdicts on others' content          → use the audit-engine structure
Engine is hybrid (both produces AND audits)         → use 6-section primary + add §"Verdict Schema"
                                                       (rare; E05 CT-Scanner is the only example)
```

Both structures share the standard header (Role / Read order / Stage-Engine Mapping) and footer (Version / 📍 Next-Read Recommendations). The differences are in the middle.

### Audit-engine reference example

`engines/e10-strategic-court.md` is the canonical audit engine. Read its §1-§9 structure as a model.

---

## Length and Density Targets

| Engine complexity | Target line count |
|-------------------|-------------------|
| Simple (single-stage, narrow domain) | 100-130 lines |
| Standard (multi-stage, single-domain) | 150-200 lines |
| Complex (multi-stage, cross-domain or strategic) | 200-250 lines |
| Critical (e.g., E10 Strategic Court) | up to 280 lines |

Density check: lines ÷ sections. If > 30 lines/section average → consider splitting. If < 8 → engine may be anemic (AP-16 risk).

---

## Filling Instructions

1. **§Role**: ≤ 100 words. Active voice. Answer "why does this engine exist?"
2. **§Engine Position**: ASCII diagram non-negotiable. Position must be specific (not "somewhere in the pipeline")
3. **§Detailed Methodology**: 30-60% of total file length. Pick ONE pattern matching engine type
4. **§Anti-Patterns Bound**: include both "defends against" and "can violate" categories
5. **§Failure Modes**: minimum 3 modes; each with recovery action

---

## Verification Checklist

- [ ] All 8 required sections present
- [ ] §Role ≤ 100 words
- [ ] §Engine Position ASCII diagram present
- [ ] §Input/Output Contract uses YAML structure
- [ ] §Failure Modes lists ≥ 3 modes
- [ ] §Handoff payload schema present
- [ ] Line count within target range for engine complexity
- [ ] 📍 Next-Read · 下一步 v2 footer: 🧭 breadcrumb + 契约回执 + ≤4 trail (`references/next-read-protocol.md`)
- [ ] No `<PLACEHOLDER>` markers remain

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：模板层 · 引擎骨架 · templates/architectural-skill-base/engine-skeleton　|　回主控校准 → SKILL.md
> 契约回执：已套引擎骨架(含 v2 footer) → 下一步套共享骨架 / 对照引擎规范

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 要套共享资源骨架 | → [`./shared-skeleton.md`](./shared-skeleton.md) |
| 对照完整引擎规范 | → [`../../compilers/how-to-build-engines.md`](../../compilers/how-to-build-engines.md) |
| footer / 链式自导航标准 | → [`../../references/next-read-protocol.md`](../../references/next-read-protocol.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

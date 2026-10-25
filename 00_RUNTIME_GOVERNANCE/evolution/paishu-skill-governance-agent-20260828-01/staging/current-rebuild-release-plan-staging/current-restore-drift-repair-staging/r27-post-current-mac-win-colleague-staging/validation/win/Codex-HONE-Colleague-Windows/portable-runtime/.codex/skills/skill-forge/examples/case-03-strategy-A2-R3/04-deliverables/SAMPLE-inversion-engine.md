# 04 · Deliverables · Sample Inversion Engine

> Representative artifact: e04-inversion-check.md from the ADR Skill.
> Shows what the load-bearing engine looks like for Strategy paradigm.

---

```markdown
# E04 · Inversion Check — The Munger Engine

> **Role**: For each option enumerated by E02, surface ≥3 inversion
> scenarios. Halt if inversion is shallow. THE distinguishing engine
> for Strategy-paradigm ADRs.
>
> **Read order**: Always loaded; runs after E02 (options) and before
> E03 (tradeoff scoring).
>
> **Stage-Engine Mapping**: PASTED Stage 4 (Quality Audit) sub-role.

---

## §1 · Engine Position

```
[E02 Generate Options] → E04 Inversion Check → [E03 Score Tradeoffs]

Position: Between option enumeration and tradeoff scoring.
Why this position: Tradeoff scoring assumes you understand failure
                   modes. Inversion check makes failure modes explicit.
```

---

## §2 · Core Responsibilities

1. Per option, surface ≥3 destruction scenarios (1-year horizon)
2. Per option, surface ≥2 dependency-break scenarios
3. Per option, surface 1 wrong-assumption scenario
4. Rank inversion severity (high/medium/low)
5. Halt if inversion is shallow ("might not scale" is NOT acceptable)

---

## §3 · Input / Output Contract

```yaml
input:
  options:
    - { id: "A", description: "..." }
    - { id: "B", description: "..." }
    - { id: "C", description: "..." }
  context:
    decision_type: "tech_choice | api_contract | data_model | process"
    time_horizon_years: 1
    team_state: { ... }

output:
  inversion_per_option:
    A:
      destruction_scenarios: [...]   # ≥3 required
      dependency_breaks: [...]        # ≥2 required
      assumption_traps: [...]         # 1 required
      max_severity: "high|medium|low"
    B: { ... }
    C: { ... }
  shallow_detected: bool
  halt_for_user: bool
```

---

## §4 · Detailed Methodology

### Sub-section 4.1 · Destruction Scenarios

For each option, ask:
- "If we adopt this and it goes BAD in 1 year, what did we miss?"
- "If a competitor exploited this choice, how?"
- "If team membership halves, does this still work?"

Each scenario must be SPECIFIC. Failure of specificity:

```
✗ "might not scale"           — vague, useless
✓ "if user count crosses 10K, the chosen DB's join performance
   degrades; we'd need to migrate to a sharded model in 6 months"
```

### Sub-section 4.2 · Shallow-Inversion Detection

E04 scans destruction scenarios for vague language markers:

```
Shallow markers (any one → halt):
  - "might"  without specific condition
  - "could"  without quantification
  - "potentially" + adjective with no metric
  - "scale" without dimension specified
  - "risk"  without scenario described
```

If detected → return user-prompt: "Inversion shallow for option X.
Help me deepen scenario Y with a specific failure path."

### Sub-section 4.3 · Assumption Traps

For each option, identify 1 underlying assumption that, if wrong,
invalidates the option:

```
Examples:
  - "Assumes team will retain current size"
  - "Assumes external API X remains stable"
  - "Assumes load profile stays under N req/sec"
```

These are the "what could destroy this BEFORE you even see it" risks.

---

## §5 · Anti-Patterns Bound

| AP | Risk | Defense |
|----|------|---------|
| AP-53 (P0) | Mutual praise; all-positive options | Force ≥3 inversions per option |
| AP-V1 (case) | Shallow inversion ("might not scale") | §4.2 shallow-marker detection |
| AP-13 (P0) | Recommendation without evidence | Inversion is evidence of consideration |

---

## §6 · Failure Modes & Recovery

| Mode | Trigger | Recovery |
|------|---------|----------|
| Inversion shallow | Vague-marker scan fires | Halt; prompt user to deepen |
| Only one severity tier | All low or all high | Halt; force re-evaluation |
| Option C is obviously throw-away | C = "do nothing" but reasoning is one-liner | Halt; demand C gets real consideration too |

---

## §7 · Handoff

```yaml
e04_handoff_payload:
  inversion_per_option: { ... }
  shallow_detected: false
  trace:
    e04_started_at: <ISO>
    e04_completed_at: <ISO>
    iterations: <N if user-prompt fired>
```

---

**Version**: v0.1 · 2026-05
**Author**: <user-team> | **License**: Internal
```

---

## Why This Sample Matters

E04 Inversion Check is what makes a Strategy Skill an ADR Skill rather
than a "decision documentation generator". The shallow-marker detection
in §4.2 is the engineering of Munger thinking — it makes inversion
quality machine-verifiable, not just aspirational.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-03-strategy-A2-R3/04-deliverables/SAMPLE-inversion-engine　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Full evaluation | → [`../05-evaluation.md`](../05-evaluation.md) |
| Retrospective | → [`../06-retrospective.md`](../06-retrospective.md) |
| Return to case | → [`../README.md`](../README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

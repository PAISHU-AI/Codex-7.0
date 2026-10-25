# Leadership Audit Report · L1 Strategic Court Template

> Standalone template for recording L1 Strategic Court (E10) output.
> Conforms to [`../schemas/l1-court-report.schema.md`](../schemas/l1-court-report.schema.md).

---

## §1 · When to Use This Template

After running E10 Strategic Court in M1 / M3 / M4 / M7. Fill the template with the actual court output; attach to the Skill's `QUALITY-AUDIT.md` and `examples/case-XX-*/05-evaluation.md`.

---

## §2 · Required Sections

1. Header metadata
2. Verdict Summary (card distribution + overall)
3. Per-Seat Reports (7 entries)
4. Honest Reservation Note
5. Action Items

---

## §3 · The Template (copy below this line)

```markdown
# L1 Strategic Court Report · <SKILL-NAME>

**Target Skill**: `<skill-name>` v<X.Y>
**Audit Date**: <YYYY-MM-DD>
**Mode Triggering Audit**: <M1 / M3 / M4 / M7>
**AP-56 Compliance**: <true | false>

---

## Verdict Summary

| Metric | Value |
|--------|-------|
| Green cards | <N> |
| Yellow cards | <N> |
| Red cards | <N> |
| Overall verdict | <Pass | Conditional Pass | Block> |
| D10 score | <0-10> / 10 |
| Override triggered (3+ red) | <yes | no> |

---

## Per-Seat Reports

### Seat 1 · Steve Jobs (Vision)

**Card**: <green | yellow | red>

**Questioning**:
- Q: <question-citing-specific-Skill-content>
  A: <E10-evaluation-of-that-question>
- Q: <question>
  A: <evaluation>

**Sharp critique** (if any): <Specific concern; null if green>

**Recommendation** (if yellow/red): <Action to address; null if green>

---

### Seat 2 · Jeff Bezos (Scale)

**Card**: <green | yellow | red>

**Questioning**:
- Q: <question>
  A: <evaluation>

**Sharp critique**: <...>

**Recommendation**: <...>

---

### Seat 3 · Charlie Munger (Inversion)

**Card**: <green | yellow | red>

**Questioning**:
- Q: What could make this Skill fail catastrophically?
  A: <evaluation>
- Q: What's the unconsidered downside?
  A: <evaluation>

**Sharp critique**: <...>

**Recommendation**: <...>

---

### Seat 4 · Linus Torvalds (Engineering)

**Card**: <green | yellow | red>

**Questioning**:
- Q: Is this Skill's structure honest, or is it ceremony?
  A: <evaluation>
- Q: Are there 3 sufficient when 7 are used?
  A: <evaluation>

**Sharp critique**: <...>

**Recommendation**: <...>

---

### Seat 5 · Naval Ravikant (First Principles)

**Card**: <green | yellow | red>

**Questioning**:
- Q: What's the first-principle commitment here?
  A: <evaluation>
- Q: Where's the leverage?
  A: <evaluation>

**Sharp critique**: <...>

**Recommendation**: <...>

---

### Seat 6 · Peter Drucker (Business)

**Card**: <green | yellow | red>

**Questioning**:
- Q: What is the real job this Skill is hired to do?
  A: <evaluation>
- Q: Who benefits — and who doesn't?
  A: <evaluation>

**Sharp critique**: <...>

**Recommendation**: <...>

---

### Seat 7 · Mobile Seat — <HOLDER-NAME>

**Holder**: <John Carmack | <domain-specific-expert>>
**Card**: <green | yellow | red>

**Questioning**:
- Q: <domain-specific-question>
  A: <evaluation>
- Q: Has this been tested OUTSIDE the lab?
  A: <evaluation>

**Sharp critique**: <...>

**Recommendation**: <...>

---

## Honest Reservation Note

[AP-53 defense: at least 1 yellow OR sharp critique MUST be preserved.
 If all-green on a non-trivial Skill → court must re-run with strict mode.]

<Specific reservation statement. E.g.:>
"Carmack seat yellow preserved (consistent with prior audit). Will move
to green only when cross-domain dogfood is performed. This is honest
reservation, not decoration."

---

## Action Items

| For | Severity | Detail |
|-----|----------|--------|
| <engine-or-module-path-1> | <blocking | should-fix | nice-to-have> | <action-detail> |
| <engine-or-module-path-2> | <severity> | <detail> |

---

## Compliance Trace

```yaml
audit_context:
  mode_triggering_audit: <M1 | M3 | M4 | M7>
  ap_56_compliance: <true | false>
  evidence:
    - phase_1_static_completed_before_phase_2: <true | false>
    - phase_2_live_completed_without_history: <true | false>
    - phase_3_verdict_committed_before_phase_4: <true | false>
    - phase_4_history_consulted_only_after_verdict: <true | false>
```

If any compliance evidence is `false` → this report is INVALID. Discard and re-run from Phase 1.
```

---

## §4 · Filling Instructions

1. **Card colors**: every seat MUST have a card (green / yellow / red)
2. **Questioning specificity**: each Q MUST cite specific Skill content (AP-52 defense — no generic questions)
3. **Honesty floor**: AT LEAST one yellow OR sharp critique across the 7 seats (AP-53 defense)
4. **Card-priority override**: if red ≥ 3, Overall verdict MUST be "Block" regardless of D10
5. **AP-56 compliance**: all four evidence items MUST be `true`; otherwise discard

---

## §5 · Example Filled Report

See `examples/case-06-l1-dogfood/05-evaluation.md` (Phase 7) for a complete filled instance using skill-forge as the target Skill.

---

## §6 · The Common Failure Modes

| Failure | What it looks like | AP fired |
|---------|---------------------|---------|
| All green | 7/7 green on a Skill of any non-trivial scope | AP-53 |
| Generic questions | "Is this good?" "Does this work?" without citing content | AP-52 |
| Mobile seat default | Carmack seat used for domain where domain-expert appropriate | AP-54 |
| History pre-read | Auditor opened quality-audit-archive before committing verdict | AP-56 |

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：模板层 · templates/leadership-audit-report　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| E10 court methodology | → [`../engines/e10-strategic-court.md`](../engines/e10-strategic-court.md) |
| L1 schema (formal) | → [`../schemas/l1-court-report.schema.md`](../schemas/l1-court-report.schema.md) |
| Example filled report | → `examples/case-06-l1-dogfood/05-evaluation.md` (Phase 7) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

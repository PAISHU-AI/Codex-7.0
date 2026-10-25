# Schema · l1-court-report

> **Purpose**: Defines the structured shape of L1 Strategic Court audit reports.
> **Consumers**: E10 Strategic-Court (emits), `templates/leadership-audit-report.md` (renders), SQS D10 (derives from this).
> **Authoritative source**: this file.
> **Schema version**: 1.0

---

## §1 · Schema Definition

```yaml
l1_court_report:
  # === Metadata ===
  target_skill:
    name:       string
    version:    string
    audit_date: ISO 8601 date

  audit_context:
    mode_triggering_audit: "M1" | "M3" | "M4" | "M7"
    ap_56_compliance: bool                 # Confirms history not pre-read

  # === Verdict Summary ===
  verdict_summary:
    card_distribution:
      green:   int 0-7
      yellow:  int 0-7
      red:     int 0-7
    overall: "Pass" | "Conditional Pass" | "Block"
    d10_score: int 0-10
    override_triggered: bool               # true if 3+ red cards forced "Block"

  # === Per-Seat Reports (7 seats) ===
  per_seat:
    seat_1_jobs_vision:           { ...seat_block }
    seat_2_bezos_scale:           { ...seat_block }
    seat_3_munger_inversion:      { ...seat_block }
    seat_4_linus_engineering:     { ...seat_block }
    seat_5_naval_principle:       { ...seat_block }
    seat_6_drucker_business:      { ...seat_block }
    seat_7_mobile:                { ...seat_block, holder: "carmack" | "<domain-specific>" }

  # === Honest Reservation (AP-53 defense) ===
  honest_reservation_note: string          # ≥ 1 yellow card or sharp critique required

  # === Action Items ===
  action_items:
    - { for: "engine_or_module_path", severity: "blocking" | "should-fix" | "nice-to-have", detail: string }


# === Reusable seat_block structure ===
seat_block:
  card: "green" | "yellow" | "red"
  questioning:
    - question: string                     # MUST cite specific content from target Skill
      answer:   string                     # E10's evaluation of that question
  sharp_critique: string                   # Optional but recommended for honesty floor
  recommendation: string                   # If yellow/red, what to do
```

---

## §2 · The Card System

```
🟢 Green   = Seat is satisfied, no strategic concern
🟡 Yellow  = Concern raised but improvable, not blocking
🔴 Red     = Structural strategic failure

Three-red-card rule: 3+ red cards across seats → "Block" verdict, regardless of
technical SQS D1-D9 scores. "Card priority > score" is the dual iron rule.

Honesty floor (AP-53 defense):
  All-green outcome (zero yellow/red) on a non-trivial Skill = AP-53 mutual praise
  → court re-runs with strict mode
  → at least one yellow MUST be preserved unless Skill is genuinely trivial
```

---

## §3 · The Seven Seats

| Seat # | Holder | Mother Theme |
|--------|--------|--------------|
| 1 | Steve Jobs | Product clarity, user soul |
| 2 | Jeff Bezos | Long-term, customer obsession |
| 3 | Charlie Munger | Inversion, what could destroy this |
| 4 | Linus Torvalds | Engineering taste, simplicity |
| 5 | Naval Ravikant | First principles, leverage |
| 6 | Peter Drucker | What is the real business |
| 7 (Mobile) | John Carmack (default) | Cross-domain technical dogfooding |

The Mobile Seat may rotate (e.g., legal: Ginsburg; design: Ive) — the report MUST declare which holder is present at this seat.

---

## §4 · Compliance Tracing (AP-56)

The report MUST include AP-56 compliance trace:

```yaml
audit_context:
  ap_56_compliance: true
  evidence:
    - phase_1_static_completed_before_phase_2: true
    - phase_2_live_completed_without_history: true
    - phase_3_verdict_committed_before_phase_4: true
    - phase_4_history_consulted_only_after_verdict: true
```

If `ap_56_compliance: false` → the report is invalid. Discard and re-run from Phase 1.

---

## §5 · Examples

### Valid Example · Conditional Pass

```yaml
l1_court_report:
  target_skill: { name: skill-forge, version: "v1.0", audit_date: "2026-05-17" }
  audit_context: { mode_triggering_audit: "M1", ap_56_compliance: true }
  verdict_summary:
    card_distribution: { green: 6, yellow: 1, red: 0 }
    overall: "Conditional Pass"
    d10_score: 9
    override_triggered: false

  per_seat:
    seat_1_jobs_vision:
      card: green
      questioning:
        - question: "Would the target user open this twice or only once?"
          answer: "Yes — Prompt holders / SOP holders / Methodology holders all return"
      sharp_critique: null
      recommendation: null

    # ... seats 2-6 all green ...

    seat_7_mobile:
      card: yellow
      holder: carmack
      questioning:
        - question: "Has this been tested OUTSIDE the lab?"
          answer: "Not yet. Genesis Edition is dogfooded only on itself; no cross-domain Skill produced yet."
      sharp_critique: "Reserving yellow until cross-domain dogfooding occurs"
      recommendation: "Produce a non-self Skill in a genuinely different domain (e.g., legal, medical, design) to validate"

  honest_reservation_note: |
    Carmack yellow preserved (consistent with lineage's audit history). Will become
    green only when cross-domain dogfooding is performed. This is honest reservation,
    not decoration.

  action_items:
    - { for: "examples/case-06-l1-dogfood", severity: "should-fix", detail: "Add cross-domain Skill production case" }
```

### Invalid Example

```yaml
l1_court_report:
  verdict_summary:
    card_distribution: { green: 7, yellow: 0, red: 0 }   # FAILS: AP-53 mutual praise
    overall: "Pass"

  per_seat:
    seat_1_jobs_vision:
      card: green
      questioning:
        - question: "Is this good?"                       # FAILS: not citing specific content (AP-52)
          answer: "Yes."
      sharp_critique: null
    # ... all seats identical ...

  honest_reservation_note: "Everything's perfect."        # FAILS: AP-53; need honest yellow
```

---

## §6 · Validation Rules

- All 7 seats MUST be present
- Each seat MUST have a card (green/yellow/red)
- Each seat MUST have ≥ 1 questioning entry
- Each questioning entry's `question` MUST cite specific content from the target Skill (AP-52 defense)
- If `card_distribution.yellow + red = 0` → AP-53 violation; report invalid
- If `card_distribution.red ≥ 3` → `verdict_summary.overall` MUST be "Block"
- `ap_56_compliance` MUST be true; if false → report invalid

---

## §7 · Schema Versioning

| Version | Date | Change |
|---------|------|--------|
| 1.0 | 2026-05 | Initial Genesis Edition schema |

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：协议层 · schemas/l1-court-report.schema　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Building an L1 court report | → `templates/leadership-audit-report.md` (Phase 6) |
| Need E10 court methodology | → [`../engines/e10-strategic-court.md`](../engines/e10-strategic-court.md) |
| SQS D10 computation | → [`sqs-output.schema.md`](./sqs-output.schema.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

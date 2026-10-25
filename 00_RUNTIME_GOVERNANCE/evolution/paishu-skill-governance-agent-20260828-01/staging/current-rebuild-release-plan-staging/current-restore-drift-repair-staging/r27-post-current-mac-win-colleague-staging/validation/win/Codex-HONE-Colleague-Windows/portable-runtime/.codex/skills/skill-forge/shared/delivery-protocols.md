# Delivery Protocols · Three-Tier Output Routing

> **Role**: Defines the three delivery tiers (Lite / Standard / Pro) and their routing logic. Invoked by E04 during Stage 1 (tier determination).
>
> **Read order**: On-demand · loaded during E04 delivery routing.

---

## §1 · Why Three Tiers

Not every Skill production deserves the full audit pipeline. Three tiers calibrate effort to context:

```
Lite     → Quick demonstration / MVP / time-pressured
Standard → Normal production (most common)
Pro      → Production-grade, full audit + L1 court + cross-domain dogfood
```

A single tier-less protocol either over-invests in quick demos OR under-invests in production-grade work. Tiering preserves both speed and quality at the appropriate moments.

---

## §2 · Tier Definitions

### Lite Tier

```
WHEN:
  - Information sufficiency 50-69% AND user accepts MVP mode
  - User explicitly requests Lite ("quick draft", "rough version")
  - Time pressure documented (SC-01 pressure scenario)

DELIVERS:
  - SKILL.md (master, full spec)
  - Required tier files (5 files: knowledge-map, state-engineering, anti-patterns, COMPILER-INDEX, e10-strategic-court)
  - 3-5 engine files
  - Basic packaging (ZIP + .skill verified)

SKIPS:
  - shared/audit-checklist comprehensive run
  - examples/ deep cases
  - workflows/ Mermaid diagrams
  - playbooks/ tiered guides

L1 COURT: Optional. If skipped, document reason.
QUALITY GATE: E04 Gates 1, 2, 4 (skip Gate 3 deep-format review)
SQS THRESHOLD: ≥ 70 acceptable for Lite (vs 81 for Standard)

DELIVERY ASSUMPTION DOC: REQUIRED. User must see what was skipped and why.
```

### Standard Tier (Default)

```
WHEN:
  - Information sufficiency ≥ 70%
  - No special pressure or Pro-grade signaling
  - This is the default unless user requests otherwise

DELIVERS:
  - SKILL.md (master)
  - Required tier files
  - All engine files
  - shared/ + references/ + compilers/
  - templates/ (paradigm-appropriate)
  - tools/ (5 standard)
  - playbooks/ (3 tiered)
  - scripts/ (3 standard)
  - 2-3 examples/ cases
  - Full packaging (ZIP + .skill + L1/L2/L3 defense)

INCLUDES:
  - All 12 Final Check items
  - L1 Strategic Court (7 seats)
  - SQS scoring (D1-D10)
  - Promise-implementation reconciliation
  - External dogfooding diff vs Anthropic Spec

QUALITY GATE: All 4 E04 Gates
SQS THRESHOLD: ≥ 81 (Pass) for ship
```

### Pro Tier

```
WHEN:
  - User explicitly requests Pro ("production-grade", "audit-ready")
  - High-stakes context (regulated industry, client-facing artifact)
  - User-declared expert audience

DELIVERS:
  - Everything in Standard tier, PLUS:
  - 6 deep examples (all 4 paradigms + edge cases + dogfood)
  - Full workflows/ diagram set
  - mechanisms/ if cross-domain
  - evals/ dev-time assets (dev-side; excluded from .skill)
  - QUALITY-AUDIT.md with full L1 court transcript
  - CHANGELOG.md with meta-lessons + tech debt
  - Cross-domain dogfood evidence (Carmack-seat green)

INCLUDES:
  - All 12 Final Check items + extended P1/P2 cleanup
  - L1 Strategic Court (full seven-seat with mobile seat domain-specific)
  - SQS scoring (D1-D10) with rubric-trace per dimension
  - Eval-set run with metrics report
  - Differential audit vs at least 2 reference Skills

QUALITY GATE: All 4 E04 Gates + E05 deep audit + E10 strict mode
SQS THRESHOLD: ≥ 91 (Excellent) for ship
```

---

## §3 · Tier Determination Decision Tree

```
User input received →
  Did user explicitly request a tier?
    ├─ "Lite" / "quick" / "MVP" → LITE
    ├─ "Pro" / "production-grade" / "audit-ready" → PRO
    └─ (nothing specified) → ↓

  Is information sufficiency ≥ 70%?
    ├─ NO → LITE (with sufficiency warning)
    └─ YES → ↓

  Is this a high-stakes context (regulated / client / public)?
    ├─ YES → PRO
    └─ NO → STANDARD
```

---

## §4 · Mid-Production Tier Shift

A tier MAY be shifted mid-production if context changes:

```
Lite → Standard:  user provides more info; sufficiency rises above 70%
Standard → Pro:   user identifies regulatory stakes mid-production
Standard → Lite:  user expresses urgency / time constraint mid-production
Pro → Standard:  user de-escalates (rare; usually budget concern)
```

Shifts MUST be:
- Acknowledged in writing to user
- Recorded in delivery log
- Reflected in final delivery assumption doc

---

## §5 · Delivery Assumption Document

EVERY Lite delivery REQUIRES a Delivery Assumption Document. Pattern:

```markdown
## Delivery Assumption · Lite Tier

This Skill was produced under Lite tier protocol. The following were
NOT performed:

- [ ] Comprehensive AP scan (P1 / P2 advisory tiers)
- [ ] L1 Strategic Court 7-seat audit
- [ ] examples/ case studies
- [ ] workflows/ visual diagrams
- [ ] playbooks/ tiered guides

To upgrade this Skill to Standard tier, run M2 Upgrade mode with full audit.

Information assumptions made:
  - {Specific assumption 1}
  - {Specific assumption 2}
  - ...

Trigger words synthesized (not user-confirmed):
  - {Trigger 1}
  - ...
```

Standard and Pro tiers do NOT require this document — full audit was performed.

---

## §6 · The Compliance Trace

Every delivery records:

```yaml
delivery_compliance:
  tier_assigned: "lite" | "standard" | "pro"
  tier_determination_path:
    user_explicit_request: bool
    sufficiency_score: int 0-100
    high_stakes_context: bool
  tier_shifted_mid_production: false | { from: tier, to: tier, reason: string }
  sqs_threshold_applied: 70 | 81 | 91
  l1_court_run: bool
  assumption_doc_attached: bool   # required for Lite
```

---

## §7 · The Three-Tier Mistake to Avoid

```
Anti-pattern: defaulting everything to "Pro" because more thorough = better.

Reality: Pro tier inflates Lite-suitable contexts:
  - Quick demos drown in audit ceremony
  - Time-pressured users abandon
  - Token budget exhausted before delivery
  - The Skill ships with bureaucratic overhead the user doesn't need

Match tier to context. Pro is for Pro contexts, not for showing effort.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：共享层 · shared/delivery-protocols　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need to verify packaging matches tier | → [`./packaging-protocol.md`](./packaging-protocol.md) |
| Lite-tier user wants to upgrade | → M2 Upgrade mode (see [`../SKILL.md`](../SKILL.md) routing) |
| Want examples per tier | → [`../examples/INDEX.md`](../examples/INDEX.md) (Phase 7) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

# Checklists Index

> Quality-gate checklists organized by phase.
> Master canonical list: see [`../shared/audit-checklist.md`](../shared/audit-checklist.md).

---

## §1 · Phase-to-Checklist Mapping

| Phase | Checklist | When to Run |
|-------|-----------|-------------|
| **Pre-production** | [`pre-production.md`](./pre-production.md) | BEFORE starting M1/M3 production |
| **Delivery final** | [`delivery-final-check.md`](./delivery-final-check.md) | BEFORE shipping any M1/M2/M3 output |
| **M4 audit** | [`m4-audit-checklist.md`](./m4-audit-checklist.md) | DURING M4 Diagnose (AP-56 order enforced) |
| **AP scan** | [`ap-scan-checklist.md`](./ap-scan-checklist.md) | Systematic anti-pattern review (any mode) |

---

## §2 · Selection Guide

```
Starting a new Skill?              → pre-production.md
About to ship a Skill?              → delivery-final-check.md
Diagnosing an existing Skill?       → m4-audit-checklist.md
Doing a full 61-AP review?          → ap-scan-checklist.md
```

---

## §3 · Authority Note

These checklists are **operational instantiations** of the canonical rules:

```
shared/audit-checklist.md   = CANONICAL (master 12-item list)
checklists/*.md             = OPERATIONAL (phase-specific subsets + sequencing)
SKILL.md §Quality Iron Rules = AUTHORITATIVE (single source of truth)
```

If a phase-specific checklist appears to contradict the master → the master wins (AP-01).

---

## §4 · Cross-Reference Map

| Checklist | Engines that invoke it | Scripts that automate parts |
|-----------|-----------------------|---------------------------|
| pre-production | E01, E02 | (none — semantic phase) |
| delivery-final-check | E04 Gates 1-4 | `scripts/self_audit.py`, `scripts/calculate_sqs_score.py` |
| m4-audit-checklist | E05 (CT-Scanner) | `scripts/self_audit.py`, `scripts/calculate_sqs_score.py` |
| ap-scan-checklist | E04, E05, E09 | `scripts/self_audit.py` (partial: AP-34/35/36/49) |

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：检查层 · checklists/INDEX　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Starting M1/M3 production | → [`pre-production.md`](./pre-production.md) |
| Ready to ship | → [`delivery-final-check.md`](./delivery-final-check.md) |
| Diagnosing existing Skill | → [`m4-audit-checklist.md`](./m4-audit-checklist.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

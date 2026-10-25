# Delivery Final Check Checklist

> Role: Quality gate BEFORE shipping any M1/M2/M3 output.
> When to run: After E03/E09 production, before E04 packaging.
> Authority: Subordinate to [`../shared/audit-checklist.md`](../shared/audit-checklist.md) + master [`../SKILL.md`](../SKILL.md) §Quality Iron Rules.

---

## §1 · Prerequisites

- All files produced (E03 done, E09 done)
- Ready to invoke E04 Gatekeeper
- L1 court (E10) ready to run if mode requires (M1/M3)

---

## §2 · The 12 Final Checks

### Check 1 · Required Tier Loading
- [ ] Required tier 5 files loaded by AI:
  - [ ] `references/knowledge-map.md`
  - [ ] `references/state-engineering-foundation.md`
  - [ ] `shared/anti-patterns.md`
  - [ ] `compilers/COMPILER-INDEX.md`
  - [ ] `engines/e10-strategic-court.md`

### Check 2 · P0 Blocker Scan (ZERO P0 must pass)
- [ ] AP-01 (master authority broken) — clear
- [ ] AP-05 (dangerous operation bare) — clear
- [ ] AP-07 (basic concept stacking) — clear
- [ ] AP-13 (architecture without evidence) — clear
- [ ] AP-17/18 (trigger overlap/missing) — clear
- [ ] AP-34 (format violation) — clear
- [ ] AP-35 (doc-implementation drift) — clear
- [ ] AP-36 (description > 1024 chars) — clear
- [ ] AP-44~48 (state failures) — clear
- [ ] AP-49 (register drift) — clear
- [ ] AP-50 (premature self-eval) — clear
- [ ] AP-51 (single-file mis-product) — clear
- [ ] AP-52/53/54 (L1 court degradation) — clear
- [ ] AP-55 (over-architecting) — clear
- [ ] AP-56 (history suppression) — clear
- [ ] AP-TWR-01 (fabricated site) — clear

> Full scan: see [`ap-scan-checklist.md`](./ap-scan-checklist.md)

### Check 3 · Zero-Compression
- [ ] Expert-exclusive knowledge from E01 inventory preserved 100% (no items dropped to save tokens)

### Check 4 · Skeleton-First Discipline
- [ ] All cross-references resolve (no broken links)
- [ ] Pass 1-5 protocol followed in E03

### Check 5 · Architecture-with-Evidence
- [ ] E02 selected paradigm from `shared/architecture-gallery.md`; selection recorded

### Check 6 · Copyright Signature
- [ ] Every file has <UserName> + license footer (or appropriate author for user Skills)
- [ ] Master `LICENSE` file present

### Check 7 · Field Validation (recommended)
- [ ] M1/M3: at least 1 round of E07 testing executed (or explicitly deferred with justification)

### Check 8 · Safety
- [ ] No malicious code / exploit scripts
- [ ] No misleading intent in content
- [ ] No dangerous bare operations

### Check 9 · Promise-Implementation Recheck
- [ ] `scripts/self_audit.py` reports zero unfulfilled promise words ("TODO", "to-add", "next-stage", etc.)

### Check 10 · External Dogfooding
- [ ] Differential against Anthropic Skills Spec 2026-04 documented (in QUALITY-AUDIT.md or equivalent)

### Check 11 · Anthropic Red Lines
- [ ] `name` ≤ 64 chars (lowercase alphanumeric + hyphens)
- [ ] `description` ≤ 1024 chars (target ≤ 1020)
- [ ] `SKILL.md` body ≤ 500 lines (target ≤ 400)
- [ ] Global Skills list budget compliance

### Check 12 · L1 Strategic Court (M1/M3/M4/M7 only)
- [ ] E10 Strategic Court convened
- [ ] Seven-seat questioning completed
- [ ] Card distribution recorded
- [ ] Honest reservation preserved (≥ 1 yellow card, AP-53 defense)
- [ ] **Card priority > score**: if 3+ red cards → BLOCK regardless of D1-D9 scores

---

## §3 · Failure Handling

| Check failed | Recovery action |
|--------------|-----------------|
| Check 1 (required tier) | Load missing file before proceeding |
| Check 2 (P0 scan) | Return to responsible engine (e.g., AP-55 → E02; AP-07 → E01) |
| Check 3 (compression) | Return to E03; restore dropped expert knowledge |
| Check 9 (promise-impl) | Find each "TODO" / promise word; either fulfill or remove |
| Check 11 (Anthropic limits) | Trim content to fit; AP-36 if description over |
| Check 12 (L1 3+ red cards) | M1/M3 strategic-tier rebuild required; consult [`../engines/e10-strategic-court.md`](../engines/e10-strategic-court.md) |

---

## §4 · Sign-Off Block

```
Checklist: delivery-final-check
Date: ____
Verifier: ____
Skill: ____ vX.Y
Checks passed: __ / 12
Failed checks: ____
L1 court verdict: __ green / __ yellow / __ red
SQS score: __ / 100
Verdict: SHIP / BLOCK / REBUILD
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：检查层 · checklists/delivery-final-check　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| All 12 checks passed — proceed to packaging | → [`../shared/packaging-protocol.md`](../shared/packaging-protocol.md) |
| Check 2 failed — full AP scan | → [`ap-scan-checklist.md`](./ap-scan-checklist.md) |
| Check 12 (L1 court) needs running | → [`../engines/e10-strategic-court.md`](../engines/e10-strategic-court.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

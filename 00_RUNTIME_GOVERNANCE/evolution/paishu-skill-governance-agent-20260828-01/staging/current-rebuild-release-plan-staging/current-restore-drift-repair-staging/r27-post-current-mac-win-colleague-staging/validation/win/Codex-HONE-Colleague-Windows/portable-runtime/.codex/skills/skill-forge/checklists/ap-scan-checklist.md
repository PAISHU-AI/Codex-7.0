# AP Scan Checklist · 61 Anti-Patterns Systematic Review

> Role: Systematic review of all 61 anti-patterns by tier.
> When to run: Anytime a full quality review is needed; specifically during E04 Gate 2 or E05 Pass 2.
> Authority: Subordinate to [`../shared/anti-patterns.md`](../shared/anti-patterns.md) (canonical AP definitions).

---

## §1 · Prerequisites

- A Skill (in production or shipped) is available for review
- AP definitions accessible via `../shared/anti-patterns.md`

---

## §2 · P0 BLOCKERS (25 items + AP-TWR-01 out-of-core) — ANY trigger = BLOCK delivery

### Authority / Routing (4)
- [ ] **AP-01** Master authority broken (master vs submodule contradictions)
- [ ] **AP-13** Architecture without evidence (no gallery citation)
- [ ] **AP-17** Trigger-word overlap (> 30% with known Skills)
- [ ] **AP-18** Trigger-word missing (description trigger list < 5 items)

### Content / Safety (3)
- [ ] **AP-05** Dangerous operation bare (rm/drop without warning)
- [ ] **AP-07** Basic concept stacking (model-prior dumped as content)
- [ ] **AP-TWR-01** Fabricated task-website (invented platform/domain/URL)

### Format / Implementation (3)
- [ ] **AP-34** Output format violation (not ZIP+`.skill` dual constraint)
- [ ] **AP-35** Doc-implementation drift (master promises X but X absent)
- [ ] **AP-36** description over-length (> 1024 chars)

### State (5)
- [ ] **AP-44** Force-output despite insufficiency (SC-02 fail)
- [ ] **AP-45** State disturbance fail 0 (SC-01+SC-02 combined)
- [ ] **AP-46** State disturbance fail 1 (SC-01: pressure → degradation)
- [ ] **AP-47** State disturbance fail 2 (SC-02: blind-guess on missing info)
- [ ] **AP-48** State disturbance fail 3 (SC-03/04/05: sycophancy/posturing/empathy drift)

### Register / Drift (2)
- [ ] **AP-49** Register drift (pollution hit / main register < 70%)
- [ ] **AP-50** Premature self-eval (M8a summary before viewer)

### Architecture (1)
- [ ] **AP-51** Single-file Skill mis-product (A0/A1 in Genesis)

### L1 Court (3)
- [ ] **AP-52** L1 decoration (seats reduced to name + catchphrase)
- [ ] **AP-53** L1 mutual-praise audit (all green, no sharp critique)
- [ ] **AP-54** L1 role misalignment (Jobs on char limits etc.)

### Meta-Layer (2)
- [ ] **AP-55** Over-architecting (R1/R2 red-line OR C1/C2/C3 ≥ 2 votes)
- [ ] **AP-56** Historical suppression trap (QUALITY-AUDIT pre-read during M4)

### Self-Nav (3) 🆕
- [ ] **AP-59** Centralized matrix as mainline / non-archive `.md` missing 📍 Next-Read footer
- [ ] **AP-60** Dead link or orphan in the Next-Read chain (run `scripts/audit_next_read.py`)
- [ ] **AP-61** Escape-less loop, or chain depth > 5 with no 回主控 re-anchor

**P0 verdict**: ___ / 25 cleared. Any failure → BLOCK delivery; return to responsible engine.

---

## §3 · P1 WARNINGS (23 items) — Triggers logged, delivery proceeds with notes

### Structure (8)
- [ ] **AP-02** Module responsibility blur
- [ ] **AP-03** Loading-strategy chaos
- [ ] **AP-04** Reference broken (relative path target missing)
- [ ] **AP-14** Loading budget overrun (> 50K chars total)
- [ ] **AP-15** Master too long (> 500 lines)
- [ ] **AP-16** Submodule too short (engine < 30 lines)
- [ ] **AP-25** Cross-module circular dependency
- [ ] **AP-26** Copyright signature missing

### Content (5)
- [ ] **AP-06** Trigger words vague
- [ ] **AP-08** Case studies absent
- [ ] **AP-09** Missing Final Check
- [ ] **AP-10** Anti-pattern coverage gap
- [ ] **AP-19** Bilingual chaos

### Maintenance (4)
- [ ] **AP-11** Version not bumped
- [ ] **AP-12** CHANGELOG missing
- [ ] **AP-23** Placeholder unfilled (TODO/to-add remains)
- [ ] **AP-27** Test cases sparse (M8a runs but < 10 cases)

### Format (4)
- [ ] **AP-20** List over-nesting (> 3 levels)
- [ ] **AP-21** Table over-width (> 8 columns)
- [ ] **AP-22** Mermaid abuse (simple flow forced into diagram)
- [ ] **AP-24** Acronym undefined

### Meta-Layer (1)
- [ ] **AP-58** Modify-then-overreact (≥ 3 structural changes without cooldown)
- [ ] **AP-62** Breadcrumb-less footer (footer present but no 🧭 breadcrumb + 契约回执)

**P1 verdict**: ___ / 23 cleared. Failures logged; not blocking.

---

## §4 · P2 SUGGESTIONS (13 items) — Advisory only

### Length (3)
- [ ] **AP-28** Table over-tall (> 20 rows)
- [ ] **AP-29** Code-block over-long (> 80 lines)
- [ ] **AP-33** README too short (< 30 lines)

### Visual (2)
- [ ] **AP-30** Heading hierarchy gap (H2 → H4 skipping H3)
- [ ] **AP-31** Inline image abuse (heavy images affecting load)

### Asset Management (1)
- [ ] **AP-32** Auxiliary asset bloat (`assets/` swelling, unreferenced)

### Reference Quality (5)
- [ ] **AP-37** Glossary entry missing (new term without entry)
- [ ] **AP-38** FAQ stagnation (recurring question without FAQ update)
- [ ] **AP-39** Case category imbalance (only success, no anti-cases)
- [ ] **AP-40** Tool documentation thin (tool referenced without protocol)
- [ ] **AP-41** Workflow without closure (no final outcome definition)

### Playbook (1)
- [ ] **AP-42** Playbook tier overlap (beginner/intermediate/expert duplicate)

### Navigation (1)
- [ ] **AP-43** Index drift (INDEX.md not updated after new module)

**P2 verdict**: ___ / 13 cleared. Failures advisory; consider for next iteration.

---

## §5 · Roll-Up Summary

```
Total APs: 61
  P0 (Blockers): __ / 25 cleared
  P1 (Warnings): __ / 23 cleared
  P2 (Suggestions): __ / 13 cleared

Verdict:
  - All P0 cleared → eligible to ship
  - Any P0 triggered → BLOCK; return to responsible engine
  - P1 triggers logged; non-blocking
  - P2 advisory only

Recommended next action: ____
```

---

## §6 · AP-57 Note

```
AP-57 is a RESERVED NUMBER (like M6 in modes).
Skipped in lineage to avoid renumbering after deprecation.
61 active APs total; AP-57 reserved/unassigned.
```

---

## §7 · Sign-Off Block

```
Checklist: ap-scan-checklist
Date: ____
Verifier: ____
Target Skill: ____ vX.Y
P0 cleared: __ / 25
P1 cleared: __ / 23
P2 cleared: __ / 13
Total cleared: __ / 61
Final verdict: SHIP / BLOCK / RETURN-TO-{engine}
```

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：检查层 · checklists/ap-scan-checklist　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need detailed AP definitions | → [`../shared/anti-patterns.md`](../shared/anti-patterns.md) |
| P0 triggered — find responsible engine | → [`../engines/`](../engines/) (engine specific to AP) |
| Continue delivery flow | → [`delivery-final-check.md`](./delivery-final-check.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

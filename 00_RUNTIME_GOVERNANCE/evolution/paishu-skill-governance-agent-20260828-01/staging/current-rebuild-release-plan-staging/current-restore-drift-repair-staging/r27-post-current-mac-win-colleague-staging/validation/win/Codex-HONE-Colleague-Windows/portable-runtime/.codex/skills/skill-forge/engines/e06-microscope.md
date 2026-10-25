# E06 · Microscope — Precision-Compilation Engine

> **Role**: Surgical instrument for targeted module fixes. Where E03 builds entire Skills and E05 diagnoses them, E06 performs **localized precision repair** — scalpel, not sledgehammer. Operates strictly on modules E05 has flagged, without touching the rest of the system.
>
> **Read order**: On-demand · primary engine in M7 Precision (after E05 + E10).
>
> **Stage-Engine Mapping**: Implements PASTED Stage 8 (Maintenance & Evolution).

---

## §1 · Engine Position

```
E05 (locate) → E10 (strategic verdict) → E06 Microscope (precision fix)

Position: After diagnosis and strategic court, E06 receives a SPECIFIC list of
modules to repair, along with the nature of each defect. It does NOT rediscover
problems — that's E05's job. E06 executes the fix.
```

E06's design philosophy: **"surgical scalpel, not architectural sledgehammer."** Touching modules outside the precision scope = AP-58 (pendulum overreaction) territory.

---

## §2 · Core Responsibilities

| # | Responsibility | Output artifact |
|---|---------------|-----------------|
| 1 | **Scoped precision fixes** | Repairs ONLY modules located by E05 + sanctioned by E10 |
| 2 | **Five-step precision protocol** | Per-defect upgrade blocks |
| 3 | **Defect classification** | Defect class assigned before any edit |
| 4 | **AP-58 cooldown enforcement** | Structural changes ≥ 3 → mandatory 24h cooldown |
| 5 | **Changelog-ready diffs** | Pre-written CHANGELOG entries per upgrade block |

---

## §3 · Input / Output Contract

**Input**: E05 diagnosis (modules-to-fix list + defect nature) + E10 strategic verdict (scope sanction).

**Output schema**: `e06_output` (upgrade blocks + cooldown status + cross-ref verification) — see §11 · Handoff Back to E04.

**Side-effects**: edits existing module files strictly within the sanctioned scope; out-of-scope edits = AP-58 territory.

---

## §4 · The Scalpel Discipline

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   THE LOCALITY RULE:

   1. Modify only the modules E05 + E10 flagged
   2. Do NOT refactor neighbors "while I'm here"
   3. Do NOT rewrite the whole file if only one section is flagged
   4. Cross-references in flagged modules: fix; cross-references in OTHER
      modules pointing to the flagged ones: notify but do not touch unless
      the link is broken
   5. If >3 structural changes accumulate during precision → AP-58 trigger
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Why this matters: M7 precision is invoked when the Skill is *mostly working*. The user wants a fix, not a rewrite. Rewrites belong in M3 Rebuild. Conflating M7 with M3 is the classic AP-58 trap.

---

## §5 · The Precision Upgrade Block

E06's primary output is a **Precision Upgrade Block** — a structured patch the user can apply with copy-paste minimal effort:

```yaml
precision_upgrade_block:
  target_skill: { name, version, target_module: "engines/eXX-foo.md" }
  defect_summary: "What E05 / E10 found wrong"
  patch_type: "section-edit | section-add | section-delete | metadata-fix"

  before:
    - location: "line N or section header"
      content: |
        [old content verbatim]

  after:
    - location: "same location"
      content: |
        [new content]

  cross_references_affected: [list]   # files that point TO this module
  cross_references_verified: true | false

  ap_58_change_count: N   # if N ≥ 3 → cooldown protocol triggers

  changelog_entry: |
    [Pre-written CHANGELOG.md entry for this fix]
```

The block must be **directly copy-pasteable** — the user shouldn't have to translate "fix this section" into actual edit operations.

---

## §6 · The Five-Step Precision Protocol

E06 executes in this order:

```
Step 1. Receive defect list (E05 diagnosis + E10 sharp critiques)
Step 2. For each defect, classify: structural / content / metadata / cross-ref
Step 3. Draft precision upgrade block per defect
Step 4. Count structural changes:
        - If < 3 → proceed to Step 5
        - If ≥ 3 → AP-58 cooldown protocol (see §8)
Step 5. Generate combined patch + updated CHANGELOG entry → ship
```

---

## §7 · Defect Classification

E06 sorts each defect into a class to pick the right surgical approach:

| Class | Example | E06 action |
|-------|---------|-----------|
| **Structural** | Module split needed / engine count change | Heavy patch; counts toward AP-58 threshold |
| **Content** | A section is wrong / incomplete / outdated | Section-edit patch |
| **Metadata** | frontmatter description over 1024 chars | Metadata-fix patch |
| **Cross-ref** | Broken link to renamed file | Cross-ref-only patch |

Cross-ref-only patches do NOT count toward AP-58 threshold (they're mechanical, not architectural).

---

## §8 · AP-58 Cooldown Protocol

When ≥ 3 structural changes accumulate, E06 enters mandatory cooldown:

```
1. STOP. Do not generate the patch yet.
2. List every structural change with a justification:
   "Why is this change necessary? What breaks if we DON'T make it?"
3. For each, run reverse-questioning:
   "What would we lose if this stayed as-is?"
4. 24h cooldown OR explicit user acknowledgment of urgency
5. After cooldown: re-confirm each change is still justified
6. Trim any change that doesn't pass re-confirmation
7. THEN generate the patch
```

This protocol exists because v2.6.1.1's external user challenge revealed AP-58: enthusiastic over-correction after finding any single issue. The cooldown breaks the pendulum momentum.

**Override clause**: If the user explicitly says "I'm sure, ship now," document the override in CHANGELOG with a "retro-review-flag" so a future audit can re-examine whether the overreaction stuck.

---

## §9 · Anti-Patterns Bound to E06

| AP | Risk | E06 defense |
|----|------|-------------|
| AP-58 (P1) | Precision drifts into rewrite | Step 4 change-count + cooldown protocol |
| AP-25 (P1) | New circular cross-references introduced | Cross-ref verification before ship |
| AP-12 (P1) | CHANGELOG not updated | Pre-written changelog_entry in upgrade block |
| AP-23 (P1) | "TODO" / placeholder left in patch | Content scan before ship |

---

## §10 · Failure Modes & Recovery

| Failure | Symptom | Recovery |
|---------|---------|----------|
| Precision became rewrite | Final patch touches modules not in E05 list | AP-58 violated; discard, restart with strict locality |
| Cross-ref breakage | Other files now point to non-existent sections | Step 5 cross-ref-verification missed; do a pass and patch broken links |
| Cooldown override abuse | User keeps overriding cooldown across multiple iterations | Pattern of overreaction; flag for E10 strategic review |
| Patch ungettable | User can't apply the patch cleanly | Patch format issue; regenerate with clearer before/after markers |

---

## §11 · Handoff Back to E04

E06's output goes to E04 Gatekeeper for final validation:

```yaml
e06_output:
  upgrade_blocks: [{ ...block 1 }, { ...block 2 }, ...]
  total_structural_changes: N
  cooldown_status: "not-triggered | passed | user-overridden"
  cross_ref_verification: passed | failed
  changelog_entries_ready: true
```

E04 runs Gate 3 (AP-58 pendulum check) on E06's output to double-confirm the precision didn't drift into a rebuild.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：引擎层 · engines/e06-microscope　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Precision complete — validate via Gatekeeper | → `engines/e04-gatekeeper.md` (Gate 3 specifically) |
| Need M7 workflow diagram | → `workflows/M7-precision-flow.md` |
| Worried about AP-58 cooldown | → `shared/anti-patterns.md` (AP-58 deep) |
| Return to master control | → `SKILL.md` |

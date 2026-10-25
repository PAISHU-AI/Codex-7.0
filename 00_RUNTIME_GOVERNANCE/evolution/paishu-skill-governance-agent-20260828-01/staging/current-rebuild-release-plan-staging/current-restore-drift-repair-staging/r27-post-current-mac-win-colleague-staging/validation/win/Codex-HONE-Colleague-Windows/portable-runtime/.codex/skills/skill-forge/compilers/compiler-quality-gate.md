# Compiler Quality Gate · Per-Module Post-Compile Verification

> **Role**: The module-level quality gate. Runs after every individual file or module is compiled by `how-to-build-*.md`. Catches defects at the source before they propagate. Where E04 Gatekeeper is the **Skill-level** gate (whole package), this is the **module-level** gate (per file).
>
> **Read order**: On-demand · invoked after every module compilation step in M1 / M2 / M3.

---

## §1 · Gate Position in the Pipeline

```
[Module compiled per how-to-build-*.md] → compiler-quality-gate → [Pass → next module]
                                                                 → [Fail → return to compiler]

Two-tier quality gating:
  Module level (this file)  → catches defects per-module
  Skill level (E04)          → catches defects across the whole package

If module gate passes but skill gate later fails → systemic issue (multiple modules
contributed to the defect). If module gate fails → localized issue (one module).
```

---

## §2 · The Seven Quality Checks

Run sequentially. Any failure halts the pipeline and returns to the responsible compiler.

### Check 1 · Module Output Exists and Is Non-Empty

```
☐ File created at the expected path
☐ File size > 0 bytes
☐ First line is not blank
☐ Frontmatter (if applicable) parses as valid YAML
```

**Failure recovery**: Re-invoke the compiler. If repeated → escalate as a compiler defect.

### Check 2 · Module Matches Its how-to-build Spec

```
☐ All required sections present (per the corresponding how-to-build-*.md)
☐ Section order matches spec
☐ Mandatory fields populated (no placeholders like "[TODO]" or "[fill in]")
☐ Optional sections either present or explicitly omitted with reason
```

**Failure recovery**: Identify missing/wrong sections; return to compiler for completion.

### Check 3 · Cross-References Resolve

```
☐ All relative paths in the module point to existing files
☐ All section anchors (e.g., "see §3.2") point to existing sections
☐ All AP-XX references match anti-patterns.md entries
☐ All engine references (E01-E10) match engines/*.md files
```

**Failure recovery**: Either fix the broken reference OR create the missing target. If target doesn't exist yet (skeleton-first stage), document the dependency for later resolution.

### Check 4 · Next-Read Footer Compliance

```
☐ Section "📍 Next-Read Recommendations · 下一步" present at file end (🧭 breadcrumb + 契约回执 + ≤4 trail)
☐ ≤ 4 entries in the table
☐ At least one entry points back to master control OR to logical next file
☐ All Next-Read targets exist (cross-reference check)
☐ No circular references (A→B and B→A)
```

**Failure recovery**: Add missing footer; trim if > 4 entries; fix circular by routing through master.

### Check 5 · Metadata Footer Compliance

```
☐ Version stamp present (matches the Skill's overall version)
☐ Author attribution present (<UserName> for skill-forge; user's choice for user Skills)
☐ License reference present
☐ Last-modified hint present (date or commit reference)
```

**Failure recovery**: Add missing metadata footer.

### Check 6 · Single-Responsibility Holds

```
Read the file's §Role declaration.
Then scan the content sections.
Does every section serve the declared role?

☐ No bonus topics outside declared role
☐ No "while I'm at it" content from other modules
☐ Headings reflect the actual content (no misleading section titles)
```

**Failure recovery**: Either trim out-of-scope sections OR split file into two if both responsibilities are real.

### Check 7 · Authority Hierarchy Holds

```
☐ Module does not contradict SKILL.md statements
☐ Module does not redefine concepts owned by SKILL.md
☐ Module references SKILL.md authority where appropriate ("per master routing")
☐ Module does not claim to be the source of truth (only SKILL.md is)
```

**Failure recovery**: Reword conflicting statements; defer to SKILL.md; or update SKILL.md if the module's view is correct and master is stale.

---

## §3 · The Pass/Fail Decision

```
Gate Pass:  All 7 checks ✅ → module proceeds to next stage
Gate Fail:  ≥ 1 check ❌    → module returns to responsible compiler with failure detail
```

There is no "partial pass" — gates are binary. A module with 6/7 checks passing is failed.

---

## §4 · Automation vs Manual Split

| Check | Automated? | Tool |
|-------|------------|------|
| Check 1 (existence) | YES | filesystem check |
| Check 2 (spec match) | PARTIAL | section-header regex; manual for content quality |
| Check 3 (cross-refs) | YES | `scripts/self_audit.py` |
| Check 4 (Next-Read) | PARTIAL | structure check automated; semantic appropriateness manual |
| Check 5 (metadata) | YES | regex check |
| Check 6 (responsibility) | MANUAL | requires semantic judgment |
| Check 7 (authority) | MANUAL | requires cross-file semantic comparison |

Automated checks run via `scripts/self_audit.py --module {path}`. Manual checks are E03's live responsibility during compilation.

---

## §5 · Common Failures by Module Type

| Module type | Most common failure |
|------------|---------------------|
| `SKILL.md` | Check 6 (responsibility creep) — master often accretes content over time |
| `engines/eXX-*.md` | Check 3 (cross-refs) — engines reference each other heavily |
| `compilers/how-to-*.md` | Check 7 (authority) — compilers sometimes claim spec authority that belongs to master |
| `shared/*.md` | Check 4 (Next-Read) — shared/ files often forgotten on the footer pass |
| `references/*.md` | Check 6 (responsibility) — references/ tends to become "things we didn't know where to put" |
| `templates/*` | Check 2 (spec match) — templates have strict structural specs |

---

## §6 · The Gate Report

After running all 7 checks, the gate produces a structured report:

```yaml
compiler_quality_gate_report:
  module: "path/to/module.md"
  compiler_invoked: "how-to-build-XXX.md"
  checks:
    check_1_existence:        passed
    check_2_spec_match:       passed
    check_3_cross_refs:       failed
    check_4_next_read:        passed
    check_5_metadata:         passed
    check_6_responsibility:   passed
    check_7_authority:        passed
  verdict: "FAIL"
  failed_checks: [check_3_cross_refs]
  failure_details:
    - check: check_3_cross_refs
      issue: "Reference to nonexistent file 'engines/e11-foo.md'"
      location: "line 47"
      recommended_fix: "Either create e11-foo.md or remove the reference"
  next_action: "Return to compilers/how-to-build-engines.md with failure_details"
```

---

## §7 · The Gate's Relationship to E04 Gatekeeper

```
Module level (compiler-quality-gate):
  Scope: ONE module/file at a time
  When: After each compilation step in E03
  Failure → return to compiler

Skill level (E04 Gatekeeper):
  Scope: ENTIRE Skill package
  When: Before delivery
  Failure → return to responsible engine
```

The compiler-quality-gate is **upstream** of E04 — it catches what E04 would otherwise have to catch at the end. Running it module-by-module saves the cost of late-stage rework.

A Skill that fails E04 despite passing every module's gate has a **systemic** issue (e.g., aggregate description-budget exceeded, even though each frontmatter individually was fine).

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/compiler-quality-gate　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Gate failed — return to the responsible compiler | → `compilers/COMPILER-INDEX.md` (find the right how-to-build) |
| Ready for Skill-level gate | → `engines/e04-gatekeeper.md` |
| Automating Check 1/3/5 | → `scripts/self_audit.py` |
| Return to master control | → `SKILL.md` |

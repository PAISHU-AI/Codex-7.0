# Compiler Index · Architectural Skill Compilation Routing

> **Role**: Required reading before any M1/M2/M3 production. This is the index for how to **compile each module type** of an architectural Skill.
>
> **Why a separate compilers/ directory**: A Skill is not just architecture — it must be **compilable**. Compilers/ tells the AI HOW to construct each module type so they fit the master control's routing protocol.

---

## §1 · Compiler File Map

| File | What it compiles | When to load |
|------|------------------|--------------|
| [`how-to-compile-SKILL-md.md`](./how-to-compile-SKILL-md.md) | The master control file | M1 / M3 (always) / M2 if main control changes |
| [`how-to-design-engine-count.md`](./how-to-design-engine-count.md) | Engine count decision (3 / 5 / 7 / 9 / 12+) | M1 / M3 right after E02 type selection |
| [`how-to-build-engines.md`](./how-to-build-engines.md) | Per-engine file (`engines/eXX-*.md`) | When producing engines/ |
| [`how-to-build-mechanisms.md`](./how-to-build-mechanisms.md) | TWR or other mechanism modules | When external platform interaction needed |
| [`how-to-build-shared.md`](./how-to-build-shared.md) | shared/ files (anti-patterns, gallery, packaging, etc.) | When producing shared/ |
| [`how-to-build-references.md`](./how-to-build-references.md) | references/ files (knowledge-map, glossary, FAQ, etc.) | When producing references/ |
| [`how-to-build-templates.md`](./how-to-build-templates.md) | templates/ subfolders + index | When producing templates/ |
| [`how-to-build-workflows.md`](./how-to-build-workflows.md) | workflows/ Mermaid diagrams | When producing workflows/ |
| [`how-to-build-tools.md`](./how-to-build-tools.md) | tools/ external helpers | When producing tools/ |
| [`how-to-build-playbooks.md`](./how-to-build-playbooks.md) | playbooks/ tiered guides | When producing playbooks/ |
| [`how-to-build-scripts.md`](./how-to-build-scripts.md) | scripts/ Python utilities | When producing scripts/ |
| [`how-to-build-checklists.md`](./how-to-build-checklists.md) | checklists/ quality gates 🆕 | When producing checklists/ |
| [`how-to-build-schemas.md`](./how-to-build-schemas.md) | schemas/ output protocols 🆕 | When producing schemas/ |
| [`how-to-build-examples.md`](./how-to-build-examples.md) | examples/ case studies | When producing examples/ |
| [`how-to-build-evals.md`](./how-to-build-evals.md) | evals/ dev-time assets | When producing evals/ |
| [`compiler-quality-gate.md`](./compiler-quality-gate.md) | Compilation quality check | Every module post-compile |

---

## §2 · Compilation Order (M1 Create canonical sequence)

```
Stage 1 · Intent          → E01 Stethoscope listens
Stage 2 · Type selection  → E02 Surveyor + how-to-design-engine-count
Stage 3 · Master control  → E03 Crystallizer + how-to-compile-SKILL-md
Stage 4 · Module specs    → E03 + how-to-build-* (per module needed)
Stage 5 · Routing         → E03 + E04 Gatekeeper
Stage 6 · Output schemas  → E09 Register + schemas/
Stage 7 · Quality control → E04 + E05 CT-Scanner + checklists/
Stage 8 · Maintenance     → E06 Microscope + E08 Calibrator
Stage 9 · Delivery        → E04 + E10 Strategic-Court → ZIP/.skill
```

**Rule**: Compilers/ are loaded **on demand at the corresponding stage**, never preloaded en masse.

---

## §3 · Universal Compilation Principles (apply to every file produced)

Every produced module file must satisfy:

1. **Single responsibility** — One module, one duty (AP-02 watches)
2. **Authority subordinate to master** — No submodule contradicts SKILL.md (AP-01 watches)
3. **Invocability declared** — Each file states: applicable scenario / input conditions / output deliverables / upstream-downstream relations / inapplicability boundary
4. **📍 Next-Read · 下一步 v2 footer mandatory** — every non-archive `.md` ends with the v2 footer (🧭 breadcrumb + 契约回执 + ≤4 task-oriented trail, last row = 回主控校准). Full standard → `references/next-read-protocol.md`. Missing footer / centralized matrix as mainline = **AP-59 (P0)**; dead link/orphan = **AP-60 (P0)**; loop/no re-anchor = **AP-61 (P0)**; no breadcrumb = **AP-62 (P1)**
5. **Ignition over matrix** — master carries a slim Ignition Table (mode → FIRST hop); the full mode→file matrix is demoted to `references/loading-router.md` (应急, on-demand). Never inline the long matrix in `SKILL.md`
6. **Author + license footer** — `<UserName>` + `Copyright © 2026 by <UserName>. All rights reserved.`
7. **Version stamp** — Every file declares its version aligned with the Skill's overall version
8. **Self-audit hook** — Bundle `scripts/audit_next_read.py` into the produced Skill; it verifies footer presence, breadcrumb, dead links, orphans, cycles, and chain depth

---

## §4 · Module-Type Compilation Triggers (which compiler to load)

| Module being produced | Load |
|-----------------------|------|
| `SKILL.md` | `how-to-compile-SKILL-md.md` |
| `engines/eXX-*.md` | `how-to-build-engines.md` |
| `mechanisms/*.md` | `how-to-build-mechanisms.md` |
| `shared/*.md` | `how-to-build-shared.md` |
| `references/*.md` | `how-to-build-references.md` |
| `templates/*/` | `how-to-build-templates.md` |
| `workflows/M*-flow.md` | `how-to-build-workflows.md` |
| `tools/*.md` | `how-to-build-tools.md` |
| `playbooks/*.md` | `how-to-build-playbooks.md` |
| `scripts/*.py` | `how-to-build-scripts.md` |
| `checklists/*.md` | `how-to-build-checklists.md` |
| `schemas/*.md` | `how-to-build-schemas.md` |
| `examples/case-XX/*` | `how-to-build-examples.md` |
| `evals/*` | `how-to-build-evals.md` |

---

## §5 · Compilation Quality Gate

After every compilation stage, run [`compiler-quality-gate.md`](./compiler-quality-gate.md) checks:

```
☐ Stage output exists and is non-empty
☐ Stage output matches the corresponding how-to-build-*.md spec
☐ Cross-references resolve (no broken links)
☐ Next-Read v2 footer present: 🧭 breadcrumb + 契约回执 + ≤4 trail (AP-59/AP-62)
☐ No dead links / orphans / loops; chain depth ≤ 5 — run `scripts/audit_next_read.py` (AP-60/61)
☐ Author + license + version stamp present
☐ Single responsibility holds (no module bloat)
☐ Authority hierarchy holds (no master contradiction)
```

Failure → return to corresponding stage, do NOT proceed.

---

## §6 · The MVP Mode Compilation Subset

When `Generate-MVP` external mode is active (information sufficiency 50–69%), only this subset is compiled:

```
Required compilers:
  ✓ how-to-compile-SKILL-md.md
  ✓ how-to-build-engines.md (only e01 + e03 + e04, the 3-engine minimum)
  ✓ how-to-build-shared.md (anti-patterns + packaging only)
  ✓ how-to-build-checklists.md (Final Check only)

Skipped in MVP:
  ✗ mechanisms (unless TWR is core to the use case)
  ✗ workflows (deferred to Standard tier)
  ✗ tools / playbooks / examples
  ✗ how-to-design-engine-count (defaults to 3-engine baseline)
```

MVP output is explicitly labeled as such, with clear roadmap to upgrade to Standard tier.

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/COMPILER-INDEX　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Starting M1 Create — need master control rules | → `compilers/how-to-compile-SKILL-md.md` |
| Need to decide engine count | → `compilers/how-to-design-engine-count.md` |
| About to build an engine file | → `compilers/how-to-build-engines.md` |
| Return to master control | → `SKILL.md` |

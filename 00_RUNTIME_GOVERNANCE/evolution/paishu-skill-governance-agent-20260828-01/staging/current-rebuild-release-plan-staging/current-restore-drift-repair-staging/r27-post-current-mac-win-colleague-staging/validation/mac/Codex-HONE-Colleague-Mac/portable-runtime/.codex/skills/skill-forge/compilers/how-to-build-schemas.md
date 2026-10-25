# How to Build Schemas · Output-Protocol Compilation Spec

> **Role**: Recipe for compiling files in `schemas/` — the **independent output-protocol** directory. Schemas define the structured shape of cross-engine handoff payloads, evaluation outputs, and report formats. Introduced by PASTED neural-compiler philosophy as Stage 6 (Output Schemas).
>
> **Read order**: On-demand · loaded when E09 + downstream engines need protocol definitions.

---

## §1 · Why an Independent schemas/ Directory

The lineage scattered schema-like definitions across multiple files (frontmatter rules in `how-to-compile-SKILL-md.md`, SQS output structure in `engines/e05-ct-scanner.md`, etc.). PASTED's neural-compiler philosophy mandates collecting these into **one canonical home**:

```
schemas/  = SINGLE SOURCE OF TRUTH for structured output shapes

Benefits:
  ✓ One place to update when a schema changes
  ✓ Cross-engine handoff payloads have unambiguous shape
  ✓ Reviewers can verify schema compliance without hunting
  ✓ Automation (scripts/) can reference schemas directly
```

---

## §2 · The Standard schemas/ Set

```
schemas/
├── INDEX.md                              ← Entry: lists all schemas + their consumers
├── skill-frontmatter.schema.md           ← Frontmatter name/description/metadata fields
├── sqs-output.schema.md                  ← SQS scoring output (D1-D10 + verdict)
├── l1-court-report.schema.md             ← L1 Strategic Court report structure
├── changelog-entry.schema.md             ← CHANGELOG.md entry format
└── case-study.schema.md                  ← examples/case-XX six-stage structure
```

These five cover the most-handed-off shapes in skill-forge. Domain-specific schemas may be added per Skill.

---

## §3 · Schema File Pattern

```markdown
# {Schema Name} · {Purpose} Output Schema

> Role: Defines the structured shape of {data type}
> Consumers: {list of engines / scripts / files that produce or consume this}
> Authoritative source: this file (single source of truth)

## §1 · Schema Definition

\`\`\`yaml
{schema_name}:
  # Required fields
  field_1: type | description | constraint
  field_2: type | description | constraint

  # Optional fields
  optional_field_1: type | description | default: <value>

  # Nested structures
  nested_field:
    sub_field_a: type | description
    sub_field_b: type | description
\`\`\`

## §2 · Field Definitions
[Per-field detailed semantics: when present, when absent, what values are valid]

## §3 · Examples
\`\`\`yaml
# Valid example
{schema_name}:
  field_1: ...
\`\`\`

\`\`\`yaml
# Invalid example (with reason)
{schema_name}:
  field_1: ...   # FAILS: reason
\`\`\`

## §4 · Validation Rules
[Which scripts validate this schema; what counts as compliant]

## §5 · Schema Versioning
[How schema changes are versioned; backward-compatibility rules]

[Version + License + Next-Read]
```

---

## §4 · The Five Standard Schemas in Detail

### `skill-frontmatter.schema.md`

Defines the frontmatter YAML block of every `SKILL.md`:

```yaml
required:
  name:        string, ≤ 64 chars, lowercase-hyphenated
  description: multi-line string, ≤ 1024 chars (AP-36)

optional:
  metadata:
    version:              string, semver-like with edition tag
    author:               string
    compatibility:        string
    upstream_compliance:  string
    last_audit_at:        ISO 8601 date
    lineage:              string (if reborn from another Skill)
```

Validation: `scripts/self_audit.py` checks every field.

### `sqs-output.schema.md`

Defines what `scripts/calculate_sqs_score.py` outputs:

```yaml
sqs_report:
  target: { name, version, audit_date }
  dimensions:
    D1_authority:     int 0-10
    D2_char_budget:   int 0-10
    D3_ap_defense:    int 0-10
    D4_state_eng:     int 0-10
    D5_register:      int 0-10
    D6_packaging:     int 0-10
    D7_doc_impl:      int 0-10
    D8_dogfooding:    int 0-10
    D9_user_journey:  int 0-10
    D10_strategy:     int 0-10  # script placeholder = 5; live E10 court provides actual
  total: int 0-100
  verdict: "Excellent" | "Pass" | "Block" | "Rebuild"
  d10_note: string  # always present: "needs E10 court for actual D10"
```

### `l1-court-report.schema.md`

Defines the structured shape of L1 Strategic Court output:

```yaml
l1_court_report:
  target_skill: { name, version }
  verdict_summary:
    card_distribution: { green: int, yellow: int, red: int }
    overall: "Pass" | "Conditional Pass" | "Block"
    d10_score: int 0-10

  per_seat:
    jobs_vision:        { card: "green"|"yellow"|"red", questioning: [...], critique: string }
    bezos_scale:        { ... same structure ... }
    munger_inversion:   { ... }
    linus_engineering:  { ... }
    naval_principle:    { ... }
    drucker_business:   { ... }
    mobile_seat:        { holder: "carmack" | "...", ... }

  honest_reservation_note: string  # AP-53 defense: at least 1 yellow preserved
  action_items: [string]
```

### `changelog-entry.schema.md`

Defines the format for each CHANGELOG.md entry:

```yaml
changelog_entry:
  version: string         # "v1.3 · Self-Compliance Edition · 2026-06"
  date: ISO 8601 date
  theme: string           # 1-line summary
  trigger: string         # what prompted this version
  changes:
    - { type: "added" | "modified" | "removed" | "deprecated", target: string, detail: string }
  ap_compliance: { p0_violated_in_release: bool, all_p0_resolved: bool }
  meta_lessons: [string]  # optional reflection on the iteration
```

### `case-study.schema.md`

Defines the six-stage structure of every `examples/case-XX-*/`:

```yaml
case_study:
  case_id: string                       # "case-XX-{domain-tier}"
  metadata:
    title: string
    paradigm: "creative" | "engineering" | "strategy" | "educational"
    tier: "A2" | "A3"
    engine_count: 3 | 5 | 7 | 9 | 12+

  stages:
    01_background:    { path: "01-background.md", role: "Set context" }
    02_analysis:      { path: "02-analysis.md",    role: "E01-E02 walk" }
    03_execution:     { path: "03-execution.md",   role: "E03-E09 production" }
    04_deliverables:  { path: "04-deliverables/",  role: "Actual artifacts produced" }
    05_evaluation:    { path: "05-evaluation.md",  role: "E07 tests + L1 court + SQS" }
    06_retrospective: { path: "06-retrospective.md", role: "What we'd do differently" }

  index: README.md                      # Mandatory at case root
```

---

## §5 · The INDEX.md Pattern

```markdown
# Schemas Index

> Output-protocol definitions for skill-forge.

## §1 · Schemas Available

| Schema | Defines | Consumed by |
|--------|---------|-------------|
| skill-frontmatter | SKILL.md YAML header | scripts/self_audit.py, every SKILL.md |
| sqs-output | SQS scoring report | scripts/calculate_sqs_score.py, E05 |
| l1-court-report | L1 Strategic Court output | E10, templates/leadership-audit-report.md |
| changelog-entry | CHANGELOG.md entry format | CHANGELOG.md, scripts/self_audit.py |
| case-study | examples/case-XX structure | examples/*, how-to-build-examples |

## §2 · Schema Authority

Schemas defined here are AUTHORITATIVE for their shapes. If an engine or script
implements a different shape — the schema wins; the engine/script must update.

[Version + License + Next-Read]
```

---

## §6 · Versioning Schemas

When a schema changes:

```
- Patch version (1.0 → 1.1): add OPTIONAL fields only; no breaking change
- Minor version (1.0 → 2.0): change field types or REQUIRED additions; breaking
- Migration note added to schema file's §5 Schema Versioning section

All consumers (engines + scripts) must be updated within the same version
release. A skill-forge release with one consumer on schema v1 and another on v2
is invalid.
```

---

## §7 · Length Guidelines

| Schema file | Target lines |
|-------------|--------------|
| INDEX.md | 60-100 |
| Each individual schema file | 100-180 |

Schemas should be short — they're definitions, not narratives.

---

## §8 · Common Failures

| Failure | Fix |
|---------|-----|
| Engine uses a different shape than schema declares | Engine wrong; update engine to match schema |
| Schema has no examples | Add §3 Examples section (valid + invalid) |
| Schema lacks consumer list | Add to header: "Consumers: ..." |
| Schema-version drift between consumers | Force-align in next release; document in CHANGELOG |
| Schema duplicates content from how-to-compile-SKILL-md.md | Have how-to-compile reference schemas/skill-frontmatter.schema.md; don't duplicate |

---

## §9 · Self-Check Before Handoff

```
☐ INDEX.md present, lists all schemas with consumers
☐ Each schema file has §1-§5 sections
☐ YAML syntax in schema definition is valid
☐ Examples (valid + invalid) included
☐ Consumer list at top of each schema file
☐ Validation rule pointer (which script validates)
☐ Versioning note for breaking-change awareness
☐ 📍 Next-Read · 下一步 v2 footer (🧭 breadcrumb + 契约回执 + ≤4 trail; AP-59/62)
```

---

**Version**: v1.3 · Self-Compliance Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：编译层 · compilers/how-to-build-schemas　|　回主控校准 → SKILL.md
> 契约回执：本编译器规则已读 → 跟下一步落地

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Building case-study examples | → `compilers/how-to-build-examples.md` |
| Schema referenced by script | → `compilers/how-to-build-scripts.md` |
| Frontmatter rules detail | → `compilers/how-to-compile-SKILL-md.md` §2 |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

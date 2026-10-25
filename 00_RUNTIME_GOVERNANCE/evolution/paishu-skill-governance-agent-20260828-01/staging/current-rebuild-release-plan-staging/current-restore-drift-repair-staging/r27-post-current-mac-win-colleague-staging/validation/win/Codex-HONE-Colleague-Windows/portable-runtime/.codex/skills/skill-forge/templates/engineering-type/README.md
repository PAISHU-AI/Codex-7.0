# Engineering-Type Paradigm Template

> Paradigm-specific guidance for Skills whose output must be deterministic, validated, structurally correct (code / schemas / configs / structured data).

---

## §1 · When to Pick Engineering Paradigm

```
Choose Engineering when:
  ✓ Output is structured (code / schema / config / data)
  ✓ Two runs on same input produce EQUIVALENT outputs (deterministic)
  ✓ Quality judged by correctness, not preference
  ✓ Validation can be automated (parses, type-checks, passes tests)

Don't pick Engineering when:
  ✗ Variation is desired → Creative instead
  ✗ Output is reasoning + recommendation → Strategy instead
  ✗ Output teaches the user → Educational instead
```

---

## §2 · Primary Register

```
Primary: R1 (Engineering)
Secondary acceptable: R2 (Strategy) for architecture-decision sections only

Pollution-word concerns:
  - R3 invaders: "elegant", "stunning", "feels right" — defer or remove
  - R5 invaders: "amazing", "game-changing" — never appropriate
  - R4 invaders: "let's explore together" — too casual

Critical: R1 demands precision. Hedging adverbs ("perhaps", "somewhat")
are pollution in R1 unless explicitly modeling uncertainty.
```

See `references/register-glossary.md` §R1.

---

## §3 · Recommended Engine Pattern

```
Standard 5-7 engine A2 Engineering:
  E1 Parse Input             (validate against schema)
  E2 Extract Semantic         (interpret syntactic to semantic)
  E3 Transform                (deterministic core)
  E4 Validate Output          (round-trip check)
  E5 Format & Emit            (final serialization)

If 7 engines needed (TWR mechanism):
  + E6 Resolve External       (TWR Path 1/2/3)
  + E7 Audit & Trace          (compliance trace)
```

The defining engines are "Validate" — Engineering Skills check their own output BEFORE emitting. Pre-emit validation is non-negotiable.

---

## §4 · Engineering-Specific Anti-Patterns

| AP | Risk | Defense |
|----|------|---------|
| AP-44 (P0) | Force-output despite invalid input | E1 Parse halts with error trace |
| AP-TWR-01 (P0) | Fabricated external identifiers | Mechanism layer mandatory |
| AP-05 (P0) | Dangerous bare operation in output | E4 Validate flags rm/drop/delete patterns |
| Engineering-specific | Tolerance for ambiguous inputs | Strict input contracts; no "best-guess" path |

---

## §5 · The Determinism Test

```
Linus-seat L1 question for Engineering Skills:
  "Run this twice on the same input. Are the outputs identical?"

If different in non-trivial ways → non-determinism leaked
  → Common causes: timestamps in output, ordering of map iteration,
    LLM temperature settings, ambiguous spec interpretations
  → Mitigation: identify variance source; remove or quarantine

A "creative" Engineering Skill (different output each run for
deterministic input) is a Skill that will surprise users in production.
```

---

## §6 · Cross-Domain Mechanisms

Engineering Skills frequently need `mechanisms/` for external integration:

```
Common mechanisms:
  - TWR for verifying external URLs / API paths
  - Schema mediation for translating between standards
  - Authentication / credential handling

See compilers/how-to-build-mechanisms.md §2 for 1+N structure.
```

---

## §7 · Engineering Skill Examples

```
case-02: API documentation generator (A3, 9 engines, R1 primary, TWR mechanism)

See examples/case-library.md for detailed walkthrough.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：模板层 · templates/engineering-type/README　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need TWR mechanism | → [`../../mechanisms/task-website-resolver.md`](../../mechanisms/task-website-resolver.md) |
| R1 register details | → [`../../references/register-glossary.md`](../../references/register-glossary.md) |
| Universal base skeleton | → [`../architectural-skill-base/README.md`](../architectural-skill-base/README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

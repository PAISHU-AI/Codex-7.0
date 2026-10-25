# Stage 03 · Execution (E03-E09 Production Walk)

> How the API doc Skill was built, with TWR integration shown explicitly.

---

## §1 · E03 5-Pass · Pass 1 (Skeleton)

```
Files stubbed:

  api-doc-generator/
  ├── SKILL.md
  ├── README.md, LICENSE
  ├── engines/ (9 stubs: e01-parse-openapi through e09-register-pass)
  ├── shared/
  │   ├── anti-patterns.md
  │   ├── style-guide-rules.md      (will hold the team's rules)
  │   ├── audit-checklist.md
  │   └── packaging-protocol.md
  ├── references/
  │   ├── knowledge-map.md
  │   ├── state-engineering-foundation.md
  │   ├── register-glossary-r1.md   (R1 chapter only)
  │   └── reference-doc-corpus.md   (4 exemplars + 6 anti-patterns)
  ├── mechanisms/
  │   ├── task-website-resolver.md
  │   ├── twr-three-paths.md
  │   ├── twr-whitelist.md          (12 verified external URLs)
  │   └── twr-build-time-verifier.md (case-specific: build-time only)
  ├── compilers/, checklists/, schemas/, scripts/
  └── workflows/, templates/, tools/

Total stubs: ~32 files.
```

The `twr-build-time-verifier.md` is case-specific — it replaces the
standard `twr-dual-script.md` to enforce the no-live-calls-at-generation
constraint.

---

## §2 · E03 Pass 2 · Master Crystallization

```
SKILL.md decisions:

  Description: 980/1024 chars (heavy content — TWR, determinism, R1 strict,
               audit trail, style-guide all referenced).
  Routing: M1 default; M2 / M4 / M7 / M8 supported.
  Module Lookup Card: 18 entries (close to 20-entry max).
  Engine loading map shows the deterministic pipeline:
    E1 → E2 → E3 → E4(TWR) → E5 → E6 → E7(determinism) → E8 → E9

Master complete: 320 lines. Within target (≤ 400).
```

---

## §3 · E03 Pass 3 · Engine Modules

Engines written in dependency order. Key callouts:

### E01 Parse OpenAPI (152 lines)

```
Pure deterministic parser. Validates input against OpenAPI 3.x spec.
On invalid input: halt with structured error trace. AP-44 (force-output)
defense.
```

### E04 Resolve External — the cross-domain engine (188 lines)

```
This engine is the unusual one. It invokes mechanisms/ rather than
producing content directly:

  - For each external URL in the OpenAPI spec:
    1. Normalize URL
    2. Call TWR main entry
    3. TWR runs Path 1 (whitelist) first
    4. If not in whitelist → fall to Path 3 (user-confirm)
       — Path 2 (runtime check) DEFERRED to build-time per case constraint
    5. Embed verified URL OR halt with refusal trace

E04 cannot proceed past an unverified URL. This is the iron rule.
```

### E07 Determinism Check (143 lines)

```
Unusual engine: runs the entire E1-E6 pipeline a SECOND time after the
first completes, byte-compares output.

If outputs differ:
  - Identify divergence source
  - Common sources: timestamp injection, map iteration order, locale-dependent
    string sorting
  - Halt with diagnostic trace; don't ship non-deterministic doc
```

This engine is the case's distinctive feature. Most Engineering Skills
trust their determinism implicitly; this Skill PROVES it on every run.

---

## §4 · TWR Integration · The Deep Dive

```
The case's most interesting architectural decision is the TWR integration.

Standard TWR (per mechanisms/task-website-resolver.md):
  - Path 1: whitelist
  - Path 2: runtime HTTP check
  - Path 3: user-confirm

Case-specific TWR (this Skill):
  - Path 1: whitelist (12 URLs preverified)
  - Path 2: REMOVED for generation-time (cannot make live calls in CI)
  - Path 2 alternative: build-time verifier (twr-build-time-verifier.md)
                         — runs OUTSIDE generation, populates whitelist
  - Path 3: user-confirm (used for first-time URLs before they're whitelisted)

Workflow:
  Generation time → Path 1 + Path 3 only (deterministic, offline-safe)
  Build time     → Path 2 runs separately, updates whitelist for next gen
  Result         → generation is fully deterministic; whitelist freshness
                    maintained via separate build-time scan
```

This is the cross-domain mechanism customized to a real constraint.
Standard TWR would have broken the determinism requirement (network
calls are non-deterministic). Custom TWR preserves both.

---

## §5 · E03 Pass 4 · Shared + References

```
shared/style-guide-rules.md:
  Encoded the team's "good doc" methodology as rule pattern:
    Rule 1: Every endpoint has auth requirement explicit
    Rule 2: Every response includes example for each status code
    Rule 3: Every error case lists specific failure mode (not generic 500)
    Rule 4: Rate limits documented (or explicit "none")
    Rule 5: Linked services cross-referenced with verified URLs

  Each rule has: trigger, detection logic, repair action.

references/reference-doc-corpus.md:
  4 exemplar docs as positive references
  6 anti-pattern docs as negative references — labeled with WHICH style rule
  they violate (Rule 1 vs Rule 2 etc.)

  This labeling helps E03 Style Inject identify which fix to apply per
  detected anti-pattern.
```

---

## §6 · E03 Pass 5 · Cross-Reference Verification

```
Standard cross-ref scan passed. One twist: TWR submodule references must
resolve specifically:

  ✓ task-website-resolver.md ← references all 3 submodules in §3 index
  ✓ twr-three-paths.md       ← references whitelist + (custom) build-time
                                 verifier (not standard dual-script)
  ✓ twr-whitelist.md          ← 12 URLs verified at build time
  ✓ twr-build-time-verifier.md ← case-specific replacement

Confirmed: no submodule references standard twr-dual-script.md (which
isn't present in this case). Clean.
```

---

## §7 · E09 Register Pass

```
R1 dominance scan across 28 produced files:

  R1 lines: 84% (target 70%) ✓ — well above floor
  R2 lines: 10% (acceptable in architecture-decision sections)
  R3 lines: 0%
  R5 lines: 0%

No pollution events. The Engineering paradigm naturally enforces R1
when the content IS technical; pollution would require effort to
inject. (Contrast Case-01, where R3 was natural but R5 pollution had
to be actively prevented.)

E09 returned clean on first pass.
```

---

## §8 · Mid-Production Surprise

```
During Pass 3, writing E07 Determinism Check uncovered a subtle issue:

  Initial E05 (Generate Markdown) used Python dict iteration. In Python
  3.7+, dict order is insertion-preserved, but OUR generated dicts came
  from different sources in different runs (some from cached parses,
  some from fresh parses).

  Result: E07 Determinism Check FAILED on first integration test —
  identical input produced output where 2 fields were swapped.

  Root cause: dict construction in E03 Style Inject mixed cached and
  fresh sources, producing different insertion orders.

  Fix: forced explicit sorted-by-key serialization in E05.

Lesson: determinism is fragile. The fact that we had E07 to CATCH this
is why E07 exists. Without it, the Skill would have shipped and the
team's CI would have broken on some quarterly run.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-02-engineering-A3-R2/03-execution　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| See evaluation | → [`./05-evaluation.md`](./05-evaluation.md) |
| See deliverables | → [`./04-deliverables/`](./04-deliverables/) |
| Return to case index | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

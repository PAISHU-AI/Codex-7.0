# 04 · Deliverables · TWR Customization Sample

> Representative artifact: the case-specific `twr-build-time-verifier.md`
> that replaced standard `twr-dual-script.md` for the no-live-calls
> constraint.

---

```markdown
# TWR · Build-Time Verifier (Case-Specific)

> **Role**: Replaces standard TWR Path 2 (runtime HTTP check). Runs
> external URL verification at BUILD TIME (CI step, separate from doc
> generation), updating the whitelist for generation-time use.
>
> **Read order**: Invoked by build-system, NOT by Skill execution.

---

## §1 · What This Submodule Owns

This is a case-specific TWR submodule. It exists because:

1. The doc-generator Skill runs in restricted-network CI
2. Live HTTP calls at generation time would fail unpredictably
3. Determinism requirement: generation MUST be reproducible

The solution: separate URL verification from URL embedding.

```
Generation time: only whitelist (Path 1) + user-confirm (Path 3)
Build time:      runs Path 2 (HTTP verification) separately
                 updates whitelist
                 generation uses fresh whitelist next run
```

---

## §2 · The Build-Time Protocol

```
Step 1 · Inventory
  Walk all external URL references in OpenAPI specs and reference-doc-corpus
  Build candidate list

Step 2 · Verify each
  For each URL:
    HTTP HEAD or minimal GET with 5s timeout
    Record result: 2XX/3XX → confirmed; 4XX → stale; 5XX → uncertain;
                    timeout → defer to user

Step 3 · Update whitelist
  For confirmed URLs not in whitelist → add (with verification timestamp)
  For stale URLs in whitelist → remove (or flag for user)
  For uncertain → leave whitelist unchanged; alert user

Step 4 · Emit diff
  Write twr-whitelist.md diff showing additions/removals
  Build-system commits diff to repo (next generation uses updated whitelist)
```

---

## §3 · Why This Solves the Constraint

```
Standard TWR Path 2 (runtime HTTP):
  → Fails if CI has restricted network
  → Non-deterministic (transient failures cause different outputs)
  → Breaks the team's "two CI runs = byte-identical doc" rule

Build-time verifier:
  → Runs in a SEPARATE CI job with broader network
  → Updates whitelist via committed diff
  → Generation-time only reads whitelist (offline, deterministic)
  → Two generation runs against same whitelist = byte-identical
```

---

## §4 · Iron Rule Inheritance

This submodule INHERITS the iron rule from main TWR:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   NEVER fabricate external identifiers.

   Even at build time, this verifier does not "best-guess" URLs.
   Unverified URLs go to Path 3 (user-confirm) before whitelist add.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## §5 · Compliance Trace

Each build-time run records:

```yaml
twr_build_time_run:
  ran_at: <ISO-8601>
  candidates_inventoried: <N>
  verified_new: <N>
  removed_stale: <N>
  uncertain_flagged_for_user: <N>
  whitelist_diff_commit: <git-hash>
```

---

**Version**: v1.0 · Custom for api-doc-generator · 2026-05
**Author**: <user-team> | **License**: Internal use only

---

## 📍 Next-Read Recommendations

| Your Context | Next File |
|--------------|-----------|
| Standard TWR baseline | → `mechanisms/twr-three-paths.md` |
| Whitelist format | → `mechanisms/twr-whitelist.md` |
| Return to TWR main | → `mechanisms/task-website-resolver.md` |
```

---

## Why This Sample Matters

This is the artifact most worth studying in Case 02. It shows:

1. **Mechanism customization** — standard skill-forge TWR was adapted, not copied verbatim
2. **Constraint-driven design** — the no-live-calls constraint shaped the architecture
3. **Iron-rule inheritance** — case-specific module still inherits parent iron rule
4. **Separation of concerns** — build-time vs generation-time as architectural boundary

Most Engineering Skills with cross-domain mechanisms will customize TWR similarly.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-02-engineering-A3-R2/04-deliverables/SAMPLE-twr-customization　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| See full evaluation | → [`../05-evaluation.md`](../05-evaluation.md) |
| See retrospective | → [`../06-retrospective.md`](../06-retrospective.md) |
| Standard TWR for comparison | → [`../../../mechanisms/task-website-resolver.md`](../../../mechanisms/task-website-resolver.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

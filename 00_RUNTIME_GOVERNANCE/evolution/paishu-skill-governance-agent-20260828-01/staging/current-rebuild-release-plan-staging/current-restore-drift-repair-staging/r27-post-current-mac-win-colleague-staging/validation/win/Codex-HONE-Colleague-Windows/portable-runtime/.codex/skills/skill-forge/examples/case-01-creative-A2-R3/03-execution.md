# Stage 03 · Execution (E03-E09 Production Walk)

> How the Skill was actually built, including what worked and what didn't.

---

## §1 · E03 5-Pass · Pass 1 (Skeleton First)

```
Files created as empty stubs with frontmatter only:

  productivity-blog-skill/
  ├── SKILL.md                 (frontmatter only)
  ├── README.md                 (placeholder)
  ├── LICENSE                   (copied from base template)
  ├── engines/
  │   ├── e01-intent-material.md  (stub)
  │   ├── e02-generate-variants.md (stub)
  │   ├── e03-register-pass.md    (stub)
  │   ├── e04-deja-vu-scan.md     (stub)
  │   └── e05-deliver.md          (stub)
  ├── shared/
  │   ├── anti-patterns.md         (stub)
  │   ├── voice-doc.md             (placeholder for user's voice spec)
  │   └── deja-vu-corpus.md       (placeholder for 60-post reference)
  ├── references/
  │   ├── knowledge-map.md
  │   ├── state-engineering-foundation.md
  │   └── register-glossary-r3.md  (chapter R3 only)
  └── checklists/, schemas/, scripts/
```

Pass 1 took ~5 minutes. Cross-references were verifiable at this point
even though content was empty — every file had a destination.

---

## §2 · E03 Pass 2 · Master Crystallization

The SKILL.md master was written next, deliberately, before any engine content.

Key decisions captured:
- Description budget: targeted 720/1024 chars (heavy safety margin)
- Routing tree: M1 default; M2 / M3 / M4 / M7 / M8 supported
- Module Lookup Card: 12 entries (well under 20-entry max)
- Single Source of Truth declared at §3 Document Status

The master was complete (300 lines) before any engine started.

---

## §3 · E03 Pass 3 · Engine Modules

The 5 engines were written in dependency order:

```
Order: E01 (no upstream) → E02 (depends on E01) → E03 (parallel) →
       E04 (parallel) → E05 (depends on all)

Engine line counts (final):
  e01-intent-material.md    : 142 lines
  e02-generate-variants.md  : 168 lines
  e03-register-pass.md      :  98 lines (smallest; tightly scoped)
  e04-deja-vu-scan.md       : 153 lines
  e05-deliver.md            : 115 lines
```

E03 register-pass came in at 98 lines — below the 100-line "standard
engine" floor. AP-16 (submodule too short) was flagged but not enforced
because the register pass is genuinely simple (load R3 chapter, scan,
flag) and inflating it with ceremony would be worse than the AP-16
warning.

---

## §4 · E03 Pass 4 · Shared + References

```
shared/anti-patterns.md       : adapted; specific Creative-paradigm APs added:
                                AP-49 (R5 pollution; HARD ban) elevated to P0
                                AP-V1 (voice drift via generic productivity tone) added

shared/voice-doc.md            : the user's voice document, structured into:
                                §1 vocabulary (words to use / avoid)
                                §2 sentence patterns (rhythm, contrast)
                                §3 structural habits (anecdote-lead, question-close)
                                §4 anti-thesis templates (12 patterns to avoid)

shared/deja-vu-corpus.md      : indexing of 60 prior posts; structured as:
                                {topic-tag, angle-tag, post-date, "what-makes-this-work"}
                                NOT full posts — just metadata + angle summary.
                                Prevents the corpus from being a search-burden.

references/register-glossary-r3.md: R3 chapter only (per chapter-loading discipline).
                                    Plus user-specific R5 ban list (12 banned words/phrases).
```

The R5 ban list was the user's explicit avoid-list. Words like "amazing",
"game-changing", "revolutionary" — these never appear in user's voice.
Adding them to E03 register-pass made the ban enforceable, not just stated.

---

## §5 · E03 Pass 5 · Cross-Reference Verification

```
After all files written, ran self_audit.py + manual cross-ref scan:

  ✓ All engine ↔ shared references resolve
  ✓ Module Lookup Card entries all point to existing files
  ✓ Required-tier 5 files all present
  ✓ Next-Read chains forward-only (no cycles)
  ✓ No promise-words ("TODO", "to-add") left in any file

Pass 5 caught 2 broken references:
  - SKILL.md §Module-Lookup pointed to "shared/voice-spec.md" (typo;
    actual filename was voice-doc.md)
  - e04-deja-vu-scan.md referenced "references/corpus-index.md" which
    didn't exist (was meant to be shared/deja-vu-corpus.md)

Both fixed in 2 minutes. Pass 5 worth its overhead.
```

---

## §6 · E09 Register Pass · The Voice Audit

E09 loaded only `references/register-glossary-r3.md` (chapter-loading discipline). Then scanned all produced files:

```
R3 dominance check:
  Files scanned: 13 (master + engines + shared + references created in this Skill)
  R3 lines:      ~78% (target 70%) ✓
  R1 lines:      ~14% (acceptable in technical sub-sections)
  R5 lines:      0.4% — but ALL from the user's banned-list reference document
                 (the words appeared as "do not use this") — not actual leakage.

Pollution scan flagged 3 false positives:
  - "revolutionary" appeared in shared/voice-doc.md §4 anti-thesis (as banned)
  - "game-changing" same — listed as banned, not used
  - "amazing" same

All 3 marked as REFERENCE mentions, not register pollution. E09 returned clean.
```

---

## §7 · Mid-Production AP Trigger and Resolution

```
At Pass 3 (mid-engine writing), an AP-58 risk emerged:

  - First version of e02-generate-variants spec said "produce 5 variants"
  - Mid-write, user feedback came in: "wait, 5 is too many; 2-3 is what I asked"
  - Revision lowered to 3 variants
  - 2 hours later, instinct to "also revise e03 to scan all 5... wait it's 3 now"
  - 2 more potential structural changes brewing within the day

AP-58 check fired: "approaching 3 structural changes within 7 days."

Action taken:
  - Stopped further mid-production rewrites
  - Documented the 1 actual change (variant count 5→3)
  - Deferred the "while I'm here" instinct to a future M7
  - Confirmed: only 1 structural change in this build, not 3

AP-58 cooldown did not need to fire. The discipline of pausing prevented
pendulum behavior.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-01-creative-A2-R3/03-execution　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| See the actual artifacts | → [`./04-deliverables/`](./04-deliverables/) |
| See the evaluation | → [`./05-evaluation.md`](./05-evaluation.md) |
| Return to case index | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

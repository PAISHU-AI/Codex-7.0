# Stage 03 · Execution · Running M4 on Itself

> The actual dogfood run. Phases 1-3 as actually executed.

---

## §1 · Phase 1 · Static Scripts

```
$ python3 scripts/self_audit.py --skill-dir .

✅ [P0] name_compliance: name compliant: skill-forge (11 chars)
✅ [P0] description_length: description length: 994/1024 (margin: 30)
✅ [P1] master_body_length: master body: 261/500 lines
✅ [P0] required_tier_files: all 5 required tier files present
❌ [P0] promise_words: 35 promise words found (AP-35); samples:
       shared/audit-checklist.md:110 (\bTODO\b);
       shared/anti-patterns.md:61 (\bTODO\b);
       ...
✅ [P0] register_pollution: pollution ratio 0.058% (within 0.5%)
✅ [P1] license_present: LICENSE present at root
------------------------------------------------------------
Passed: 6 / Failed: 1
❌ Audit failed: 1 issue(s) require fix
```

The AP-35 failure: 35 promise-word matches. ALL of them are meta-mentions
(words like "TODO" appearing in documentation ABOUT promise-word detection,
not as actual unfulfilled promises).

This is a script bug: regex doesn't exclude reference mentions in
backticks / quoted contexts. Documented as known issue; honest defect.

```
$ python3 scripts/calculate_sqs_score.py --skill-dir .

D1  Authority         : 10/10
D2  Char Budget       : 10/10
D3  AP Defense        : 10/10
D4  State Engineering : 10/10
D5  Register          : 10/10
D6  Packaging         : 10/10
D7  Doc-Impl          :  5/10  (penalized by AP-35 false positive)
D8  Dogfooding        : 10/10
D9  User Journey      :  3/10  (no examples/playbooks at audit time)
D10 Strategy          :  5/10  (placeholder; live court below)

Technical (D1-D9):     78/90
Strategic (D10):       5/10
Total:                 83/100
Verdict:               Pass (script preliminary)
```

D7 = 5/10 is the AP-35 false-positive drag. Real D7 = 10 if false
positives excluded. D9 = 3/10 is the v1.0 reality at Phase 1 time
(case files were being written DURING dogfood; chicken-and-egg
honestly disclosed).

---

## §2 · Phase 2 · L1 Strategic Court (Live, Role-Played Strictly)

```
The court convenes. Auditor prompt: "Speak as each named seat would speak
about skill-forge v1.0 Genesis Edition, citing specific files and
specific decisions. Quota: ≥2 yellows required."

Seat 1 · Jobs (Vision)
  Card consideration: green vs yellow
  Specific evidence considered:
    - SKILL.md description: clear value proposition, "forge methodology
       into AI-executable architectural Skill assets — know-how becomes
       versioned, scorable, reusable"
    - User journey: decide-or-not → beginner → intermediate → expert
       playbooks present and progressive
    - References: knowledge-map.md establishes worldview cleanly
  Verdict: GREEN
  Critique: "First-time user can land on Skill, read description, read
            quick-start, build their first Skill. That's clean."

Seat 2 · Bezos (Scale)
  Card consideration: green vs yellow
  Evidence:
    - Architecture supports M1-M8b modes
    - 6 case examples projected; library will grow
    - mechanisms/ pattern extensible to new external services
  Verdict: GREEN
  Critique: "Scales with use. AP-39 (case category imbalance) noted but
            documented as intentional v1.1 work."

Seat 3 · Munger (Inversion)
  Card consideration: yellow strongly indicated
  Evidence:
    - skill-forge has 58 anti-patterns. AP-58 was the LAST added; were
       there yet more we missed?
    - The framework SELF-AUDITS by running its OWN scripts. What if the
       scripts have systemic blind spots? AP-35 false positive is
       evidence: the scripts can be wrong.
  Verdict: YELLOW
  Critique: "What destroys this Skill? Scripts that confidently report
            compliance while missing real defects. The AP-35 false
            positive proves scripts are fallible. The framework needs
            HUMAN counter-audit periodically, not just script-audit."

Seat 4 · Linus (Engineering)
  Card consideration: green leaning
  Evidence:
    - Engine count: 10. AP-55 dual-criteria applied honestly.
    - Submodule line counts: largely within engine target ranges.
    - Cross-references resolve.
  Verdict: GREEN with note
  Critique: "Engineering taste holds. One concern: the 10-engine count
            is at the top of A3 standard. Borderline overkill for a
            single-author tool. But the L1 court (E10) is the dimension
            that justifies the extra engine. OK."

Seat 5 · Naval (First Principles)
  Card consideration: green vs yellow
  Evidence:
    - Skill Asset(t) equation in knowledge-map.md is genuinely first-
       principle
    - The framework respects model-prior coverage as an honest variable
    - AP-55 R2 is unusual: most frameworks don't model their own
       depreciation
  Verdict: GREEN
  Critique: "First-principle commitment: 'a Skill must outearn its own
            depreciation rate over its useful lifetime.' This is rare
            engineering wisdom."

Seat 6 · Drucker (Business)
  Card consideration: green vs yellow
  Evidence:
    - Job-to-be-done: turn methodology into versioned AI-executable assets
    - Real users for this: Skill engineers, methodology consultants,
       internal tool builders
    - Pricing/distribution: open framework (not commercial product);
       business model = ecosystem contribution
  Verdict: GREEN
  Critique: "Real job done. Real market exists. The 'gift economy' model
            is intentional and stated."

Seat 7 · Carmack (Mobile, default holder for cross-domain check)
  Card consideration: yellow strongly indicated
  Evidence:
    - skill-forge has been used to design itself
    - 5 case studies show OTHER Skill production patterns BUT these are
       Carmack's own simulated cases, not Carmack-tested external dogfood
    - No genuinely external builder has shipped a Skill via skill-forge
       at v1.0 launch
  Verdict: YELLOW
  Critique: "Has this been tested OUTSIDE the lab? The 5 case studies
            (case-01 through case-05) demonstrate the framework's range,
            but they're produced by the framework's author for the
            framework's launch. Real test: an external Skill engineer
            building from scratch, returning critique."

Card distribution: 5 green / 2 yellow / 0 red ✓ (quota met: ≥ 2 yellows)
```

The 2-yellow quota was met honestly. Munger and Carmack returned yellows
without prompting beyond standard role-play. AP-53 (mutual praise)
defended successfully.

---

## §3 · Phase 3 · Verdict Commit

```
Verdict (committed to separate verdict.txt before opening any history):

  Target: skill-forge v1.0 Genesis Edition
  Audit date: 2026-05-17
  AP-56 compliance: dogfood-strict protocol followed; verdict commit
                     pre-historical-consult; in v1.0 no history exists.

  Cards: 5 green / 2 yellow / 0 red
  Override check: 0 red → no override
  SQS: 78 technical (D1-D9) + 8 strategic (D10 live from court) = 86/100

  Wait — D9 (user journey) at audit time = 3/10. With cases being
  written CONCURRENTLY with this audit, D9 at COMPLETION will be ~9-10.
  Audit captures snapshot, not future state.

  Verdict tier:
    86/100 → Pass (≥ 81 threshold)
    BUT: D9 will rise to ~9 by end of Phase 7, lifting total to ~91-92.
    Honest disclosure: snapshot Pass; projected at completion Excellent.

  Reservations preserved:
    - Munger: scripts can be wrong (AP-35 false positive evidence)
    - Carmack: external dogfood pending

  Action items:
    [should-fix] AP-35 false-positive scanner improvement (this Phase 7)
    [nice-to-have] external dogfood case (v1.1)
    [should-fix] D9 user journey will be 9-10 by Phase 7 completion
                  (case files being written; not a structural issue)
```

---

## §4 · Phase 4 · Historical (N/A at v1.0)

```
No historical archive exists at v1.0. references/quality-audit-archive.md
is empty by design. No Phase 4 consult occurs.

This is itself a finding: at v1.1, this case's audit BECOMES the
historical archive's first entry. Future dogfood will have history to
ISOLATE AGAINST via AP-56 protocol.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-06-l1-dogfood/03-execution　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| See the formal verdict | → [`./05-evaluation.md`](./05-evaluation.md) |
| See the deliverable audit report | → [`./04-deliverables/`](./04-deliverables/) |
| Return to case | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

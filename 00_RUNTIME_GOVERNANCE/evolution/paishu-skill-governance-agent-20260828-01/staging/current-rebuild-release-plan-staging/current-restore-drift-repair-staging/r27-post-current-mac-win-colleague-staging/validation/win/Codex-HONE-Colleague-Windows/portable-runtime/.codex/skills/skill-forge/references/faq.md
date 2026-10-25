# FAQ · Frequently Asked Questions

> **Role**: Answers to questions that recur during skill-forge usage. Add an entry whenever a question is asked twice (AP-38 defense).
>
> **Read order**: On-demand · loaded when a user has a specific question.

---

## §1 · Decision Questions

### Q · "Should I build a Skill or just a Prompt?"

A Prompt is a single instruction; a Skill is an architectural asset. Build a Skill if you'll invoke the same methodology more than once per week AND the base model doesn't already cover ≥ 80% of the work.

If either condition fails — Prompt is enough. See `playbooks/decide-or-not.md` for the full AP-55 dual-criteria check.

### Q · "What tier should I target — A2 or A3?"

A2 covers most cases: single domain, 3-7 engines, no cross-domain mechanisms. A3 is needed when you have multi-mode requirements OR cross-domain mechanisms (e.g., TWR for external identifier verification).

Default to A2. The cost of starting A2 and upgrading to A3 later (via M2) is small; the cost of over-architecting upfront (AP-55) is large.

### Q · "How many engines should my Skill have?"

Pick from {3, 5, 7, 9, 12+}, never 4 or 6 or 8. The natural complexity boundaries make in-between counts a duty-blurring problem. See `compilers/how-to-design-engine-count.md` §1 for the spectrum and §2 for the AP-55 self-check.

### Q · "Do I need an L1 Strategic Court for my Skill?"

L1 is required for M1 (Create), M3 (Rebuild), M4 (Diagnose), and M7 (Precision). It's optional for M2 (Upgrade) if the changes don't touch strategic posture. Lite tier may skip L1 with documented reason; Standard and Pro tiers should not skip.

---

## §2 · Implementation Questions

### Q · "My description exceeds 1024 chars — what now?"

That's AP-36 P0. Remediation: compress alternatives with `/` (write `create/build/write` not `create, build, write`); replace anti-pattern names with codes (AP-34/55 instead of spelling each); drop redundant adjectives.

Target ≤ 1020 chars to keep a 4-char safety margin.

### Q · "My SKILL.md is over 500 lines — what's the fix?"

AP-15 (P1). Two common causes:
1. Inlining the full Progressive Loading table (19 rows) — keep only Required tier (5 rows); move details to `references/loading-router.md`.
2. Inlining content that belongs in submodules — move detailed content out, leave only authoritative routing rules.

Target ≤ 400 lines for the master.

### Q · "I'm getting AP-58 warnings — what does that mean?"

AP-58 = modify-then-overreact pendulum. You've made ≥ 3 structural changes in a short window, suggesting reactive over-correction rather than principled refinement.

Remediation: 24h cooldown. Re-justify each change in writing. If you can't justify, revert. See `engines/e06-microscope.md` §AP-58 Cooldown Protocol.

### Q · "Should I package each version with `--include-version` or default name?"

Default name (`{name}.skill`) for the active production file — predictable filename for users.
`--include-version` (e.g., `{name}-v1.0.skill`) for archives and historical reference.

Most teams use both: default name in the live registry, versioned copies in history archive.

---

## §3 · Quality / Audit Questions

### Q · "My SQS is 92 but L1 gave 4 red cards — am I passing or failing?"

Failing. The override rule: **card priority > score**. Three or more red cards = Block, regardless of D1-D9 technical scores. This is non-negotiable.

The reasoning: technical scoring catches engineering defects; L1 catches strategic defects. A Skill that's technically perfect but strategically broken (wrong abstraction, wrong audience, missing the actual job-to-be-done) is not shippable.

### Q · "My L1 gave all green — is that good?"

Suspicious. AP-53 (mutual praise audit) catches all-green outcomes on non-trivial Skills. Real production journeys have tradeoffs; "all green" usually means seats weren't asking sharp enough questions.

Remediation: re-run L1 with strict mode. At least one yellow card MUST be preserved unless the Skill is genuinely trivial.

### Q · "I keep failing AP-56 even though I'm not reading old audits"

Subtle leakage. Check: did your verdict change after consulting history? If yes — the history influenced you even if you read it after committing. Solutions:
- Write verdict in a sealed format (separate file, separate session)
- Run static + live + verdict in one continuous block, then SHUT the session before opening history
- Have someone else (or yourself the next day) audit

### Q · "When should I re-audit a working Skill?"

Per `shared/skill-depreciation.md`:
- Highly model-adjacent Skills: every 3 months
- Standard methodology Skills: every 6 months
- Stable-domain Skills: every 12 months
- Cross-domain mechanism Skills: every 6 months

Also re-audit immediately when a new base-model generation releases (D8 freshness multiplier temporarily caps at 0.85 across all Skills until verified).

---

## §4 · Tooling Questions

### Q · "Do I need Python for skill-forge?"

For automation: yes, Python 3.10+. The scripts/ utilities (self_audit.py, package_skill.py, calculate_sqs_score.py) are Python.

For manual production: no. You can produce a Skill manually following the compilers/ specs and use scripts only for the final quality gate.

### Q · "Why ZIP + `.skill`, not just `.zip`?"

Two layers of verification (AP-34 defense):
- ZIP magic bytes (`PK\x03\x04`) ensure structural integrity
- `.skill` suffix ensures platform recognition

Either alone is bypassable. The two together = byte-level enforceable. See `shared/packaging-protocol.md` §0.

### Q · "Can I use skill-forge to audit my own existing Skill?"

Yes. Use M4 Diagnose mode. Provide the Skill files; receive SQS scoring + L1 court verdict + remediation recommendations. Note: M4 must run the AP-56 isolation protocol — independent verdict first, history consulted only after.

---

## §5 · Conceptual Questions

### Q · "What's the difference between examples/ and templates/?"

Templates have placeholders (`<NAME>`, `[instruction]`) and are scaffolds. Examples are fully-worked artifacts with no placeholders. You copy a template and fill in; you read an example to learn.

### Q · "What's the difference between playbooks/ and tools/?"

Tools are for immediate action ("use this now"). Playbooks are for processes ("walk through these steps"). A tool fits one screen; a playbook spans a journey.

### Q · "What's the difference between shared/ and references/?"

shared/ contains rules and protocols invoked by multiple engines. references/ contains conceptual / lexical / historical material. shared/audit-checklist.md is a rule list; references/knowledge-map.md is a worldview document.

### Q · "Why is M6 missing from the mode numbering?"

Reserved slot to avoid renumbering after a deprecation. Same convention applies to AP-57. Both numbers are intentionally skipped, not omitted.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：参考层 · references/faq　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Need to look up a term | → [`./glossary.md`](./glossary.md) |
| Need to apply best practice | → [`./practice-handbook.md`](./practice-handbook.md) |
| Need a worked case | → [`./case-library.md`](./case-library.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

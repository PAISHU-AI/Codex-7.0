# Expert Guide · A3 Tier, Cross-Domain Mechanisms, Production-Grade

> Role: Walks polished-Skill builders through A3 work: cross-domain mechanisms, multi-mode systems, recursive dogfooding.
> Prerequisites: completed [`./intermediate-guide.md`](./intermediate-guide.md); shipped ≥ 3 polished Skills at SQS ≥ 81.
> Expected duration: 4-8 hours per A3 Skill build cycle.

---

## §1 · Where You Are

You're in this guide if:
- You've shipped 3+ polished Skills at production grade
- You're hitting requirements that exceed A2's scope:
  - Cross-domain (external APIs, multi-platform protocols)
  - Multi-mode (need M1 + M2 + M4 + M7 + M8 in one Skill)
  - Heavy mechanism layer (TWR-grade external verification)
- You want to produce case studies / contribute to the field

---

## §2 · Where You're Going

```
End state:
  ✓ A3-tier Skill (9-12+ engines) with mechanisms/ layer
  ✓ Full M1-M8b mode coverage where appropriate
  ✓ Cross-domain dogfood case demonstrating value beyond own creation
  ✓ At least 1 example/case-XX-* documenting your build
  ✓ L1 strict-mode green with honest yellow (Carmack/domain-expert seat satisfied)
  ✓ Final SQS ≥ 91 (Excellent tier)
```

---

## §3 · The Journey Map

```
Step 1 → Step 2 → Step 3 → Step 4 → Step 5 → Step 6 → Step 7 → END
A3        Mechanism  Multi-    Workflows  Case      Cross-    Final
gate      layer      mode      visual     study     domain    audit
check     design     coverage  diagrams              dogfood
```

---

## §4 · Per-Step Walkthrough

### Step 1 · A3 gate check

**What you'll do**: confirm A3 is justified. Run `tools/architecture-decision-helper.md` decision tree. Document the justification.

**Why it matters**: A3 is heavy. AP-55 over-architecting fires for A3 used where A2 sufficed. The cost of unjustified A3 is hours of audit + maintenance.

**Reference**: `tools/architecture-decision-helper.md` + `compilers/how-to-design-engine-count.md` §6.

**Common mistake**: choosing A3 because "we want to be thorough". Thorough belongs to GENUINE complexity; not to ambition.

**Time estimate**: 15 minutes.

```
A3 is justified when:
  ✓ Q1 (multi-domain): YES, AND
  ✓ Q2 (multi-mode): YES, AND
  ✓ Q3-Q4 (frequency + coverage): clean

If even one of those is NO → reconsider A2. Most "I want A3" cases
are actually A2 with bigger ambition.
```

### Step 2 · Mechanism layer design

**What you'll do**: design `mechanisms/` for the cross-domain handling. Choose between TWR (external identifier verification), API mediation, platform schema translation, or other.

**Why it matters**: mechanisms/ exists specifically for the Skill ↔ External World boundary. Without a designed mechanism, your Skill will fabricate external identifiers (AP-TWR-01 P0).

**Reference**: `compilers/how-to-build-mechanisms.md` §2-3 for the 1+N structure.

**Common mistake**: building mechanism logic INSIDE an engine. That violates the boundary; mechanisms get their own files for a reason.

**Time estimate**: 45-90 minutes depending on mechanism complexity.

```
Standard mechanism patterns:
  - TWR (external identifier verification) → see mechanisms/twr-*.md
  - API call mediation → similar 1+N structure
  - Multi-platform schema translation → 1 main + N platform-specific submodules
```

### Step 3 · Multi-mode coverage

**What you'll do**: decide which modes your A3 Skill supports. Most A3 Skills support all of M1 / M2 / M3 / M4 / M7 / M8a / M8b.

**Why it matters**: A3 Skills with single-mode support are usually A2 mislabeled. The justification for A3 includes mode breadth.

**Reference**: `SKILL.md` § Hard Routing Decision Tree for the routing pattern.

**Common mistake**: hand-waving the routing tree ("user will say what they want"). No — the routing tree is concrete branches; document each.

**Time estimate**: 30 minutes.

### Step 4 · Workflows visual diagrams

**What you'll do**: produce `workflows/` files for each major mode. Use Mermaid syntax. Embed AP-56 / AP-58 protocols visually where relevant.

**Why it matters**: complex Skills need visual anchors. Code-only documentation gets lost in walls of text.

**Reference**: `compilers/how-to-build-workflows.md` for syntax conventions; `workflows/full-pipeline.md` as reference template.

**Common mistake**: a single mega-diagram with 20+ nodes. Split: overview diagram + zoom-in diagrams per stage.

**Time estimate**: 60-90 minutes for 4-6 workflow files.

### Step 5 · Produce a case study

**What you'll do**: create `examples/case-XX-{your-skill}/` with all six stages (background / analysis / execution / deliverables / evaluation / retrospective).

**Why it matters**: case studies are how the field accumulates knowledge. Your Skill alone helps you; your case study helps everyone.

**Reference**: `compilers/how-to-build-examples.md` for six-stage structure; `schemas/case-study.schema.md` for the schema.

**Common mistake**: writing 06-retrospective.md as all-praise. AP-53 case-level fires; case rejected. Write the honest reservations.

**Time estimate**: 90-120 minutes.

### Step 6 · Cross-domain dogfood

**What you'll do**: use your Skill on a problem GENUINELY different from the one that motivated its creation. Document what worked and what didn't.

**Why it matters**: the Carmack seat in L1 court asks "Has this been tested OUTSIDE the lab?". Cross-domain dogfooding is the answer.

**Reference**: `engines/e10-strategic-court.md` §Carmack seat.

**Common mistake**: skipping this step because "I designed it for X, so testing on X is enough". That's confirmation bias; cross-domain test is where surprises live.

**Time estimate**: 60-90 minutes.

### Step 7 · Final audit

**What you'll do**: run M4 Diagnose one more time with L1 strict mode. Aim for ≥ 91 SQS (Excellent tier).

**Why it matters**: 81-90 is Pass; 91+ is Excellent. The difference is craft — small refinements that compound into ship-worthy production quality.

**Reference**: `checklists/m4-audit-checklist.md` for the procedural barrier; `schemas/sqs-output.schema.md` for tier definitions.

**Common mistake**: stopping at 87. "Close enough" is the seductive enemy of Excellent. Push the final 4-5 points; they're where craftsmanship lives.

**Time estimate**: 30-60 minutes.

---

## §5 · Verification

```
You've completed this guide successfully if:

  ☐ A3 justification documented (passes architecture-decision-helper)
  ☐ mechanisms/ layer present with 1 main + N submodules
  ☐ Routing tree covers all supported modes explicitly
  ☐ workflows/ files exist for major modes (Mermaid diagrams)
  ☐ examples/case-XX-* with all 6 stages, honest retrospective
  ☐ Cross-domain dogfood completed; results documented in case study
  ☐ Final M4 SQS ≥ 91 (Excellent)
  ☐ Carmack seat (or domain-expert mobile) returns green or honest yellow
```

If any fail → identify which step needs revisiting.

---

## §6 · Beyond Expert

```
There is no "master tier" guide.

After expert tier, you contribute back:
  - Publish case studies (examples/case-XX-* with publishable scope)
  - Refine anti-pattern definitions based on field experience
  - Propose new architecture-gallery entries
  - Identify model-coverage shifts (AP-55 R2 longitudinal check)
  - Mentor others through beginner/intermediate stages

The Skill engineer who's truly past expert is the one whose
Skills help other engineers. That's the long game.
```

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：手册层 · playbooks/expert-guide　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Mechanism design help | → [`../compilers/how-to-build-mechanisms.md`](../compilers/how-to-build-mechanisms.md) |
| Workflow diagram help | → [`../compilers/how-to-build-workflows.md`](../compilers/how-to-build-workflows.md) |
| Case study schema | → [`../schemas/case-study.schema.md`](../schemas/case-study.schema.md) |
| Return to master control | → [`../SKILL.md`](../SKILL.md) |

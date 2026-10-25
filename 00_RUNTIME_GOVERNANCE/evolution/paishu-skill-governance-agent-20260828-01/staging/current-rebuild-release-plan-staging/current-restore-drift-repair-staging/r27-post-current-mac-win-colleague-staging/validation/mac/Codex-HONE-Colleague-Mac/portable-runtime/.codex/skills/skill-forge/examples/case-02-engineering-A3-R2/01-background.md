# Stage 01 · Background

> Context: who the user is, what they brought, what constrained the build.

---

## §1 · The User

```
Persona:        Backend engineering team lead
Team size:      5 engineers
Service count:  30+ internal microservices, ~12 external integrations
Doc state:      Inconsistent — some services have OpenAPI specs, some have
                Markdown docs, some have only inline code comments.
                External integrations reference URLs that change quarterly.
Pain point:     Documentation drifts from code. New team members spend
                their first week reverse-engineering by reading code.
                Quarterly integration updates require manual doc revisions
                across 8-15 files.
```

The team has the technical capability to build doc generation themselves. They engaged skill-forge because they wanted the audit + register + L1 governance layers that a hand-rolled solution would skip.

---

## §2 · Raw Material Provided

```
What the user brought:
  1. A methodology spec describing what "good API documentation" means
     for their team:
     - Endpoint name + verb + path
     - Auth requirements (always explicit)
     - Request schema (with examples)
     - Response schema (with examples for each status code)
     - Error cases (specific failure modes; not just "500 Internal")
     - Rate limits (if any)
     - Deprecation flags (if endpoint is sunset)
     - Linked services (other endpoints called downstream)

  2. 4 "exemplar" service docs they consider gold-standard

  3. 6 "current bad" service docs (mix of outdated, sparse, ambiguous)

  4. A list of external integration URLs (12 services) that need verified
     references in produced docs — this is the cross-domain requirement
     that forced TWR integration.

  5. Tooling constraints:
     - Output must be Markdown (consumed by team's existing static-site
       generator)
     - Code samples must be in TypeScript (team language)
     - No external API calls during generation (the Skill runs in CI;
       can't depend on third-party services being up)
```

The TWR requirement was the AP-55 C3 vote-trigger: this Skill MUST verify external URLs but cannot make live calls. The constraint shaped the entire architecture.

---

## §3 · Constraints

```
Time:        Standard tier; team allotted half a day for build + audit
Privacy:     Internal service names are sensitive; cannot appear in error
             messages exposed outside the team
Compliance:  Team has internal API standards; produced docs must reference
             the team's `api-style-guide.md` (verified link)
Tone:        R1 Engineering hard. R2 acceptable in architecture-decision
             callouts. R3/R4/R5 forbidden.
Determinism: Same OpenAPI input → same doc output. Two CI runs must produce
             byte-identical files (or the Skill is broken).
```

Determinism was non-negotiable. Engineering Skills that produce different output on identical input cause noise in version control and break diff-based code review.

---

## §4 · Why a Skill (Not a Prompt)

```
AP-55 pre-check:

R1 (frequency): Will run on every API change → MANY times per week → PASS
R2 (model coverage): Generic doc generation is partially model-able BUT:
   - The team's specific style guide (cross-reference to api-style-guide.md)
   - The external URL verification (TWR layer)
   - The determinism requirement
   ... combined push this past 80% model coverage. → PASS

C1 (commitment ≤ 200 words): ~290 words → NO (large commitment)
C2 (engines < 3): need at least 5 → NO
C3 (no cross-domain): NO — external URL verification IS cross-domain → NO

Vote: 0/3 yes → STAY at original tier estimate (no downgrade)
Direction: A3 with TWR mechanism. 9 engines.
```

Unlike Case-01, AP-55 confirmed (didn't downgrade) the heavy build here.
This is what AP-55 looks like in the "yes-keep" direction — not every
case downgrades.

---

## §5 · Expected Deliverable Shape

```
At kickoff, projection:
  - A3 architectural Skill (9 engines)
  - mechanisms/twr-* for external URL verification
  - Engineering-paradigm pattern: parse → transform → validate → emit
  - R1 register strict (R5 banned hard)
  - CI-friendly: pure Python via skill-forge scripts; no network calls
  - Output: Markdown matching team's static-site format
  - SQS target: ≥ 91 (Excellent — team explicitly wanted Pro tier output)
```

The Pro-tier target was the user's explicit request. They wanted the audit ceremony, not despite it.

---

**Version**: v1.0 · Genesis Edition · 2026-05
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：范例层 · examples/case-02-engineering-A3-R2/01-background　|　回主控校准 → SKILL.md
> 契约回执：本节已读 → 跟下一步

| 当前处境 Your Context | 下一步 Next |
|--------------|-----------|
| Continue the walkthrough | → [`./02-analysis.md`](./02-analysis.md) |
| Skip to TWR integration | → [`./03-execution.md`](./03-execution.md) §4 |
| Return to case index | → [`./README.md`](./README.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |

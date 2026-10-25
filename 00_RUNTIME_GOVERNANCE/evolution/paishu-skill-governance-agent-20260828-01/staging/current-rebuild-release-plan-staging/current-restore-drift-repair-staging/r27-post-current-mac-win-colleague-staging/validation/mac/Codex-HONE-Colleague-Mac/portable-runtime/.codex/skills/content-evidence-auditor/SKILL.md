---
name: content-evidence-auditor
description: >-
  Audit claims, quotations, numbers, examples, sources, freshness, and uncertainty in
  public-facing articles, reports, proposals, scripts, decks, policy drafts, and marketing
  content before release. Use when a draft needs a claim ledger, source map, release
  decision, blocker list, or evidence-preserving corrections. Operate as a support-only
  quality gate; do not replace legal, medical, financial, security, or subject-matter
  review, invent citations, or produce a competing final artifact.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Content Evidence Auditor

Turn a draft into an auditable set of claims and release decisions. Preserve persuasive
force only where the available evidence supports it.

## Ownership boundary

This Skill owns evidence judgment for content. The current writing, office, legal, or
strategy Skill remains the single user-facing final-delivery owner.

Use this Skill when:

- a draft contains current facts, figures, quotations, comparisons, or causal claims;
- a public artifact needs source mapping before publication;
- an editor must know which claims can stay, must be qualified, or must be removed;
- evidence has changed since the draft was written;
- a generated draft may contain plausible but unsupported details.

Do not activate for spelling-only review, private brainstorming with no factual stakes, or
generic rewriting where claim verification would not change the result.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `PRECHECK` | Before drafting or research | evidence requirements and source plan |
| `AUDIT` | A draft and sources exist | claim ledger plus release decision |
| `REFRESH` | Time-sensitive evidence may be stale | freshness and replacement-source review |
| `HANDOFF` | Another owner needs bounded corrections | evidence calibration packet |

## Required references

Read [output-contract.md](references/output-contract.md) before returning a structured
audit. Read [source-attribution.md](references/source-attribution.md) for provenance or
redistribution questions.

## Workflow

### 1. Lock the artifact and scope

Record the exact draft version, audience, channel, jurisdiction where relevant, intended
release date, risk tolerance, and source set. Do not audit a moving draft without a version
or content hash when the decision is consequential.

### 2. Atomize material claims

Split compound sentences into independently testable claims. Assign each claim:

- stable ID and exact excerpt;
- type: fact, quotation, interpretation, recommendation, or illustrative example;
- risk: low, medium, or high;
- whether freshness, jurisdiction, attribution, or exact wording matters;
- source IDs and the location within each source.

Treat implied guarantees, superlatives, rankings, testimonials, case outcomes, before/after
statements, and visuals with factual meaning as claims even when they are not written as
formal assertions.

### 3. Evaluate source fitness

Prefer sources in this order when appropriate:

1. primary evidence and original records;
2. current official documentation, laws, filings, standards, or datasets;
3. the user's approved internal source;
4. high-quality secondary synthesis;
5. commentary only when the claim is explicitly commentary.

For current, legal, medical, financial, policy, compliance, product, or standard-sensitive
claims, verify live against authoritative sources. Record the source date and last-checked
date. A search result snippet is not evidence.

### 4. Assign one verdict per claim

Use only:

- `supported`: source directly supports the wording and scope;
- `qualified`: a narrower statement is supportable;
- `unsupported`: available evidence does not support it;
- `unverifiable`: a reasonable verification path is unavailable;
- `not-applicable`: opinion, recommendation, or clearly labeled fiction that does not
  masquerade as fact.

Do not convert absence of evidence into proof of falsehood. Do not use several weak sources
to simulate one strong source.

### 5. Check evidence-to-wording fit

Inspect scope, population, timeframe, geography, measurement, causal language, certainty,
and attribution. Flag:

- correlation written as causation;
- one case written as a general rule;
- relative change without baseline;
- outdated figures or policies;
- quotation drift or missing context;
- source title cited while the underlying passage says something narrower;
- invented specifics inside examples or customer stories;
- claims embedded in charts, captions, headlines, footnotes, and CTA text.

### 6. Make the release decision

| Decision | Condition |
|---|---|
| `pass` | all material claims are supported, qualified, or not-applicable; no blockers remain |
| `revise` | bounded wording or sourcing changes can resolve the issues |
| `block` | high-risk unsupported claims, unverifiable material assertions, fabricated evidence, or missing required review remain |

High-risk domain conclusions still require the appropriate expert even if sources exist.

### 7. Return bounded corrections

For each non-passing claim, give the smallest defensible action:

- replacement wording;
- qualification or uncertainty label;
- source needed;
- deletion;
- escalation to a domain owner.

Do not silently rewrite unrelated style. The primary artifact owner integrates corrections
and delivers the one final artifact.

## Delivery

Lead with blockers and the release decision. Then provide:

1. artifact identity and scope;
2. source register;
3. claim ledger;
4. exact replacement wording or action;
5. unresolved questions and required expert review;
6. freshness date and recheck trigger.

Validate a JSON audit with:

```bash
python3 scripts/validate_evidence_audit.py evidence-audit.json
```

## Quality gate

- Every material factual or quoted claim has a stable ID.
- Source links resolve to registered source IDs and include usable references.
- Current claims have a recorded last-checked date.
- Verdicts distinguish unsupported from unverifiable.
- A `pass` decision contains no blocker or unresolved material claim.
- Corrections preserve uncertainty and do not expand source scope.
- No citation, quotation, statistic, testimonial, or case detail is invented.
- The primary content owner retains final-delivery ownership.


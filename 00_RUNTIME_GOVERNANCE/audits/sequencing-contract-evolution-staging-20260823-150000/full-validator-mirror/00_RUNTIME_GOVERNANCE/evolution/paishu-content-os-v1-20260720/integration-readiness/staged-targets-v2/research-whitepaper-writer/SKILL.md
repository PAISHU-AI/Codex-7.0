---
name: research-whitepaper-writer
description: >-
  Design, draft, review, refresh, and hand off evidence-led whitepapers, research reports,
  position papers, and formal insight publications from a bounded research question. Use
  when a deliverable needs a research protocol, source and claim matrix, explicit methods,
  data lineage, figures, limitations, executive summary, citations, and named review gates.
  Do not use for generic long-form copy, unsupported thought leadership, fabricated primary
  research, statistical analysis without data, or layout-only document production.
metadata:
  version: "1.0.0"
  author: "PAISHU"
  active_route: "PAISHU Source Route"
---

# Research Whitepaper Writer

Build a decision-useful whitepaper whose conclusions can be traced to sources, methods,
data, and review evidence. Keep persuasion inside the limits of the research record.

## Ownership boundary

This Skill owns the research architecture and integrated whitepaper manuscript. It does not
own unsupported marketing claims, raw statistical computation, legal conclusions, visual
layout, presentation export, or remote publication.

| Need | Owner |
|---|---|
| Research question, evidence matrix, synthesis, manuscript | `research-whitepaper-writer` |
| Claim-level source and freshness audit | `content-evidence-auditor` as support |
| Statistical analysis and chart computation | the selected data-analysis Skill |
| Generic long-form prose outside a research contract | `master-voice-writer` |
| Document styling, PDF, or deck production | the matching Office / Creative owner |

Keep one user-facing final-delivery owner. A support audit returns bounded corrections to
this Skill rather than a competing manuscript.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `SCOPE` | The research question or decision is not yet stable | research charter and gaps |
| `EVIDENCE-MAP` | Sources exist but synthesis has not started | evidence and claim matrix |
| `DRAFT` | A governed source set is ready | complete manuscript packet |
| `REVIEW` | A draft needs methodological and editorial challenge | findings and revisions |
| `REFRESH` | Sources, data, or policy may have changed | change set and new version |
| `HANDOFF` | Another owner will format or publish | bounded production packet |

Choose one primary mode. Do not claim a completed study when only a desk-research draft
exists.

## Required references

Read [output-contract.md](references/output-contract.md) before returning a structured
whitepaper packet. Read [source-attribution.md](references/source-attribution.md) for
provenance or redistribution questions.

## Workflow

### 1. Lock the research charter

Record the research question, decision to support, audience, scope, market or jurisdiction,
time boundary, publication purpose, required confidence, authorship, and approval owner.
Separate what the paper will answer from adjacent questions it will not answer.

If primary research is requested, lock the approved protocol, participant rights, sampling,
instrument, and data owner before treating any response as research evidence.

### 2. Define the evidence protocol

Declare source types, inclusion and exclusion criteria, freshness threshold, search or
collection method, conflict policy, and stopping rule. Distinguish:

- primary records and original datasets;
- official standards, filings, laws, or documentation;
- approved internal research;
- high-quality secondary synthesis;
- commentary or hypothesis.

Do not present a search snippet, generated summary, or unsourced interview recollection as
evidence.

### 3. Build the source and claim matrix

Give every source and material claim a stable ID. For each source, record owner, date,
reference, method, population or scope, rights, and limitations. For each claim, record the
exact proposed wording, source IDs, confidence, counterevidence, and manuscript section.

Use `content-evidence-auditor` when current, comparative, legal, medical, financial, policy,
or performance claims materially affect release readiness.

### 4. Make methods and data lineage explicit

State whether the work is desk research, qualitative synthesis, survey, experiment,
observational analysis, case comparison, or another approved method. Record transformations,
definitions, denominators, missing data, exclusions, and limitations. Never invent sample
sizes, interviews, calculations, or collection steps.

### 5. Design the argument before prose

Create a section map that connects the research question to findings, counterevidence,
implications, and limits. Typical sections are:

1. executive summary;
2. question and scope;
3. method and evidence base;
4. findings;
5. implications or recommendations;
6. limitations and open questions;
7. conclusion;
8. sources and appendices.

The executive summary may compress the paper but cannot strengthen its certainty.

### 6. Synthesize without laundering uncertainty

Compare sources by method, date, population, and scope. Separate observation, inference,
interpretation, and recommendation. Preserve disagreement and negative evidence. Use narrow
language when sources support only a narrow population, geography, or timeframe.

### 7. Govern figures and tables

For every figure or table, record source data, calculation, unit, timeframe, caption, and
accessibility text. Verify totals, denominators, axis meaning, and rounding. A decorative
chart cannot substitute for evidence, and a visual correlation cannot be written as cause.

### 8. Draft the manuscript

Write for the declared audience while keeping claim IDs traceable during review. Define
terms before using them, keep terminology stable, place caveats near the affected claim,
and make recommendations proportional to evidence strength. Do not hide methodology or
limitations in an appendix when they change interpretation.

### 9. Run ordered review gates

Apply evidence, methodology, subject-matter, rights or compliance where applicable,
editorial, accessibility, and production reviews. Record reviewer, version, decision,
conditions, and evidence. Material edits invalidate the affected gate.

### 10. Version and hand off

Lock the manuscript version, source register, figures, appendices, unresolved questions,
approval state, and refresh trigger. Formatting and publication owners receive the exact
approved packet, not an editable draft with mixed review states.

## Delivery

Return:

1. research charter and scope exclusions;
2. evidence protocol and source register;
3. claim matrix and counterevidence;
4. methodology and limitations;
5. manuscript with figure and table register;
6. review decisions and unresolved questions;
7. version, approval state, and refresh trigger;
8. formatting or publication handoff.

Validate a JSON packet with:

```bash
python3 scripts/validate_whitepaper_packet.py whitepaper-packet.json
```

## Quality gate

- The research question, decision, audience, scope, and timeframe are explicit.
- Every material claim links to registered sources and retains uncertainty.
- Methods describe what actually occurred; no study, sample, or calculation is invented.
- Figures expose source data, units, timeframe, and calculation.
- Executive summary, findings, and recommendations do not exceed source strength.
- Limitations and material counterevidence remain visible.
- Ready status has passed evidence, subject-matter, and editorial review gates.
- Formatting or publication does not change the approved research meaning.

## PAISHU Content OS controlled support hook

<!-- PAISHU-CONTENT-OS-INTEGRATION:vertical:v1:research.whitepaper -->
This Skill is the single final owner for `research.whitepaper`. After the host has selected `research-whitepaper-writer` as that owner, use `$paishu-content-production-engine` only for an explicit PAISHU Content OS request or a host-controlled system-level support pass.

Compile `paishu-content-job/v1` with `vertical_id=research.whitepaper`, `primary_owner=research-whitepaper-writer`, and `single_final_owner=true`. Accept only `paishu-content-engine-result/v1` whose `primary_owner` and `return_to.owner_skill` both equal `research-whitepaper-writer` and whose `engine_user_visible_final_allowed` is `false`. This vertical validates the returned invariants and emits the only user-visible final.

Do not use registry presence as proof of invocation, do not let the engine select or dispatch a vertical, and do not invoke the engine for simple one-off work that does not meet the controlled support gate.


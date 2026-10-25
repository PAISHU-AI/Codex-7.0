---
name: mvp-slice-builder
description: >-
  Turn a vague product idea, PRD, meeting note, or stale prototype plan into the
  smallest buildable and testable MVP slice, then implement that slice when the user
  asks for a runnable prototype. Use for MVPs, proofs of concept, demos, AI features,
  internal tools, and workflow prototypes that need an eval-first brief, now/next/later
  scope, or red-blue failure controls. Do not use for production ownership and launch
  lifecycle (use agent-product-delivery-lead), multi-session engineering roadmaps (use
  blueprint), or a clearly scoped implementation that is already ready to build.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
  source_lineage: "Rewritten from reviewed mvp-builder and prototype-war-room inputs"
---

# MVP Slice Builder

Convert ambiguity into one vertical slice that can prove or disprove the product thesis.
The output is not automatically a production release. Keep speed, evidence, and risk in
balance.

## Core contract

1. Identify the next important truth to learn.
2. Define success, failure, and protected constraints before implementation.
3. Select the cheapest prototype surface that can answer that question.
4. Build one end-to-end slice when implementation is requested.
5. Verify against the declared evals and report what remains uncertain.

Never claim a prototype is validated without running its evals. Never weaken security,
privacy, authorization, or data-integrity controls merely because the work is called an
MVP.

## Modes

| Mode | Use when | Deliverable |
|---|---|---|
| `FRAME` | Idea is vague; user wants scope or direction | Normalized brief + assumptions + riskiest hypothesis |
| `SLICE` | User wants a build-ready MVP cut | Brief + vertical slice + eval suite + now/next/later |
| `BUILD` | User asks for a runnable prototype | `SLICE` output + implemented artifact + verification |
| `RED-BLUE` | Money, approvals, customer data, agents, webhooks, or side effects are involved | Slice + attack paths + controls + containment and rollback evals |
| `REFRESH` | Old prompts, wrappers, or workarounds may be obsolete | Keep/delete/collapse decision + rerun evals |

Default to `BUILD` only when the user asks to make, implement, or deliver a runnable
artifact. Otherwise use `SLICE`.

## Input frame

Extract from available material before asking questions:

- target user and painful workflow;
- trigger and desired visible success moment;
- product thesis and proof-of-value metric;
- delivery surface, integrations, constraints, and non-goals;
- irreversible side effects, sensitive data, authorization needs, and main risks.

Ask at most two questions, and only when the answer materially changes safety, scope, or
the prototype surface. Mark inferred fields as assumptions.

For large `.md`, `.txt`, `.json`, `.docx`, `.skill`, or `.zip` inputs, use:

```bash
python3 scripts/mvp_slice.py SOURCE --mode slice --format json --output packet.json
python3 scripts/validate_packet.py packet.json
```

The ingest script is an accelerator, not the final judge. Review extracted fields before
building.

## Risk tiers

### R0 - disposable local proof

- Local-only, fake/non-sensitive data, no external side effects.
- Authentication may be omitted if it is irrelevant to the hypothesis.
- Still provide visible errors, bounded input, and no client-side secrets.

### R1 - shared demo or external API

- Use server-side or approved platform gateways for API credentials.
- Add input validation, actionable errors, basic abuse/rate boundaries, and data handling
  notes.
- Do not embed provider keys, tokens, or fixed obsolete model IDs in browser code.

### R2 - customer data, money, approvals, automation, or production-like side effects

- Use `RED-BLUE` mode.
- Require authorization, human approval where appropriate, idempotency, trace IDs,
  audit evidence, timeout/retry policy, safe failure, containment, and rollback.
- Hand production release ownership to `agent-product-delivery-lead`.

## Workflow

### 1. Frame the thesis

Write one sentence:

```text
For [user] at [painful moment], the slice enables [job] so that [observable value].
```

Name the riskiest assumption and the cheapest evidence that could falsify it.

### 2. Define evals first

Declare:

- 2-5 success cases;
- at least 1 failure case;
- at least 1 edge case;
- protected constraints that must not regress;
- measurable pass/fail criteria and evidence source.

Avoid vague criteria such as "looks good" or "works well".

### 3. Choose the cheapest valid surface

| Main uncertainty | Preferred surface |
|---|---|
| Direction or stakeholder alignment | Markdown packet |
| Sequence and comprehension | Clickable wireframe or storyboard |
| Rules, scoring, or operations | Spreadsheet |
| Integration contract | Payload example + local stub |
| Real interaction | Small app scaffold |
| Agent or automation safety | Red-blue matrix + bounded executable harness |

Use the repository's existing stack and patterns when a project already exists. Do not
replace a working stack merely to make the MVP smaller.

### 4. Cut one vertical slice

The slice must include entry, core action, visible result, and evidence. Separate scope:

- `now`: required to test the thesis;
- `next`: earned only after the first eval;
- `later`: scale, breadth, and optimization;
- `not_now`: attractive work that does not test the thesis.

### 5. Build when requested

Inspect the real workspace first. Implement the smallest coherent end-to-end path, with
focused tests proportional to risk. Mock external systems only when the mock still tests
the target uncertainty, and label all mocks clearly.

### 6. Verify and decide

Run the declared evals. Report:

- passed, failed, and not-run cases;
- evidence paths or commands;
- observed risks and assumptions;
- decision: iterate, pivot, stop, or hand off for production delivery.

No test run means `not-run`, never `passed`.

## Red-blue controls

For R2 work, read `references/risk-gates.md`. Rank concrete failure paths by blast
radius, likelihood, detectability, and recoverability. Distinguish:

- `blocked`: failure never crosses the trust boundary;
- `degraded`: impact is contained and visible;
- `escaped`: unsafe behavior continues or reports false success;
- `recovered`: known-good state is restored with evidence.

## Routing boundaries

| Need | Route |
|---|---|
| Small MVP hypothesis, evals, and one vertical prototype slice | `mvp-slice-builder` |
| End-to-end Agent product ownership through authorized release and iteration | `agent-product-delivery-lead` |
| Multi-session/multi-PR roadmap with dependency graph | `blueprint` |
| Break an existing clear spec into implementation tasks | `planning-and-task-breakdown` |
| Optimize an existing skill/prompt against scored tasks | `skill-optimizer-loop` |
| Security review or threat model beyond prototype controls | matching security skill |

Do not run multiple overlapping planning skills unless the handoff boundary is explicit.

## Output contract

Return only the sections relevant to the selected mode:

1. `One-line thesis`
2. `Normalized brief`
3. `Assumptions and open risks`
4. `Mainline MVP slice`
5. `Eval suite`
6. `Now / next / later / not now`
7. `Implementation and verification` (`BUILD` only)
8. `Red-blue controls` (`RED-BLUE` only)
9. `Decision and next 48 hours`

## Final gate

- Trigger and boundary match this skill.
- Risk tier is stated.
- Evals were defined before implementation.
- No browser-side secret or provider-specific unsafe template was introduced.
- No security or reliability control was skipped solely because this is an MVP.
- Extracted source content was size-bounded and secret-redacted.
- The prototype is runnable when `BUILD` was requested.
- Verification distinguishes passed, failed, and not-run.
- Standard JSON packets pass `scripts/validate_packet.py`.

## Progressive loading

- Read `references/workflows.md` for detailed mode outputs.
- Read `references/risk-gates.md` for R1/R2 work.
- Read `references/source-safety.md` before changing ingest behavior.
- Read `schemas/packet.schema.md` when generating machine-readable packets.

---

**<UserName>** | Copyright 2026. Internal reusable skill asset.

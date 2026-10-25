---
name: domain-modeling-workbench
description: "Sharpen domain terminology and translate it into deep, testable module boundaries with small interfaces and explicit seams. Use for domain modeling, ubiquitous language, glossary alignment, bounded-context clarification, module or API boundary design, abstraction review, or when conflicting terms and shallow pass-through modules block architecture or refactoring decisions. 触发词：领域建模、统一语言、术语表、限界上下文、模块边界、深模块、接口设计。"
---

# Domain Modeling Workbench

## Purpose

Resolve ambiguous domain language before it hardens into code, then turn the clarified model into deep modules with small, stable interfaces. Ground every conclusion in project evidence and preserve the project's existing documentation authority.

## Workflow

### 1. Load the project's authority

- Read the project rules, project-memory entrypoint, related architecture or domain docs, existing glossary, ADRs, and the relevant code.
- Reuse the project's established documentation paths. Do not create `CONTEXT.md`, a second glossary, or another authority layer unless the user explicitly selects that convention.
- State the decision being made, the affected domain, and what is out of scope.

### 2. Sharpen the language

For each overloaded, vague, or conflicting term:

1. State the observed meanings.
2. Propose one canonical term and a precise definition.
3. List nearby concepts that must remain distinct.
4. Name allowed aliases only when they do not erase an important distinction.
5. Mark unresolved terms instead of guessing.

Prefer the project's established vocabulary over imported terminology. If this skill's words such as `module`, `interface`, `seam`, or `adapter` conflict with local language, map the concepts rather than renaming the project.

### 3. Stress-test with scenarios

- Create concrete happy-path, edge-case, failure, lifecycle, permission, and concurrency scenarios as relevant.
- Use scenarios to expose hidden invariants, ownership boundaries, state transitions, and ambiguous relationships.
- Ask the user only for decisions; discover factual answers from files, code, tests, and available tools.
- Stop and surface contradictions when the user's stated model and the implementation disagree.

### 4. Check the code reality

Trace each important concept through the smallest useful set of evidence:

- types, schemas, entities, and value objects;
- APIs, commands, events, and persistence;
- names at call sites and integration boundaries;
- tests that encode the expected behavior;
- existing decisions and migration constraints.

Classify each mismatch as terminology drift, behavior drift, missing rule, or intentional legacy compatibility. Do not invent new behavior to make the model look consistent.

### 5. Shape deep modules

For each candidate module, define:

- the outcome it owns;
- its callers and responsibilities it hides;
- the smallest useful interface, including invariants, error modes, ordering, configuration, and performance expectations;
- the seam where behavior can vary;
- concrete adapters only for variation that exists now or is explicitly required;
- the tests that can verify behavior through the public interface.

Apply these checks:

- **Leverage:** callers receive substantial behavior for a small amount of interface knowledge.
- **Locality:** related policy, change, and verification stay together instead of leaking across callers.
- **Deletion test:** removing the module would force meaningful complexity back into multiple callers; otherwise it may be a pass-through wrapper.
- **Test-surface test:** callers and tests can use the same public seam without reaching through the abstraction.
- **Variation test:** do not create an adapter seam for a purely hypothetical second implementation.

When the choice is consequential, present at least two materially different interface shapes and compare them on leverage, locality, coupling, testability, migration cost, and reversibility.

### 6. Record only durable decisions

- Update an existing glossary or project-memory document only when a term is resolved and future work will reuse it.
- Propose an ADR only when the decision is hard to reverse, surprising without context, and based on a genuine trade-off.
- Follow the project's own memory, evidence, index, and validation rules for every write.
- Keep analysis-only requests read-only.

### 7. Verify the result

- Re-read the proposed vocabulary against representative code and scenarios.
- Confirm every module has one clear responsibility and a caller-facing interface.
- Confirm no new parallel authority, unexplained terminology, or speculative abstraction was introduced.
- Run relevant tests, type checks, architecture checks, or documentation audits when files changed.
- Report unresolved contradictions and assumptions explicitly.

## Safety Boundaries

- Do not edit `AGENTS.md`, create issue-tracker configuration, publish tickets, commit changes, or modify remote resources unless the user explicitly requests that action.
- Do not overwrite an existing glossary, ADR system, or project-memory structure with the upstream source convention.
- Do not force a refactor merely because the current code uses different vocabulary; separate analysis, documentation, migration, and implementation decisions.
- Do not treat a proposed domain model as verified until code or user evidence supports it.

## Output Contract

Return the smallest useful artifact for the request, using these sections when applicable:

1. Decision scope
2. Canonical vocabulary and unresolved terms
3. Scenario findings and contradictions
4. Proposed module and interface map
5. Alternatives and trade-offs
6. Files or records updated
7. Validation and remaining risks

## Provenance

Read [references/source-attribution.md](references/source-attribution.md) only when auditing provenance, adapting this workflow, or preparing redistribution.

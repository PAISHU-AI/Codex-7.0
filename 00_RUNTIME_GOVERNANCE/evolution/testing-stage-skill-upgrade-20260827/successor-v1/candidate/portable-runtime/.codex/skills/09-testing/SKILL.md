---
name: testing
description: Author, repair, and assess focused software tests from observable behavior and risk. Use for unit, integration, contract, boundary, error, or regression coverage; use qa-pro when a testing stage needs impact selection, dependency ordering, batching, retries, and a unified execution receipt.
---

# Testing

Create the smallest test change that proves the intended behavior or prevents a known regression. This Skill is a test-authoring and test-repair subordinate; it does not coordinate release readiness, production acceptance, or multi-suite execution.

## Workflow

1. Discover the repository's existing framework, test locations, naming conventions, fixtures, isolation strategy, and inert command definitions. Do not invent a framework or replace established conventions without evidence.
2. Define the observable behavior and rank the risk: security or data integrity, user-visible behavior, boundary contracts, prior regressions, then complex branches.
3. Build a behavior matrix with normal, error, boundary, and regression cases. Omit a lane only with a written reason.
4. Map contract seams: caller/callee boundary, inputs, outputs, state changes, failure behavior, and side effects. Mock at the seam, never the behavior being proved.
5. Author or repair the narrowest tests. Keep external effects isolated, fixtures minimal, and assertions deterministic.
6. Run the narrowest relevant test first. Broaden only when the narrow result passes or when diagnosis requires a related suite.
7. Report coverage delta as measured, estimated, unavailable, or not applicable. Never convert test count into a coverage claim.
8. List untestable or unverified risks with the missing dependency, evidence, or authority.

## Required Output

Return:

- `behavior_and_risk_targets`
- `contract_seam_map`
- `cases`: normal, error, boundary, regression
- `test_artifacts`
- `commands_as_inert_token_arrays`
- `results`
- `coverage_delta`
- `untestable_or_unverified`
- `handoff`: `qa-pro` only when testing-stage orchestration is needed

## Boundaries

- Hand browser journey execution to `e2e-testing` or `webapp-testing-pro`.
- Hand performance measurement to `performance`.
- `tdd-pro` retains red-green-refactor workflow ownership.
- Hand production readiness to `production-audit`.
- Hand project-memory consistency to `project-assistant`.
- Never fabricate command results, coverage, or environment availability.

For the detailed artifact shape, read [references/test-design-contract.md](references/test-design-contract.md).

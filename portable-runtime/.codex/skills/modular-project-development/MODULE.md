# modular-project-development module

## Responsibility

Own deterministic, read-only project structure checks for changed, baseline,
explicit partial, and full-source scopes.

## Public Interface

`scripts/check-modules.mjs` and the invocation contract documented by
`SKILL.md`.

## Dependencies

Node.js standard library and optional project-local `.paishu-modules.json` or
`MODULE.md` evidence. No network or third-party package is required.

## Validation

Run `node --test tests/check-modules.test.mjs`, then exercise the checker with
`--all --require-modules` against this Skill root.

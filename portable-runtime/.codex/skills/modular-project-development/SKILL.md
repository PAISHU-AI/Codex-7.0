---
name: modular-project-development
description: Inspect and enforce maintainable project module boundaries during code delivery. Use when adding a module, changing a business boundary or public entrypoint, restructuring directories, or running the required pre-delivery module and 1000-line checks. Do not invoke for prose-only edits or unrelated one-line code fixes unless project rules explicitly require the checker.
---

# Modular Project Development

Preserve the project's existing stack and organize code by cohesive business
responsibility. Add an abstraction only for real reuse, policy ownership, or an
independent change axis. Keep UI or transport adapters, business rules, and
storage boundaries clear without forcing a layered architecture onto small
features.

## Before changing code

1. Read the project rules, relevant entrypoints, callers, tests, and existing
   module documentation.
2. For a non-Git project or when isolating this task from existing changes,
   capture a root-bound baseline before editing:

   ```sh
   node <skill>/scripts/check-modules.mjs --root <project> --snapshot <baseline.json>
   ```

3. Define the affected responsibility, public surface, dependencies, reverse
   dependents, error behavior, and validation evidence before adding a module
   or moving a boundary.

## Module evidence

For a new module or a changed business boundary, maintain a `MODULE.md` at the
module root with these headings:

- `## Responsibility`
- `## Public Interface`
- `## Dependencies`
- `## Validation`

The checker walks upward from each changed source file to find this evidence.
When `.paishu-modules.json` exists at the project root, it also validates module
roots, declared dependencies, cycles, and reverse-dependent validation entries.
Read [references/module-registry.md](references/module-registry.md) before
creating or changing that registry.

## Delivery check

Use exactly one complete change source:

```sh
# Git root: includes tracked, staged, unstaged, untracked, deleted and renamed paths.
node <skill>/scripts/check-modules.mjs --root <project> --changed

# Non-Git or isolated task: compare with the pre-edit root-bound snapshot.
node <skill>/scripts/check-modules.mjs --root <project> --baseline <baseline.json>

# No reliable baseline: inspect every self-maintained source file.
node <skill>/scripts/check-modules.mjs --root <project> --all
```

Add `--require-modules` when a module, business boundary, public entrypoint, or
module dependency changed. `--files` is a caller-supplied partial scope and is
reported as incomplete; do not use it as the sole final acceptance evidence.

The checker blocks changed self-maintained source files above 1000 physical
lines. Generated or third-party files require an explicit exclusion in
`.paishu-modules.json`; compact formatting is not an acceptable workaround.

Review the JSON or human report. Resolve every error, then run behavior tests,
language checks, and carrier-specific validation appropriate to the actual
change. A clean module report does not prove runtime behavior or authorize a
release.

## Sources

Read [references/source-attribution.md](references/source-attribution.md) when
reviewing provenance, licensing, or redistribution.

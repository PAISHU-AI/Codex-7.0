# Source Attribution and Adaptation Boundary

Read when auditing provenance, changing the adaptation boundary, or preparing this skill for redistribution.

## Upstream

- Repository: `https://github.com/mattpocock/skills`
- Reviewed commit: `9603c1cc8118d08bc1b3bf34cf714f62178dea3b`
- Reviewed on: `2026-07-16`
- Source skills: `skills/engineering/domain-modeling/` and `skills/engineering/codebase-design/`
- Upstream license: MIT; retain the adjacent `LICENSE` file in copies or substantial portions.

## Retained mechanisms

- Sharpen ambiguous terminology with concrete scenarios.
- Compare stated domain behavior with the code reality.
- Record glossary entries inline only after a term is resolved.
- Use ADRs sparingly for consequential trade-offs.
- Prefer deep modules, small interfaces, clean seams, and interface-level testing.
- Evaluate abstractions with leverage, locality, deletion, variation, and test-surface checks.

## <UserName> adaptation

- Preserve the host project's existing memory, glossary, ADR, and evidence authority.
- Treat `CONTEXT.md` as an optional project convention rather than a mandatory new file.
- Remove dependencies on Matt Pocock's setup skill, issue-tracker configuration, routing skill, and subagent orchestration.
- Require explicit authority for `AGENTS.md` edits, remote issue operations, Git commits, and implementation work.
- Keep the trigger narrow enough to complement architecture-review and refactoring skills instead of competing with them.

## Excluded upstream behavior

- No automatic `AGENTS.md` or `CLAUDE.md` modification.
- No automatic issue, label, assignment, branch, or commit operations.
- No mandatory parallel-agent workflow.
- No imported router or second source-of-truth hierarchy.

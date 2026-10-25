---
name: runtime-automation-scripting
description: Use when a user asks to create, repair, or automate an executable runtime script for cleanup, scheduling, services, files, processes, jobs, backups, migrations, health checks, or operational tasks.
---

# Runtime Automation Scripting

## Core Rule

The user supplies the task and desired outcome. First inspect the real runtime, then choose the language, scheduler, interface, and verification method yourself. Do not ask the user to choose a shell, runtime, or scheduler. When the target cannot be discovered, deliver a parameterized safe script and an unenabled scheduler definition instead of asking for technical choices.

## Workflow

1. Inspect the repository, existing scripts, service manager, OS, dependency manifest, and target paths. Reuse existing conventions and avoid adding dependencies.
2. Choose Bash/Zsh for host-tool orchestration, Python for structured/cross-platform state, and Node.js only when the project already runs on Node. Prefer the project's existing runtime over a new one.
3. Write an explicit task contract: inputs, bounded targets, success condition, idempotent behavior, logs, exit codes, timeout/retry policy, and rollback or failure behavior.
4. For any mutation, provide `--dry-run` and `--apply`; default to dry-run. Validate paths before deletion, overwrite, restart, or network action. Never silently enable cron, launchd, systemd, cloud jobs, or production mutations.
5. Run `scripts/validate_runtime_script.py <script>`; then run the script's safe path against a representative local fixture. Enable or execute high-impact external changes only with explicit authorization.

## Default Contract

| Need | Default |
|---|---|
| Mutating action | `--dry-run` by default; `--apply` to mutate |
| Repeated invocation | idempotent result; no duplicate scheduler/service state |
| Filesystem scope | absolute or resolved bounded target; reject empty, root, or ambiguous targets |
| Concurrency | lock or single-flight guard when overlapping runs can corrupt state |
| Failures | nonzero exit, actionable stderr, cleanup through trap/finally |
| Secrets | environment or approved secret store; never hardcode or print |
| Scheduler | create a declarative unit/config only when scheduling is in scope; activate only with authorization |

## Decision Boundaries

Use [references/runtime-decision-contract.md](references/runtime-decision-contract.md) when selecting runtime, service manager, scheduling, retries, locking, or a destructive boundary.

If a target cannot be discovered, expose it as a required runtime parameter or configuration value with a safe default/no-op dry-run; do not turn it into a technical design question for the user. A request to “write a script” authorizes writing and safe local validation, not activating external schedules or changing production state. Obtain explicit authorization only before activation against a real high-impact target.

## Example

Request: “每天清理 7 天前的缓存，完成后重启 worker。”

Inspect the service and existing scripts first. Select the existing project runtime, implement a bounded cache path, retention calculation, lock, health check, `--dry-run`/`--apply`, and a scheduler definition appropriate to the host. Validate it locally; ask before enabling the schedule or restarting a real production worker.

## Never Do

- Do not transfer language, platform, scheduler, or implementation decisions back to the user.
- Do not use remote-shell pipes, unbounded globs, or destructive commands without path guards.
- Do not hide side effects behind a “test” command or make `--dry-run` mutate state.
- Do not use a successful syntax check as the only verification.

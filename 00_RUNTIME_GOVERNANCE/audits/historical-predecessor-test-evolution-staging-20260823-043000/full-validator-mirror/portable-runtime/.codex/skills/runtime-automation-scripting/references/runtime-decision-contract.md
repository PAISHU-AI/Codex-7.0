# Runtime Decision Contract

Read this before implementing a runtime script whose host, side effect, scheduling, or service behavior is non-trivial.

## Choose the Runtime

| Evidence | Choice |
|---|---|
| Existing shell scripts, launchd/systemd/cron, OS commands | Bash or Zsh |
| Structured state, portable filesystem logic, standard-library fit | Python |
| Existing `package.json`, Node services, project CLIs | Node.js |
| Existing project utility covers the task | Extend it instead of creating another entry point |

Do not introduce a runtime or package manager solely for a small automation task.

If project inspection cannot identify a target path, service, or schedule, produce a parameterized safe script with validation and dry-run defaults. Leave activation unset; do not ask the user to choose the implementation stack.

## Scheduler and Service Discovery

- macOS: inspect existing LaunchAgents/LaunchDaemons and project conventions before proposing `launchd`.
- Linux: inspect systemd units/timers before proposing cron.
- Containers: prefer the orchestrator's scheduled-job mechanism only if it is already the deployment boundary.
- Process manager: reuse existing systemd, launchd, Docker Compose, PM2, or project command; never guess a service name.

Writing a unit/config is safe project work. Enabling it, loading it into the OS, restarting a real service, or making cloud changes needs explicit authorization.

## Safety Floor

For mutations, implement all applicable controls:

1. Resolve targets and reject empty, `/`, home, repository root, and paths outside the declared boundary.
2. Support `--dry-run` and `--apply`; print the planned action in dry-run.
3. Use explicit retention/selection criteria, not broad globs.
4. Make repeated runs converge; use a lock when concurrent runs are unsafe.
5. Bound retries and timeouts. Preserve diagnostic logs and return nonzero on failure.
6. Never embed credentials, tokens, or passwords. Redact sensitive values in logs.

## Verification Ladder

1. Syntax/static validation: `python3 scripts/validate_runtime_script.py <script>`.
2. Safe-path run: `--help` and `--dry-run` against a representative local fixture.
3. Behavior test: verify only intended files/processes would change.
4. Authorized activation: schedule/load/restart only after the target and authority are explicit.

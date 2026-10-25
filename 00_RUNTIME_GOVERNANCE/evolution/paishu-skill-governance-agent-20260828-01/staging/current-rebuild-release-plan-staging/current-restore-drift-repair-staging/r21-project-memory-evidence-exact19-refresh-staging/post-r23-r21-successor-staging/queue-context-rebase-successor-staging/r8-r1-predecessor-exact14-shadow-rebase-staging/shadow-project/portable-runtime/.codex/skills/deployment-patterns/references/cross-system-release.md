# Cross-System Release

Read When: A release changes more than one operational system, such as billing, schema or
data, backend, frontend, infrastructure, feature flags, integrations, or communications.

## Release Graph

Create one node per independently observable change. For each node record:

```yaml
system: target service or control plane
change: exact mutation
depends_on: predecessor postconditions, not merely predecessor commands
authority: approved identity/account/environment/action
preconditions: backups, compatibility, quota, secrets, locks, or artifact checks
terminal_states: success, failure, cancelled, timed-out, or unknown
postcondition: independent query, health check, schema check, or user-path check
recovery: reverse, deactivate, forward-fix, or isolate
irreversible_effects: financial, data, permission, or customer-visible consequences
```

Derive order from compatibility and dependency evidence. A database expand step may
precede application code, while a destructive contract step usually waits until old
consumers disappear. Billing and immutable resources often need deactivation or a new
replacement rather than deletion. Never assume one universal provider order.

## Preflight

- Pin release artifact, source SHA, environment, provider account/project, and operator.
- Confirm every adapter/CLI/API actually exists and is authorized for the exact action.
- Validate schema and dry-run support from current help or official documentation.
- Define bounded timeouts, polling interval, retry policy, idempotency key where
  supported, and a stop condition.
- Prepare compatibility-safe data changes and a tested recovery or forward-fix path.
- Preview customer-visible, financial, permission, upload, and communication effects.

## Execute

1. Run only the next node whose preconditions and authority are satisfied.
2. Wait for a terminal state; queued or accepted is not complete.
3. Verify the node's postcondition independently before unblocking dependents.
4. Stop the graph on unknown state, failed verification, unexpected scope, cost overrun,
   or irreversible-effect mismatch.
5. Record observed IDs, versions, timestamps, and verification without storing secrets.

Do not parallelize nodes merely to reduce duration. Parallel execution is allowed only
when the graph proves independence and each node has bounded failure handling.

## Verify And Communicate

Test infrastructure health, data/schema invariants, application smoke paths, feature
state, billing/config visibility, telemetry, and any affected user journey. Publish a
release message only after the release state is verified; otherwise publish an explicit
failure or recovery status when authorized.

## Recovery

Recover in dependency-aware order, which is often but not always the reverse execution
order. Prefer deactivation, traffic switch, feature disablement, compatible forward fix,
or restoration over destructive deletion. Re-verify each recovered node and state which
effects cannot be reversed.

## Output

Return the graph, authorities, preconditions, executed nodes, terminal states,
postconditions, stopped or skipped nodes, recovery actions, irreversible effects, and
final verified release state.

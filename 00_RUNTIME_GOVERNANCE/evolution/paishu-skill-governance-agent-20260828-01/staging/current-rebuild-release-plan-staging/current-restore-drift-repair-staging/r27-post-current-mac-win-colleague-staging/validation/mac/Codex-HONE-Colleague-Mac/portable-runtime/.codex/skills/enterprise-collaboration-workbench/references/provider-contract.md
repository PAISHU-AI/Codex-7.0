# Collaboration Provider Contract

Read When: Before selecting or invoking any workplace collaboration provider, CLI,
connector, SDK, MCP server, or authenticated remote workspace.

## Selection

Record the requested capability, provider evidence, interface availability,
authentication state, authorized account/data/action scope, privacy and residency
boundary, audience, cost owner, reversibility, and fallback. Prefer an already authorized
least-privilege connector. Installation alone is not selection or authority.

## Action Classes

1. Local design or draft.
2. Authorized metadata/read with bounded scope.
3. External communication, upload, paid operation, or broad read.
4. Remote mutation, sharing, approval, membership, or permission change.
5. Destructive, irreversible, or privilege-changing action.

Approval for one target and class does not authorize another. Setup, login, and upgrade
are separate external changes.

## Standard Envelope

Return these fields, using `unknown` rather than guessing:

```yaml
capability: requested <UserName> capability
provider: selected provider or none
availability: available-authorized | available-unauthorized | missing | unknown
authorization: approved identity, account, data, and action scope
operation: read | draft | send | update | share | approve | migrate | delete | none
target: exact workspace, audience, resource, or local artifact
data_leaves_device: true | false | unknown
cost: observed estimate, bounded limit, or unknown
mutation: true | false
confirmation: not-required | required | obtained | expired
result: observed result or unexecuted
verification: independent read-back, status, or local validation
cleanup: temporary artifacts, rollback, revoke, or none
```

Never convert `available-unauthorized`, `missing`, or `unknown` into an install, login,
permission request, or provider choice without user authority.

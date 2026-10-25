# Provider Adapter Contract

Read When: Selecting or executing against a cloud provider, connector, MCP server, CLI, SDK, or authenticated remote environment.

## Activation

Load a provider adapter only when the user explicitly names the provider or current project evidence establishes it. A source repository, example, skill name, or installed reference is not provider selection.

## Capability Matrix

Before provider-specific guidance, record:

| Field | Required evidence |
|---|---|
| Provider and target | Explicit user choice or project configuration |
| Interface | Actual CLI, SDK, API, MCP, connector, or console workflow |
| Availability | Current command/tool discovery or documented manual mode |
| Authentication | Identity type and observed auth state without exposing credentials |
| Authorization | Approved account/project/resource scope and allowed actions |
| Cost | Billing owner, quota, estimate, and paid-action approval |
| Evidence | Current official documentation and observed command/tool results |

If an interface is missing, produce local code, configuration, architecture, and an unexecuted command plan only. If authentication or authorization is missing, do not initiate login or expand permission without explicit approval.

## Action Classes

Keep these separate:

1. Local design and artifacts.
2. Authorized remote read.
3. Paid compute or externally visible operation.
4. Remote mutation.
5. Privilege, policy, replacement, or destructive action.

Approval for one class does not authorize another. Verify postconditions and label unexecuted steps.

## Standard Result Envelope

Return `capability`, `provider`, `availability`, `authorization`, `operation`, `target`,
`data_leaves_device`, `cost`, `mutation`, `confirmation`, `result`, `verification`, and
`cleanup`. Use `unknown` rather than inferring account state, billing, permissions,
resource existence, or terminal success.

# Agent Provider Adapter Contract

Read When: Selecting a model provider, Agent platform, inference API, RAG service, evaluation service, deployment surface, MCP server, connector, CLI, or SDK.

## Activation

Load an adapter only when the user explicitly selects the provider or current project evidence establishes it. A reference file or source repository does not provide tools, authentication, billing, or permission.

## Capability Matrix

Record provider/platform, interface, tool availability, authentication state, authorized project/data/action scope, regions, model/runtime constraints, privacy boundary, cost owner, and current official evidence.

If the adapter is missing, keep architecture, schemas, prompts, evaluation fixtures, local code, and commands portable and explicitly unexecuted. Never initiate login, dependency installation, paid inference, import, tuning, deployment, IAM, or deletion merely because an adapter exists.

## Action Classes

Separate local artifacts, authorized metadata read, paid inference/evaluation, data import, remote mutation, deployment, privilege change, and destructive work. Require the matching approval and verify postconditions for each class.

## Standard Result Envelope

Return `capability`, `provider`, `availability`, `authorization`, `operation`, `target`,
`data_leaves_device`, `cost`, `mutation`, `confirmation`, `result`, `verification`, and
`cleanup`. Use `unknown` rather than inferring account state, cost, permissions, or
terminal success.

# Provider Adapter Contract

Read When: Selecting or executing against a data engine, warehouse, lakehouse, analytics API, lineage system, connector, MCP server, CLI, or SDK.

## Activation

Load a provider adapter only when the user explicitly selects it or current project evidence establishes the target. Installed documentation is not proof that a connector, credential, dataset, or billing scope exists.

## Capability Matrix

Record the engine/provider, interface, availability, authentication state, authorized datasets/properties, data classification, output boundary, location, billing owner, query limits, and evidence source.

When an interface is missing, produce local/synthetic fixtures, portable SQL or pseudocode, schemas, configuration, and an unexecuted plan. When authorization is missing, do not initiate login or widen data/IAM scope without explicit approval.

## Action Classes

Separate local design, metadata inspection, data read, paid compute, remote mutation, export, privilege change, and destructive work. Approval for a read does not authorize an export, model job, dataset change, or broader date/project scope.

Verify postconditions, minimize retained output, and label every unexecuted step.

## Standard Result Envelope

Return `capability`, `provider`, `availability`, `authorization`, `operation`, `target`,
`data_leaves_device`, `cost`, `mutation`, `confirmation`, `result`, `verification`, and
`cleanup`. Include query bounds and retained-output scope; use `unknown` rather than
inferring access, scan cost, completeness, or terminal success.

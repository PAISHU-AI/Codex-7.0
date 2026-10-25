# Google Agent Provider Adapter

Read When: The user explicitly selects Gemini or Google Agent Platform, or current project evidence establishes that target. Read `provider-contract.md` first.

## Capability Gate

Check for an authorized Gemini/Vertex/Agent Platform SDK, API, MCP server, connector, CLI, or documented manual workflow. Without one, produce portable interfaces, local fixtures, architecture, evaluation assets, and clearly unexecuted commands only.

## Mapping

Verify current official Google documentation, then map provider-neutral contracts to the available Gemini API or Google Agent Platform surface, including model invocation, tool contracts, state, RAG/corpus services, evaluation, registry, deployment, tuning, and observability.

Keep control-plane configuration/deployment separate from data-plane inference, retrieval, and tool execution. Product names, models, regions, quotas, prices, SDKs, and commands are volatile and must be refreshed for the actual task.

Never treat credentials as permission to run paid inference, import private data, create corpora, tune, deploy, configure alerts, change IAM, or delete resources.

# Official capability map and gates

Read this file to select a surface and classify risk. Re-check the installed version's help and current official documentation before execution.

## AgentKit SDK and CLI

Official AgentKit documentation describes:

- Python SDK application entrypoints through an app object and `@app.entrypoint`;
- Basic, streaming, and A2A-oriented templates;
- declarative application configuration in `agentkit.yaml`;
- Local, Hybrid, and Cloud deployment modes;
- integration with Runtime, Tools, Memory, Knowledge, and MCP Gateway services;
- CLI lifecycle commands including `init`, `add`, `list`, `delete`, `config`, `build`, `deploy`, `launch`, `invoke`, `status`, and `destroy`.

Command semantics and flags can change. Run the installed command's `--help` before constructing a command. In particular:

- `init` and `config` can write local files;
- `build` may use local or cloud resources depending on configuration;
- `launch` performs a build-and-deploy flow and can package/upload source and create cloud resources;
- `invoke` calls a runtime and may consume model or tool quota;
- `deploy` and `destroy` mutate remote state;
- `add` and `delete` are ambiguous without the installed command's subcommand help and must not be guessed.

## VeADK

The official VeADK repository and documentation expose an agent-development layer centered on `Agent` and `Runner`. The reviewed source also documents configuration, tool integration, short- and long-term context patterns, MCP toolsets, callbacks/guardrails, tracing/evaluation paths, A2A and A2UI integrations, a Feishu channel extension, and CLI surfaces such as `veadk deploy`, `veadk prompt`, and `veadk frontend`.

Treat `veadk deploy` as a separate deployment path from AgentKit Runtime. Treat prompt optimization, model calls, tool calls, code sandboxes, media generation, and remote evaluation as potentially metered or data-bearing operations.

## MCP selection gate

Before connecting an MCP server:

1. Verify the server owner and exact endpoint or executable.
2. Record transport, authentication method, tool names, schemas, and data destinations.
3. Reject wildcard or unexplained tool access.
4. Start with read-only tools and the narrowest account/region scope.
5. Require confirmation for every tool that uploads data, executes code, changes resources, sends messages, or can incur cost.
6. Use Trusted MCP only when the attestation configuration and trust boundary are independently verified; the label alone is not proof.

## Official Skill selection gate

The official `bytedance/agentkit-samples` repository contains a broad Skill catalog and executable examples. Do not treat the repository as a pre-approved bundle.

For each proposed Skill:

1. Read its `SKILL.md`, scripts, dependency manifests, license, and environment-variable requirements.
2. Identify network endpoints, file access, subprocesses, credential handling, destructive operations, and paid services.
3. Decide `add`, `adapt`, `merge`, or `skip` against existing local capabilities.
4. Pin the reviewed source revision and keep only the selected, necessary files.
5. Require confirmation before executing bundled scripts or performing remote actions.

## Non-negotiable controls

- No dependency installation, login, service activation, entitlement purchase, or IAM change without separate authority.
- No literal credentials in configuration or artifacts.
- No unreviewed bulk Skill import or broad MCP enablement.
- No deploy, launch, upload, publish, invoke, destructive delete, remote write, or potentially billed run without target-specific confirmation.


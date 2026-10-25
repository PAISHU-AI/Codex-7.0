---
name: volcengine-agentkit
description: Use when the user explicitly selects Volcengine AgentKit or VeADK, or when `agent-product-delivery-lead` selects this adapter after capability and authority checks for an existing Volcengine Agent project, runtime, MCP, Skill, invocation, deployment, or lifecycle operation.
license: Apache-2.0
metadata:
  version: "1.0.0"
---

# Volcengine AgentKit Operator

Operate AgentKit and VeADK as a capability-gated vendor adapter. <UserName>'s
`agent-product-delivery-lead` owns the product outcome, portable architecture, provider
selection, evaluation, and release. Invoke this Skill explicitly only after that owner
selects Volcengine or the user names it; never self-select from a generic Agent request.

## Start with evidence

1. Read `references/capabilities-and-safety.md` before choosing a CLI, SDK, MCP, or Skill path.
2. Read `references/source-provenance.md` when a capability, command, version, or source claim matters.
3. Inspect the target repository, especially `agentkit.yaml`, entry files, dependency manifests, tests, and ignore rules.
4. Detect the installed tools without installing anything. Prefer `command -v`, version output, and the installed command's `--help` over remembered syntax.
5. Stop and report the missing dependency if AgentKit, VeADK, credentials, or a required service is unavailable. Installation and login need separate user authority.

## Classify the requested action

- **Local read:** inspect source, configuration, manifests, tests, generated plans, and installed CLI help. Proceed within the user's stated scope.
- **Local write:** scaffold or change source/configuration. Show the target path and preserve existing work; never overwrite an existing project without confirmation.
- **Remote read:** list or inspect platform state. Use the minimum scope and redact account, endpoint, request, and tenant identifiers from the report when they are not needed.
- **Remote execution:** invoke an agent, run a tool, start a build, or exercise model/media/code-compute capability. Treat it as potentially metered and obtain confirmation first.
- **Remote mutation:** upload, deploy, launch, publish, add or update a platform resource, change IAM/runtime configuration, or delete/destroy anything. Obtain confirmation first.

Before a confirmation-gated action, state the exact command or API operation, account/region, target resource, uploaded data, expected side effects, possible cost, and recovery or cleanup path. A previous confirmation for a different target does not carry forward.

## Choose the smallest supported surface

- Use the AgentKit SDK for application entrypoints and platform-integrated app behavior.
- Use the `agentkit` CLI for the installed version's project and runtime lifecycle only after checking command help.
- Use VeADK `Agent`/`Runner` APIs for agent logic, tools, memory, tracing, evaluation, or UI/channel integrations supported by the pinned VeADK version.
- Use MCP only when the server identity, transport, authentication, tool schemas, and data-egress boundary are known.
- Import an official sample Skill only after a per-skill review; never bulk-install the official catalog.

Do not assume a documented platform capability is configured in the current account. Do not silently switch between AgentKit CLI, VeADK CLI, console APIs, or an MCP server.

## Protect credentials and data

- Read secrets only from the approved runtime environment or an approved secret manager.
- Never print, persist, commit, package, or copy AK/SK, model keys, bearer tokens, MCP credentials, or signed URLs.
- Do not place literal secrets into `agentkit.yaml`, source, shell history, logs, examples, or this skill.
- Inspect files before upload and disclose their paths and data class in the confirmation request.
- Give every MCP, Skill, runtime, and IAM identity the least privileges required for the single requested operation.

## Validate proportionally

1. Validate configuration and imports locally.
2. Run existing unit, lint, or type checks before any remote action.
3. Review the rendered command/configuration with secrets redacted.
4. After a confirmed remote action, capture resource status and request identifiers without exposing credentials.
5. Report what was verified, what remained untested, remote resources created or changed, and cleanup still required.

## <UserName> result envelope

Return `capability`, `provider=volcengine-agentkit`, `availability`, `authorization`,
`operation`, `target`, `data_leaves_device`, `cost`, `mutation`, `confirmation`,
`result`, `verification`, and `cleanup`. Return control to `agent-product-delivery-lead`
for product and release decisions.

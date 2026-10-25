---
name: aenvironment-operator
description: Use when the user explicitly selects InclusionAI AEnvironment, or when `agent-product-delivery-lead` selects this adapter after capability and authority checks for an existing AEnvironment project, sandbox, local build/run, EnvHub registration, service, storage, deployment, or lifecycle operation.
license: Apache-2.0
metadata:
  version: "1.0.0"
---

# AEnvironment Operator

Operate AEnvironment sandboxes and services through the current `aenv` CLI while preserving <UserName> authority and cloud-change gates.

## Activation boundary

Use only when the user selects AEnvironment, project evidence proves the target, or
<UserName>'s `agent-product-delivery-lead` selects it after a capability matrix. The <UserName>
owner retains sandbox purpose, Agent architecture, provider choice, evaluation, and
release decisions. Do not invoke it for generic Docker, Kubernetes, sandbox, MCP, or
Agent deployment questions. The official upstream Skill was Claude-oriented and included
deployment helpers with credentials in arguments; this Codex adaptation intentionally
does not copy or run those helpers.

## Capability gate

```bash
command -v aenv
aenv --help
```

If the CLI is absent, do not install it automatically. Explain that the official package is `aenvironment` and request approval before a network install. Inspect `aenv <group> --help` before relying on any command.

## Risk classes

- Read-only: `aenv config show`, `list`, `get`, `instance list/get`, `service list/get`.
- Local/reversible: `init`, local `run`, config-file drafting, and Docker build without push, after confirming the target directory and disk/network impact.
- Remote/high impact: `push`, release/register, instance/service create or update, image push, persistent storage, replica changes, and any delete require a concrete summary and fresh explicit confirmation.
- `service delete --delete-storage` is destructive and must name both the service and storage consequence.
- Never pass registry passwords, API keys, or tokens on the command line or store them in Portable. Use approved environment/secret injection mechanisms and redact diagnostics.

## Workflow

1. Identify environment spec, owner, backend URL, instance vs service, TTL, port, replicas, storage, image source, and required secrets.
2. Read [capabilities-and-safety.md](references/capabilities-and-safety.md).
3. Inspect current help and read-only state.
4. Produce a plan containing exact target, resource changes, data/secret flow, cost/lifetime, and delete behavior.
5. Stop for confirmation before any remote mutation.
6. Execute one bounded action and validate through list/get/health output.

Source and adaptation record: [source-provenance.md](references/source-provenance.md).

## <UserName> result envelope

Return `capability`, `provider=aenvironment`, `availability`, `authorization`,
`operation`, `target`, `data_leaves_device`, `cost`, `mutation`, `confirmation`,
`result`, `verification`, and `cleanup`; inspect current state before any retry and return
control to `agent-product-delivery-lead`.

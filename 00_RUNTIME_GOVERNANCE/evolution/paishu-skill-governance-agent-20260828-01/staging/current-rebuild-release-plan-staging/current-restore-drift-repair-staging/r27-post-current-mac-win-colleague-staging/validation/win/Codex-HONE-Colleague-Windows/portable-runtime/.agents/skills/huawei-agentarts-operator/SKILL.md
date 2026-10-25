---
name: huawei-agentarts-operator
description: Use when the user explicitly selects Huawei AgentArts, or when `agent-product-delivery-lead` selects this adapter after capability and authority checks for an existing AgentArts project, local development, invocation, gateway, memory, code interpreter, deployment, or lifecycle operation.
license: Apache-2.0
metadata:
  version: "1.0.0"
---

# Huawei AgentArts Operator

Operate Huawei Cloud AgentArts without turning a vendor adapter into the default path for general Agent work.

## Activation boundary

Use only when the user explicitly selects Huawei AgentArts, project evidence proves the
target, or <UserName>'s `agent-product-delivery-lead` selects it after a capability matrix.
That <UserName> owner retains Agent architecture, product, evaluation, and release decisions.
This adapter never self-selects from generic Agent work.

## Capability gate

1. Inspect locally:
   ```bash
   command -v agentarts
   agentarts --help
   ```
2. If missing, do not install automatically. Explain that the official package is `agentarts-sdk` for Python 3.10+ and request approval before any network install.
3. Check only whether `HUAWEICLOUD_SDK_AK` and `HUAWEICLOUD_SDK_SK` are present; never print their values.
4. Before relying on syntax, run the current subcommand `--help`. This adapter records the reviewed surface, not a frozen API.

## Risk classes

- Read/local: inspect config and help, generate a plan, `agentarts init` in a user-approved target, local `agentarts dev`, and non-mutating diagnostics.
- Remote use: `agentarts invoke` can send user data and incur cost; disclose payload and target before running.
- High impact: `deploy`/`launch`, `destroy`, gateway create/update/delete, image build/push, IAM, network, memory writes, and any cloud resource change require an operation summary and fresh explicit confirmation.
- Never place AK/SK, model keys, tokens, or private payloads in project files, Portable, logs, command history, or examples.

## Workflow

1. Identify the target project, region, framework, current config, and desired outcome.
2. Read [capabilities-and-safety.md](references/capabilities-and-safety.md).
3. Inspect current CLI help/config without changing state.
4. Present the exact command, target, region, resource effect, expected cost/data transfer, and rollback/delete consequence.
5. For a gated action, stop and wait for confirmation; then execute only that action.
6. Validate with the narrowest available health/invoke/status check and report resource IDs without secrets.

Source and distribution details: [source-provenance.md](references/source-provenance.md).

## <UserName> result envelope

Return `capability`, `provider=huawei-agentarts`, `availability`, `authorization`,
`operation`, `target`, `data_leaves_device`, `cost`, `mutation`, `confirmation`,
`result`, `verification`, and `cleanup`; return control to `agent-product-delivery-lead`.

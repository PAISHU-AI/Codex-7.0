---
name: tencent-cloudbase-operator
description: Use when the user explicitly selects Tencent CloudBase, or when `cloud-foundation-workbench` or `agent-product-delivery-lead` selects this adapter after capability and authority checks for an existing CloudBase resource, Agent SDK application, MCP surface, diagnosis, deployment, or operation.
metadata:
  version: "1.0.0"
---

# Tencent CloudBase Operator

Operate Tencent CloudBase through capabilities that are already present in the current runtime. Treat this as a narrow vendor adapter, not a replacement for general backend, database, auth, deployment, or security skills.

<UserName>'s platform-neutral owner defines the workload, architecture, provider decision,
cost and authority boundary first. Invoke this Skill explicitly only after that selection
or an explicit Tencent request; never self-select from generic backend or cloud intent.

## Non-negotiable boundaries

- Use only after explicit invocation or an unambiguous Tencent CloudBase request.
- Inspect the available MCP tools or an already installed `tcb` CLI before planning. Never invent a tool, action, parameter, environment ID, or successful result.
- Do not install, upgrade, authenticate, or configure an MCP server or CLI unless the user separately requests that change.
- Keep credentials in the runtime's approved secret store or environment. Never write SecretId, SecretKey, session tokens, MCP URLs containing tokens, or login state into project files, prompts, logs, or this skill.
- Prefer read-only discovery. Require explicit confirmation immediately before every remote write described under the confirmation gate.

## Route the request

| Need | Preferred surface |
|---|---|
| Environment, functions, CloudRun, hosting, storage, auth, database, logs | Configured CloudBase MCP |
| Deterministic terminal or CI operation | Existing `tcb` CLI, after checking `--help` |
| Agent server or AG-UI implementation | CloudBase Agent SDK docs and the active repository |
| COS, CVM, CBS, DNSPod, HAI, TCA, CNB, or CODING | The exact configured Tencent MCP for that product; do not pretend CloudBase covers it |

If no matching execution surface is available, stop with a capability-gap report. Do not silently substitute a browser, raw HTTP request, or guessed OpenAPI call.

## Workflow

1. Identify the account boundary, canonical environment ID, region, resource, intended outcome, and whether the target is production.
2. Inspect live tool schemas or `tcb <command> --help`; treat them as the command contract.
3. Establish a read-only baseline: environment status, target resource details, recent bounded logs, and relevant configuration metadata.
4. Present the smallest action plan with target, impact, reversibility, expected cost/exposure, and verification method.
5. For a gated action, wait for explicit user confirmation scoped to the exact action, target environment, region, and resource. Any changed parameter requires confirmation again.
6. Execute the minimum operation, then verify with a separate read/list/detail call. Never infer success from a submitted job alone.
7. Report the observed result, unresolved warnings, and any rollback or follow-up that remains.

## Confirmation gate

Always confirm immediately before deployment, publish, public exposure, custom-domain changes, auth-provider changes, database or storage writes, function or CloudRun changes, environment configuration changes, resource creation, deletion, overwrite, permission changes, or cost-bearing operations. A request to diagnose or inspect does not authorize a fix.

For delete, overwrite, schema migration, production deployment, or access-control changes, include a preview or diff when the active tool supports one. Never self-confirm or append a force/yes flag without the user's confirmation.

## Diagnostic default

For health checks, remain read-only: confirm the environment, check logging availability, list the target functions or CloudRun services, inspect a narrow incident time window, correlate database/storage/auth symptoms, and rank findings by evidence. Do not mutate resources while diagnosing.

## References

- Read [capabilities-and-safety.md](references/capabilities-and-safety.md) for product routing and risk classification.
- Read [source-provenance.md](references/source-provenance.md) when auditing scope, official sources, licenses, or freshness.

## <UserName> result envelope

Return `capability`, `provider=tencent-cloudbase`, `availability`, `authorization`,
`operation`, `target`, `data_leaves_device`, `cost`, `mutation`, `confirmation`,
`result`, `verification`, and `cleanup`; return control to the selecting <UserName> owner.

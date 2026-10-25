---
name: alibabacloud-platform-operator
description: Use when the user explicitly selects Alibaba Cloud, or when `cloud-foundation-workbench` or `data-platform-workbench` selects this adapter after capability and authority checks for existing Alibaba Cloud infrastructure, Yunxiao DevOps, application delivery, or DMS-managed databases.
license: Apache-2.0
metadata:
  version: "1.0.0"
---

# Alibaba Cloud Platform Operator

Route Alibaba Cloud work to the smallest already configured official MCP surface. This is one explicit vendor adapter, not a bundle of always-on product skills.

The selecting <UserName> workbench owns architecture, analytical/business intent, provider
choice, cost and authority. Invoke this Skill explicitly only after that selection or an
explicit Alibaba Cloud request; never self-select from generic cloud, DevOps, or data
intent.

## Capability gate

Inspect the runtime's available MCP tools and schemas first. Do not install or start `npx`, `uvx`, Docker, a remote MCP, or an Alibaba Cloud CLI as part of an ordinary operation. If the required MCP is absent, stop with a precise capability gap.

Never invent tool names, OpenAPI actions, tokens, organization IDs, regions, instance IDs, database connections, pipeline IDs, or observed results. Keep access keys, STS tokens, Yunxiao tokens, connection strings, and authenticated MCP URLs in an approved secret store or environment only; never put them in files, command output, prompts, or query strings.

## Choose one surface

| Request | Official surface |
|---|---|
| ECS, VPC, RDS, OSS, CloudMonitor, OOS, application deployment, dynamic OpenAPI | Alibaba CloudOps MCP |
| Organization, Codeup repositories, projects/work items, pipelines, packages, application delivery, tests | Yunxiao DevOps MCP |
| Multi-database inventory, schema, SQL query/analysis, DMS-managed instances | DMS MCP |

Enable or use only the minimum matching Yunxiao toolset. Do not expose all tools merely because the server supports them.

## Workflow

1. Identify account/organization, region, environment, exact resource, production status, and intended outcome.
2. Inspect live tool schemas. Establish a read-only baseline with list/get/describe/status calls and narrow time/data bounds.
3. Classify every proposed call using [capabilities-and-safety.md](references/capabilities-and-safety.md). Present the target, impact, reversibility, expected cost/exposure, and verification method.
4. For a gated action, wait for explicit user confirmation scoped to the exact tool, target, region/organization/database, and payload. Parameter changes require confirmation again.
5. Execute the minimum call once. Verify with an independent read, job-status, pipeline-status, or database read-back operation.
6. Report observed state, partial failures, and remaining risk. Do not equate request acceptance with completion.

## Mandatory confirmation

Confirm immediately before deployment or release; pipeline execution; package publication; repository, branch, merge-request, work-item, or application-delivery writes; approval decisions; ECS/RDS start-stop-reboot/create/delete; OSS upload/create/delete/overwrite; OOS execution; shell execution; dynamic OpenAPI writes; permission/network changes; adding a DMS instance; SQL DDL/DML; stored procedures; exports of sensitive data; or any delete/force/cost-bearing operation.

A diagnosis or query request does not authorize remediation. Never self-confirm or use force/auto-approve flags to bypass the gate.

## Database default

Use read-only, bounded queries by default. Do not classify SQL by its first keyword alone: multi-statements, `SELECT ... INTO`, stored procedures, functions, temporary objects, or vendor extensions may write. If side effects are uncertain, treat the statement as a write and require confirmation. Prefer read-only credentials, DMS safe hosting, fine-grained permissions, and SQL audit.

## References

- Read [capabilities-and-safety.md](references/capabilities-and-safety.md) for the three surfaces and risk classes.
- Read [source-provenance.md](references/source-provenance.md) for official repositories, snapshots, and licenses.

## <UserName> result envelope

Return `capability`, `provider=alibabacloud`, `availability`, `authorization`,
`operation`, `target`, `data_leaves_device`, `cost`, `mutation`, `confirmation`,
`result`, `verification`, and `cleanup`; return control to the selecting <UserName> owner.

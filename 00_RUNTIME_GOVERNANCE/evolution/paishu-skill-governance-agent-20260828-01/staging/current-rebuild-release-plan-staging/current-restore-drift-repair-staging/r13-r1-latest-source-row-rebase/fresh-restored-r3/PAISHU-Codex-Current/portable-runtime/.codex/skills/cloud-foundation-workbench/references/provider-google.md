# Google Cloud Provider Adapter

Read When: The user explicitly selects Google Cloud or current project evidence establishes Google Cloud as the target. Read `provider-contract.md` first.

## Capability Gate

Check whether the current runtime actually exposes an authorized Google Cloud CLI, SDK/API client, MCP server, connector, or documented manual workflow. If none exists, keep work to architecture, local infrastructure code, validation design, and clearly unexecuted commands.

## Mapping

Map the provider-neutral foundation to current Google Cloud concepts only after verifying official documentation:

- tenant hierarchy → organization, folders, projects, environments, billing and quota boundaries;
- human/workload identity → Application Default Credentials, service-account impersonation, Workload Identity Federation, least privilege, and audit logs;
- workload placement → services, jobs, worker pools, containers, VMs, functions, or managed platform services selected from workload behavior;
- network/trust → VPC, ingress/egress, private connectivity, DNS, firewall and service-perimeter controls;
- governance → organization policy, labels, logging, monitoring, alerting, budgets, and infrastructure-as-code drift checks.

Prefer federation or impersonation over long-lived service-account keys. Never perform interactive login, API enablement, project creation, billing attachment, role grants, deployment, or deletion merely because this adapter is present.

Google product names, locations, roles, quotas, prices, and commands are volatile. Refresh them from current official Google Cloud documentation for the actual task.

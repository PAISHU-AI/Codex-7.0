---
name: cloud-foundation-workbench
description: Design and review provider-neutral cloud foundations, landing zones, tenant/account/subscription/project hierarchies, identity federation, network and trust boundaries, workload placement, regions and residency, reliability, observability, quotas, cost controls, and infrastructure-as-code ownership. Use for local, self-hosted, hybrid, multi-cloud, AWS, Azure, Google Cloud, Alibaba Cloud, or undecided-provider foundation planning; first inspect the CLI, MCP, connector, credentials, and authority actually available, and never imply remote execution from skill instructions alone.
---

# Cloud Foundation Workbench

Design a portable cloud foundation that works with the user's real environment. Treat providers as optional adapters, not as the owner of the core workflow.

## Start With Capability Reality

Before recommending commands or a provider, inventory the current Codex execution surface:

- readable project files, repositories, schemas, and infrastructure code;
- installed local CLIs and SDKs;
- callable MCP servers, plugins, connectors, and APIs;
- authenticated identities and the exact authority the user approved;
- network, region, budget, policy, and deployment constraints.

Classify each dependency as `available-and-authorized`, `available-not-authorized`, `missing`, or `unknown`. A skill provides procedure, not a cloud connection. When the provider or execution adapter is missing, remain in design/local-artifact mode.

Read [provider-contract.md](references/provider-contract.md) before loading any provider-specific reference.
Read [gpu-compute-adapters.md](references/gpu-compute-adapters.md) only when Lambda Cloud or
Modal is explicitly selected or current project evidence proves that target. These cards
remain report-only until authentication, allocation, spend, and remote mutation are
separately authorized.

## Action Tiers

| Tier | Examples | Default behavior |
|---|---|---|
| A — Design / read-only | requirements, provider comparison, architecture, inspect already-authorized metadata | Proceed with cited evidence and exact scope |
| B — Local artifacts | Mermaid, ADR, policy draft, Terraform/Pulumi skeleton, validation checklist | Write only in the authorized workspace; use placeholders for live IDs and credentials |
| C — Remote mutation or cost | create tenant/account/project, enable service, attach billing, deploy, change network or IAM | Preview target, cost, blast radius, reversibility, and exact command; obtain explicit approval |
| D — Privilege or destructive change | elevate roles, change organization policy, replace/delete resources | Require fresh exact confirmation; never self-elevate or weaken policy to unblock execution |

## Workflow

### 1. Frame the workload

Capture the business outcome, users, traffic, data sensitivity, lifecycle, latency, availability, recovery, residency, compliance, budget, current environment, dependencies, ownership, and requested stage.

Resolve only ambiguities that materially change security, cost, authority, or architecture. Do not force a provider decision before requirements support one.

### 2. Select the deployment context

Compare local/self-hosted, single-provider, hybrid, and multi-cloud options. For each viable option state:

- fit to the workload and operating team;
- identity and trust model;
- region, portability, reliability, and lock-in trade-offs;
- operating burden, quota, and cost envelope;
- tool/connector availability in the current Codex runtime;
- assumptions that would reverse the choice.

Verify volatile product, quota, region, price, role, and CLI facts against current official documentation for the selected provider.

### 3. Design the foundation

Cover only applicable layers:

1. Tenant/account/subscription/project hierarchy, environments, ownership, labels, quotas, and billing boundaries.
2. Human and workload identity, federation, least privilege, credential lifecycle, and auditability.
3. Network topology, ingress/egress, private connectivity, DNS, firewall/policy, and trust boundaries.
4. Data classification, encryption, secret storage, logging, monitoring, alerting, and incident ownership.
5. Region and failure domains, backup, recovery, capacity, sustainability, and cost controls.
6. Workload placement across service, job, worker, container, VM, function, managed data, or local execution shapes.
7. Infrastructure-as-code ownership, promotion, policy checks, drift detection, and replacement/rollback contract.

Keep application domain/module design with `backend-design` or `architecture-review-pro`. Keep CI/CD and concrete deployment implementation with `devops`, `deployment-patterns`, or the selected provider deployment skill.

### 4. Apply a provider adapter only when selected

Load a provider reference only when the user explicitly selects that provider or current project evidence proves the target. For Google-specific mapping, read [provider-google.md](references/provider-google.md). For any other provider, refresh its current official documentation and use the same provider contract.

Never turn provider examples into authority to authenticate, install packages, enable services, spend money, grant roles, deploy, or delete.

### 5. Package and validate

Return the relevant subset:

- capability and authority matrix;
- requirements and unresolved assumptions;
- provider/context decision matrix;
- architecture, data-flow, and trust-boundary diagram;
- identity, network, reliability, observability, residency, and cost controls;
- phased implementation with Tier C/D gates;
- dry-run and validation plan covering connectivity, IAM, policy, recovery, performance, and cost;
- exact observed evidence versus unexecuted plan.

Do not claim that a resource exists, a permission is available, or a deployment succeeded without current tool evidence.

## Source Record

Read [source-attribution.md](references/source-attribution.md) when auditing origin, license, redistribution, retained mechanisms, or the migration from the former Google-only skill.

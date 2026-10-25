---
name: mcp-server-builder
description: Design, implement, secure, test, or review Model Context Protocol (MCP) servers and their tools, resources, prompts, transports, authentication, and host integration. Use when building a new MCP server, wrapping an API as MCP, repairing an MCP server, defining MCP tool contracts, or creating protocol-level and agent-use evaluations in Python or TypeScript.
---

# MCP Server Builder

## Purpose

Build provider-neutral MCP servers that are useful to agents, safe around external side effects, economical with context, and verifiable from protocol handshake through real host use.

This skill owns the MCP server contract. Use `api-connector-builder` when the main task is fitting an integration into an existing repository-specific connector architecture, and use `agent-product-delivery-lead` when MCP is only one part of an end-to-end Agent product.

## Authority Boundary

- Inspect the target repository and current runtime before selecting a language, SDK, transport, or host configuration.
- Verify current protocol and SDK behavior against official MCP sources at execution time. Do not treat bundled examples or remembered APIs as current authority.
- Do not install packages, add an MCP server to a host, open a network listener, authenticate, expose local data, deploy, or run remote evaluations without task relevance and the required user authority.
- Keep secrets outside source, logs, fixtures, generated configuration, and evaluation reports.
- Classify every tool as read-only, idempotent write, non-idempotent write, destructive, or externally communicative before implementation.

## Workflow

### 1. Define the server contract

Record:

- target users, hosts, and complete workflows;
- service/API boundary and required authentication;
- tools, resources, and prompts actually needed;
- transport and deployment boundary;
- data that can leave the device;
- latency, output-size, pagination, rate-limit, and reliability constraints;
- side-effect classes and confirmation requirements;
- acceptance tests and failure conditions.

Prefer a small coherent server over an endpoint-for-endpoint API mirror.

### 2. Verify the current protocol and SDK

Read the official MCP architecture and server documentation, then the official SDK documentation for the selected language. Recheck stable-version guidance before adding dependencies because SDK major versions and APIs can change.

- Python: prefer the repository's package-management pattern and the current stable MCP Python SDK.
- TypeScript: prefer the repository's package-management pattern and the current production-supported MCP TypeScript SDK.
- Other languages: use an official or project-approved SDK only after verifying maintenance status and protocol coverage.

If official documentation and the existing project disagree, stop and resolve the version contract before coding.

### 3. Design agent-usable primitives

- Use tools for actions or computed retrieval.
- Use resources for addressable context that clients can discover and read.
- Use prompts for reusable interaction templates, not hidden policy overrides.
- Name primitives by user intent and service context.
- Combine low-level API calls only when one bounded workflow is clearer and safer than several fragile calls.
- Keep input schemas strict, descriptions operational, and outputs structured and bounded.
- Return human-readable identifiers together with stable machine identifiers when both are useful.
- Make errors explain the failed condition, safe retry behavior, and the next valid action.

### 4. Specify tool contracts before implementation

For every tool define:

- typed inputs, constraints, defaults, and mutually exclusive fields;
- output schema, pagination cursor, truncation behavior, and provenance;
- timeout, retry, idempotency, and deduplication behavior;
- read/write/destructive/open-world annotations where supported;
- authorization scope and tenant/account boundary;
- confirmation and preview requirements for consequential mutations;
- error taxonomy and stable machine-readable error codes.

Reject generic shell, arbitrary URL fetch, unrestricted filesystem, and unbounded query tools unless the project has a narrowly justified sandbox and explicit policy.

### 5. Implement in the host repository's style

- Reuse existing configuration, logging, HTTP, auth, validation, test, and error-handling patterns.
- Separate protocol wiring from service logic so domain behavior can be tested without an MCP transport.
- Keep stdout protocol-clean for stdio servers; send diagnostics to stderr or the protocol logging channel.
- Bound outbound requests, redirects, payloads, result sizes, concurrency, and execution time.
- Validate all paths, URLs, identifiers, and remote content at the trust boundary.
- Preserve cancellation and cleanup for long-running work.

### 6. Test from narrow to real

Run the strongest available checks in this order:

1. schema, type, lint, and build checks;
2. unit tests for service logic and validation;
3. protocol tests for initialization, capability discovery, and primitive invocation;
4. contract tests for auth, pagination, errors, timeouts, cancellation, and output bounds;
5. adversarial tests for injection, path traversal, SSRF, privilege expansion, secret leakage, and unsafe retries;
6. integration with the intended MCP host;
7. realistic agent-use evaluations with frozen fixtures and protected metrics.

Use a bounded subprocess or test harness for stdio servers. Do not launch a long-running server in a blocking foreground command and call that a test. Treat `npx`, network package execution, remote model evaluation, and authenticated provider calls as separately authorized actions.

### 7. Deliver an operable server

Provide:

- implementation and dependency/version contract;
- host configuration example without secrets;
- tool/resource/prompt inventory;
- authorization and side-effect matrix;
- test and evaluation evidence;
- known limitations and unsupported operations;
- local run, inspect, stop, and troubleshooting commands;
- deployment status clearly separated from local validation.

## Required References

- Read [mcp-quality-checklist.md](references/mcp-quality-checklist.md) before implementation or review.
- Read [source-attribution.md](references/source-attribution.md) when auditing provenance, licensing, or why upstream scripts were excluded.
- Read current official MCP and SDK documentation for the chosen implementation; bundled references never replace live protocol authority.

## Completion Gate

- The selected primitives support complete user workflows without unnecessary endpoint sprawl.
- Tool schemas, outputs, errors, annotations, auth, and side effects are explicit.
- Current official SDK guidance was verified and dependencies are bounded.
- No secret, automatic setup, implicit remote mutation, or unreviewed arbitrary-execution surface was introduced.
- Protocol, security, host-integration, and realistic-use validation results are recorded.
- A running process, successful handshake, request ID, or zero exit code is not reported as end-to-end success without postcondition evidence.


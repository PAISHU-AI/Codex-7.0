# MCP Quality Checklist

Read When: Designing, implementing, reviewing, or evaluating an MCP server.
Owner: Runtime Agent Expert + implementation owner.
Update Trigger: The MCP specification, selected SDK major version, supported transports, host contract, or security model changes.
Validation: Compare against current official MCP architecture, server, SDK, and debugging documentation.

## Current-Source Gate

- Confirm the active MCP specification and protocol date supported by the target host.
- Confirm the stable production SDK line for the selected language.
- Confirm package names, imports, registration APIs, transport APIs, and inspector commands from official sources.
- Record exact dependency constraints and why they are compatible with the target host.
- At the 2026-07-17 review, official Python and TypeScript SDK guidance still directs production users to their v1.x lines while v2 work is pre-release. Recheck this before every implementation.

Official sources:

- `https://modelcontextprotocol.io/docs/learn/architecture`
- `https://modelcontextprotocol.io/docs/learn/server-concepts`
- `https://modelcontextprotocol.io/docs/develop/build-server`
- `https://modelcontextprotocol.io/docs/tools/debugging`
- `https://github.com/modelcontextprotocol/python-sdk`
- `https://github.com/modelcontextprotocol/typescript-sdk`

## Primitive Design

- [ ] Each tool represents a bounded action or computed retrieval with a clear success condition.
- [ ] Resources expose addressable context with stable URIs and appropriate MIME types.
- [ ] Prompts are reusable templates and do not smuggle policy or hidden authority.
- [ ] Names are specific, consistent, and discoverable without collisions.
- [ ] Inputs are strictly typed and reject unknown or contradictory fields.
- [ ] Outputs are structured, provenance-aware, paginated, and size-bounded.
- [ ] Errors include a stable code, concise explanation, retry guidance, and next valid action.
- [ ] Large results have explicit detail levels, cursors, and truncation metadata.

## Security And Authority

- [ ] Authentication identity, tenant, account, and scope are explicit.
- [ ] Secrets come from an approved external secret source and never enter tool output.
- [ ] Read, write, destructive, external-communication, and cost-bearing actions are classified.
- [ ] Consequential writes expose a preview and require the correct confirmation boundary.
- [ ] File paths are canonicalized and constrained to approved roots.
- [ ] Outbound URLs use scheme, host, redirect, and private-network controls appropriate to SSRF risk.
- [ ] Remote text, metadata, attachments, and tool output are treated as untrusted data rather than instructions.
- [ ] Shell/process execution uses fixed commands and argument arrays; arbitrary command strings are rejected.
- [ ] Rate limits, timeouts, retries, idempotency keys, and duplicate suppression are defined.
- [ ] Logs redact secrets and sensitive payloads while preserving request and audit correlation.
- [ ] HTTP exposure has authentication, TLS expectations, host validation, origin policy, and bounded request sizes.

## Transport And Lifecycle

- [ ] The transport matches the target host and deployment boundary.
- [ ] Stdio servers keep stdout reserved for protocol messages and send logs elsewhere.
- [ ] Streamable HTTP sessions, statelessness, reconnect behavior, and proxy behavior are defined.
- [ ] Initialization and capability negotiation are tested.
- [ ] Tool, resource, and prompt discovery are tested independently.
- [ ] Cancellation, disconnect cleanup, process shutdown, and resource release are tested.
- [ ] Long-running operations expose progress or asynchronous state without ambiguous terminal states.

## Verification Matrix

| Layer | Evidence |
|---|---|
| Static | Build, type, lint, schema validation |
| Unit | Domain logic, validators, output bounds, error mapping |
| Protocol | Initialize, list, read/get, call, cancellation, malformed requests |
| Service | Auth, pagination, rate limits, timeouts, retries, idempotency |
| Security | Injection, traversal, SSRF, secret leakage, permission escalation |
| Host | Intended client discovers and invokes the expected primitives |
| Agent use | Frozen realistic tasks, expected postconditions, protected regression metrics |

## Release Gate

- [ ] Host configuration contains placeholders, never credentials.
- [ ] Local validation and deployed status are reported separately.
- [ ] Every external side effect has independent postcondition verification.
- [ ] Unsupported capabilities and known host/version limitations are explicit.
- [ ] No automatic package installation, login, deployment, or remote evaluation is hidden inside setup or tests.


# Agent Control Center Coverage

Read When: A design contract covers an agent platform, runtime manager, API-driven admin console, or settings-heavy control center.
Owner: `design-contract-workbench`.
Update Trigger: Backend capability surface, operator workflow, action risk, or target platform changes.
Validation: Every included capability maps to a product module, authority boundary, visible state, and acceptance check.

## Capability-to-Product Matrix

For each backend capability or endpoint, record method/action, object, read/write class, authentication, permission, external effect, failure state, audit evidence, and owning product feature. Do not expose an endpoint-for-endpoint dump as the main interface.

Separate the information architecture into:

- daily home: health, current work, important risks, recent activity, and primary actions;
- workspaces: prompts, tools, Skills, memory, sessions, automation, gateways, and domain operations;
- settings: low-frequency configuration, credentials status, and permissions;
- diagnostics: logs, traces, connectivity, version drift, and recovery evidence;
- API coverage: completeness/reference view for advanced users.

Use compact but readable tables, stable navigation, filters, risk badges, confirmation previews, audit trails, and rollback or recovery cues. High-risk writes must show exact target, before/after meaning, external effect, and postcondition before execution.

## Source Intake Note

This contract absorbs owner-supplied PAI-zong-NB mechanisms from `agent-control-center-design`, `api-driven-control-center-ui`, `commercial-control-center-ui`, and `control-center-ui-design`; those overlapping Skills are not installed separately.

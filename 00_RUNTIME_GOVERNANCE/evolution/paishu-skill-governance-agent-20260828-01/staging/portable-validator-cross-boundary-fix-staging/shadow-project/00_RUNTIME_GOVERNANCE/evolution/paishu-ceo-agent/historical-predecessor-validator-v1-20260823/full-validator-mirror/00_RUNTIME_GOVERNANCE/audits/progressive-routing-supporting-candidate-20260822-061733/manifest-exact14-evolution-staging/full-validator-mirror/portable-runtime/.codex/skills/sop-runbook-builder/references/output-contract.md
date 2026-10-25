# SOP Runbook Packet v1

Use `schema_version: "sop-runbook/v1"`.

## Required packet

| Field | Contract |
|---|---|
| `runbook_id`, `title`, `version` | Stable identity and the exact version evaluated by approvals and drills |
| `status` | `needs-input`, `draft`, `drill-ready`, `approved`, or `operational-ready` |
| `scope` | Trigger, start state, end state, environment, risk level, in-scope and out-of-scope boundaries |
| `execution` | Always `documentation-only` with `live_action_performed_by_skill: false` |
| `sources` | Stable ID, type, locator, capture time, authority, and notes for each supplied or observed source |
| `roles` | Stable ID, role name, responsibilities, and authority limits |
| `prerequisites` | Requirement, owner role, verification method, status, and evidence reference |
| `steps` | Continuous order, owner, action, inputs, result, evidence, checkpoint, stop conditions, basis, and source links |
| `exceptions` | Trigger, detection step, owner, ordered actions, escalation, and terminal or rejoin path |
| `rollback` | Whether rollback exists; triggers, authority, steps, and verification, or an explicit non-reversible reason |
| `drills` | Scenario, exact runbook version, participants, result, date, evidence, findings, and corrective actions |
| `approvals` | Exact version, approving role, decision, timestamp, and evidence |
| `unresolved_items` | Severity, question, and accountable role |
| `change_control` | Owner role, review triggers, and version history |

## Status gates

- `needs-input`: must contain at least one `blocking` unresolved item. Roles and steps may remain empty.
- `draft`: must contain at least one role and one step. Unknown, inferred, or unverified content remains visible.
- `drill-ready`: requires at least one source; no blocking unresolved item; no inferred step; all prerequisites `verified` or `not-applicable`; and a complete rollback or non-reversible contract.
- `approved`: requires every `drill-ready` condition plus an `approved` decision for the exact current version and no pending or rejected decision for that version.
- `operational-ready`: requires every `approved` condition plus an evidenced `pass` drill for the exact current version. Any exact-version `partial` or `fail` record requires findings, corrective actions, and a later pass after the latest issue.

`partial` and `fail` drill records remain in the packet. A later pass may close the readiness
gate but does not erase their findings or corrective actions.

## Minimal shape

```json
{
  "schema_version": "sop-runbook/v1",
  "runbook_id": "RB-001",
  "title": "Customer refund review",
  "version": "1.0.0",
  "status": "draft",
  "scope": {
    "trigger": "approved refund request received",
    "start_state": "request is queued",
    "end_state": "decision and receipt are recorded",
    "environment": "training workspace",
    "risk_level": "medium",
    "in_scope": ["manual review"],
    "out_of_scope": ["payment execution"]
  },
  "execution": {
    "mode": "documentation-only",
    "live_action_performed_by_skill": false
  },
  "sources": [],
  "roles": [],
  "prerequisites": [],
  "steps": [],
  "exceptions": [],
  "rollback": {
    "required": false,
    "triggers": [],
    "authority_role": null,
    "steps": [],
    "verification": null,
    "non_reversible_reason": "The documented review does not mutate a live system."
  },
  "drills": [],
  "approvals": [],
  "unresolved_items": [
    {"id": "U-1", "severity": "blocking", "question": "Who owns approval?", "owner_role": null}
  ],
  "change_control": {
    "owner_role": null,
    "review_triggers": ["system or authority changes"],
    "version_history": []
  }
}
```

Validate a completed packet with `scripts/validate_runbook_packet.py`. Passing the schema
validator proves internal contract consistency only; it does not prove that a source is
true, an operator is authorized, or a live procedure succeeded.

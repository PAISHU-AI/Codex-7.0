# Records Lifecycle Packet v1

Use `schema_version: "records-lifecycle/v1"`.

## Required packet

| Field | Contract |
|---|---|
| `status` | `needs-input`, `needs-policy-review`, `proposal-ready`, or `authorized-handoff` |
| `scope` | inventory ID, owner, jurisdiction, effective date, and source systems |
| `execution` | always `proposal-only` with `remote_action_performed: false` |
| `naming_policy` | filename pattern, version rule, and collision rule |
| `record_classes` | owner, authoritative copy, access tier, and reviewed retention rule |
| `duplicate_candidates` | two or more record IDs, candidate authority, confidence, and proposal-only action |
| `legal_holds` | covered classes, status, authority, and evidence |
| `disposition_proposals` | retain/archive/transfer/review-delete proposal, counts, evidence, hold check, and approval |
| `permissions_plan` | current and target access plus approval state; never an applied change |
| `gates` | inventory, retention, holds, owner approval, and handoff reviews |
| `unknowns` | unresolved inventory, policy, legal, permission, or provider questions |

## Authorized-handoff rule

`authorized-handoff` requires reviewed retention rules; no pending duplicate, disposition, or
permission decision; completed hold checks; no disposition conflict with an active hold; an empty
unknown list; and passed `inventory`, `retention`, `holds`, `owner-approval`, and `handoff` gates.

The packet never performs an operation. A separate implementation owner must preview, obtain
confirmation, dry-run where supported, execute through an authorized provider, and reconcile
receipts.

# E-Signature Workflow Packet v1

Use `schema_version: "e-signature-workflow/v1"`.

## Required packet

| Field | Contract |
|---|---|
| `status` | `needs-input`, `needs-legal-review`, `ready-for-confirmation`, `submitted`, `in-progress`, `completed`, `failed`, `expired`, or `cancelled` |
| `workflow` | workflow ID, purpose, jurisdiction, owner, provider, and observed capability/authorization state |
| `documents` | stable IDs, versions, hashes, authoritative and locked states |
| `signers` | safe reference, role, order, action, identity method, and consent state |
| `fields` | locked document and signer references, field type, page/anchor, and requirement |
| `execution` | plan or authorized-provider mode, confirmation, remote-action flag, envelope ID, provider state, receipt verification, and check time |
| `audit_events` | timestamped state evidence without raw identity secrets |
| `gates` | document, legal, signer, field, consent, provider, confirmation, and completion reviews |
| `unknowns` | unresolved document, legal, signer, provider, or evidence questions |

## Remote-state rule

Any remote status requires locked authoritative documents, `available-authorized` provider
capability, `authorized-provider-action` mode, an explicit confirmation ID, a provider envelope ID,
a submission audit event, and passed legal review. `completed` additionally requires provider
status `completed`, independently verified receipt evidence, a completion event, and a passed
`completion` gate.

`ready-for-confirmation` remains local: plan-only, no remote action, no envelope ID, no confirmation
ID, no unresolved unknowns, and all preflight gates passed except final confirmation.

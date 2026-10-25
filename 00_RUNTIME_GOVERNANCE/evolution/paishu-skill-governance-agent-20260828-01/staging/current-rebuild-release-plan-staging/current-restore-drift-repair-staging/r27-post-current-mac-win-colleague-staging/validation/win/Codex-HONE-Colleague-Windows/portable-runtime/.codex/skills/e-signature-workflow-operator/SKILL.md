---
name: e-signature-workflow-operator
description: >-
  Prepare, validate, confirm, hand off, monitor, reconcile, and audit provider-neutral electronic
  signature workflows for approved documents. Use when a signature packet needs locked document
  versions and hashes, signer roles and order, fields, identity and consent methods, legal review,
  provider capability, final confirmation, envelope status, reminders, expiry, completion evidence,
  or an audit trail. Do not decide enforceability, fabricate signatures or consent, impersonate a
  signer, log in, send an envelope, remind, void, or download records without a real authorized
  provider, explicit user confirmation, and post-action verification.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# E-Signature Workflow Operator

Build an auditable bridge between an approved document and a real electronic-signature provider
without confusing packet preparation, submission, delivery, signing, and completion.

## Ownership boundary

This Skill owns the provider-neutral signature packet, participant/order plan, field map, identity
and consent requirements, confirmation preview, state reconciliation, and evidence handoff. It
does not own contract substance, legal enforceability, signer identity, provider authentication,
signature execution, account administration, or remote mutation.

| Need | Owner |
|---|---|
| Document lock, signer order, field map, consent plan, confirmation and audit packet | `e-signature-workflow-operator` |
| Contract drafting, legal review, jurisdiction, or enforceability | qualified legal owner |
| DOCX/PDF preparation or form-field implementation | matching document/PDF owner |
| Provider selection and authorized remote operation | `enterprise-collaboration-workbench` plus an explicit adapter |
| Identity verification, witness, notarization, or regulated signing method | approved provider and qualified domain owner |

One phase has one final owner. A provider adapter returns IDs, states, and receipts to this Skill;
it does not redefine the contract or the signature workflow.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `PREPARE` | Documents, signers, order, or fields are incomplete | needs-input packet and gap list |
| `VALIDATE` | A packet needs document, field, consent, and legal preflight | blocker report and repair set |
| `CONFIRM` | A complete packet needs final target and action preview | ready-for-confirmation packet |
| `SUBMIT` | A real provider is authorized and the user confirms the exact envelope | bounded provider handoff |
| `MONITOR` | An existing envelope needs current status or reminder planning | provider state and next authorized action |
| `RECONCILE` | Completion, failure, expiry, cancellation, or audit evidence must be verified | receipt-backed terminal packet |
| `AUDIT` | An existing workflow may have missing consent, fields, or evidence | findings and remediation plan |

Default to `PREPARE` or `VALIDATE`. Remote modes require observed provider capability and separate
action confirmation.

## Required references

Read [output-contract.md](references/output-contract.md) before returning a structured signature
packet. Read [source-attribution.md](references/source-attribution.md) for provider, legal, and
rights boundaries.

## Workflow

### 1. Lock document authority

Record workflow ID, purpose, jurisdiction, owner, approval owner, confidentiality, authoritative
document IDs, versions, hashes, locked state, attachments, and expiry. Any content edit after lock
creates a new version and invalidates prior field coordinates and confirmation.

### 2. Confirm legal and policy review

Identify the qualified owner for contract approval, signature method, consumer or employee
consent, records retention, witness, notarization, and jurisdiction requirements. Use current
authoritative verification for time-sensitive rules. This Skill cannot declare a method legally
sufficient.

### 3. Define participants and order

For each participant, record a non-secret reference, role, action, signing order, routing group,
identity method, consent requirement, language, accessibility need, delivery boundary, and allowed
delegation. Never sign, consent, or answer identity questions for another person.

### 4. Map and validate fields

Bind every signature, initial, date, text, checkbox, witness, or acknowledgement field to a locked
document, signer, page or anchor, type, requirement, and validation rule. Check overlap, clipping,
wrong signer assignment, inaccessible placement, and missing mandatory fields.

### 5. Verify provider capability and authority

Observe whether a named provider and adapter exist, whether authentication is valid, what account
and workspace are active, which identity and signing methods are supported, and whether the user
has authority for the exact action. Missing or unauthorized capability produces a local packet,
not automatic setup or login.

### 6. Present the final confirmation preview

Before submission, show document titles and hashes, recipients by safe reference, order, action,
fields, message, due date, reminder policy, expiry, visibility, data leaving the device, provider,
cost if known, cancellation behavior, and irreversible consequences. Obtain confirmation tied to
that exact version; any material change invalidates it.

### 7. Hand off one authorized provider action

Only after confirmation may an explicit adapter create, send, remind, correct, cancel, or void an
envelope. Use the adapter's current schema as command authority. Do not bundle provider login,
authentication, or software installation into the signing action.

### 8. Re-read and reconcile state

Read the envelope by returned ID. Distinguish created, submitted, delivered, viewed, signed,
declined, failed, expired, cancelled, and completed. A request ID, HTTP success, queued state, or
email notification is not completion evidence.

### 9. Preserve the audit handoff

Return document hashes, signer and field map, consent record references, confirmation ID, provider
envelope ID, state transitions, timestamps, failures, receipt verification, completed-document
reference, retention owner, and unresolved issues. Keep sensitive contacts and identity evidence
outside ordinary logs.

## Status gate

- `needs-input`: document, signer, field, provider, or authority data is incomplete.
- `needs-legal-review`: a legal, policy, identity, consent, witness, or notarization decision is pending.
- `ready-for-confirmation`: local validation passed and the exact remote action awaits user confirmation.
- `submitted` / `in-progress`: a confirmed authorized provider action has receipt-backed state.
- `completed`, `failed`, `expired`, or `cancelled`: a terminal state has been independently re-read.

Run `python3 scripts/validate_signature_workflow_packet.py <packet.json>` before claiming a ready
or remotely executed workflow.

## Non-negotiable controls

- Never fabricate a signature, initials, consent, identity result, witness, notarization, or receipt.
- Never submit a changed or unlocked document under an older confirmation.
- Never expose full contact or identity-verification data in a normal packet or log.
- Never claim completion from a send response, request ID, email, or unverified provider state.
- Never remind, correct, cancel, void, download, or share an envelope without separate authority.

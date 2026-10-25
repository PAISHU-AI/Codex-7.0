---
name: document-records-lifecycle-governor
description: >-
  Inventory, classify, name, version, deduplicate, permission, retain, hold, archive, transfer,
  and propose disposition for document and records collections through a non-destructive,
  auditable lifecycle packet. Use when shared drives, project folders, knowledge repositories,
  regulated records, or inherited archives need record classes, authoritative-copy decisions,
  retention triggers, legal holds, access plans, duplicate review, disposition proposals, and
  owner approvals. Never auto-delete, auto-move, change permissions, or decide legal retention.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Document Records Lifecycle Governor

Create a defensible records lifecycle without treating storage cleanup as permission to destroy,
move, expose, or rewrite information.

## Ownership boundary

This Skill owns provider-neutral inventory design, classification, naming/version policy,
authoritative-copy decisions, duplicate candidates, retention mapping, legal-hold checks,
permission plans, disposition proposals, and audit handoff. It does not own legal conclusions,
provider administration, remote mutation, migration execution, backup, or deletion.

| Need | Owner |
|---|---|
| Record classes, retention map, hold map, duplicate and disposition proposals | `document-records-lifecycle-governor` |
| Current legal or regulatory retention conclusion | qualified legal/compliance owner |
| Workspace inventory or remote action | `enterprise-collaboration-workbench` plus an authorized adapter |
| File migration, archive implementation, permission change, or deletion | selected implementation owner after separate approval |
| Source-content correction or knowledge ingestion | the matching document or knowledge owner |

This Skill returns a proposal-only packet. Even an approved packet is a handoff, not execution
authority.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `INVENTORY` | Repositories and ownership are unclear | scoped inventory plan and coverage gaps |
| `CLASSIFY` | Files lack record classes, naming, version, or authority rules | taxonomy and authoritative-copy policy |
| `RETENTION` | Retention triggers or review authority need definition | source-linked retention schedule |
| `HOLD` | Litigation, investigation, audit, or freeze may apply | legal-hold map and blocked actions |
| `DISPOSITION` | Records may be retained, archived, transferred, or reviewed for deletion | owner-review proposal set |
| `AUDIT` | An existing lifecycle may expose, lose, or retain information incorrectly | findings and repair plan |
| `HANDOFF` | An authorized platform owner will implement approved actions | bounded provider-neutral action manifest |

Choose one primary mode. Inventory and duplicate detection do not authorize disposition.

## Required references

Read [output-contract.md](references/output-contract.md) before returning a structured lifecycle
packet. Read [source-attribution.md](references/source-attribution.md) for policy and source
boundaries.

## Workflow

### 1. Lock scope and authority

Record repositories, systems, business owner, records owner, jurisdiction, effective date,
confidentiality, exclusions, data volume, inventory method, and authorized reviewers. Separate
business preference from policy, law, contract, litigation hold, or regulator requirement.

### 2. Build a source-preserving inventory

Capture stable file or record IDs, paths, system, owner, creator, dates, format, size, checksum,
version, classification, access, linked process, and authoritative-copy status. Do not open or
export restricted content merely to improve metadata completeness.

### 3. Define naming and version rules

Specify required tokens, date format, stable identifier, version semantics, status markers,
collision handling, supersession, and exception process. Renaming or moving remains a proposed
implementation action until separately approved.

### 4. Classify records and authoritative copies

Group records by business purpose and evidence obligation rather than extension alone. For every
class, define owner, examples, source system, authoritative copy, working-copy treatment, access
tier, retention trigger, duration, authority, and review state.

### 5. Identify duplicates without deleting

Use hashes, stable IDs, version lineage, metadata, and content similarity to form candidates.
Distinguish exact duplicate, rendition, superseded version, related attachment, and independent
record. Assign an authoritative candidate and confidence, but keep the action `proposal-only`.

### 6. Map retention and legal holds

Bind every retention rule to a triggering event, duration, unit, source authority, review owner,
and effective date. Map active holds to covered record classes and freeze any conflicting archive,
transfer, or deletion-review proposal. A hold release requires evidence from its authority.

### 7. Plan permissions

Compare current and target access by principal, group, class, repository, and sensitivity. Flag
orphaned ownership, public links, inherited overexposure, and access needed for legal holds. Do not
change permissions or copy sensitive metadata into an unsecured report.

### 8. Produce disposition proposals

For each class, propose `retain`, `archive`, `transfer`, or `review-delete`. Include affected
count, evidence, retention satisfaction, hold check, owner approval, reversibility, dependency,
and implementation owner. Use `review-delete` rather than a delete command.

### 9. Prepare implementation handoff

Return approved/rejected proposals, unresolved items, provider capability, required dry run,
backup or recovery expectation, confirmation boundary, reconciliation plan, and receipt fields.
The provider owner must independently verify target, count, visibility, permissions, and result.

## Status gate

- `needs-input`: repositories, inventory, ownership, or authoritative copies are incomplete.
- `needs-policy-review`: a retention, legal-hold, permission, or jurisdiction decision is pending.
- `proposal-ready`: the non-destructive lifecycle proposal is internally coherent for review.
- `authorized-handoff`: owner-reviewed proposals can be handed to an implementation owner, while
  all remote actions still require separate confirmation and provider authorization.

Run `python3 scripts/validate_records_lifecycle_packet.py <packet.json>` before claiming an
authorized handoff.

## Non-negotiable controls

- Never auto-delete, auto-move, auto-archive, rename, or change permissions.
- Never treat duplicate confidence as proof that a record is disposable.
- Never bypass an active legal hold or infer its release.
- Never invent retention law, policy authority, approval, inventory totals, or provider receipts.
- Never expose restricted filenames, identities, or content beyond the authorized review group.

# Content And Office P2 Skill Suite

## Read When

Before changing, routing, testing, packaging, or extending the three P2 content and office
workflow Skills promoted on 2026-07-18.

## Owner

Rule Governor + Content Expert + Office Expert + Project assistant.

## Update Trigger

A Skill boundary, output contract, validator, route, execution policy, destructive-action gate,
provider-action gate, or suite membership changes.

## Validation

Run `python3 -B scripts/validate_content_office_p2_skills.py`, then the portable-runtime and
final-release audits.

## Purpose

The suite closes three lower-frequency but high-consequence workflow gaps without creating a
generic document super-Skill:

| Skill | Owns | Does Not Own |
|---|---|---|
| `book-manuscript-editor` | manuscript charter, chapter map, developmental and line findings, continuity, author decisions, style sheet, permissions tracking, proof and production handoff | new-book authorship, legal clearance, cover or page design, printing, or remote publication |
| `document-records-lifecycle-governor` | inventory design, naming/version policy, authoritative-copy decisions, duplicate candidates, retention map, legal-hold checks, permission and disposition proposals | legal conclusions, provider administration, migration, permission mutation, archiving, moving, or deletion |
| `e-signature-workflow-operator` | locked-document packet, signer order, fields, identity/consent plan, confirmation preview, provider handoff, state reconciliation, and audit evidence | contract substance, enforceability, signer identity, provider authentication, signing, or remote envelope action without authorization |

## Routing Contract

- `PAISHU Source Route` remains the only active route.
- All three entries are in the lookup-only `Content / Creative` compatibility group.
- All three use bounded intent routing through `allow_implicit_invocation: true`; only local
  analysis and packet preparation may follow implicit selection.
- `book-manuscript-editor` requires book-scale editorial governance and keeps generic article or
  long-form writing with the existing writing owners.
- `document-records-lifecycle-governor` always emits `proposal-only`; no output from the Skill is
  an instruction or authorization to delete, move, archive, rename, or change permissions.
- `e-signature-workflow-operator` may prepare and validate a packet, but every provider login,
  upload, submission, reminder, correction, cancellation, void, download, or share action requires
  an observed authorized provider, exact preview, explicit confirmation, and reconciliation.

## Shared Delivery Contract

Every Skill contains:

- a bounded `SKILL.md` under 500 lines;
- `agents/openai.yaml` with a `$skill-name` default prompt;
- a PAISHU license and source-attribution record;
- a machine-readable output contract;
- a standard-library validator;
- four positive and negative unit tests;
- four forward-evaluation cases.

The suite validator enforces file presence, route membership, intent-routing policy, Python
syntax, evaluation fixtures, and all 12 focused unit tests. Full acceptance also requires
frontmatter, lifecycle, source-review, execution-tier, vendor-routing, portable/live parity,
package freshness, restore, and Current-package gates.

## Safety Boundaries

- No Skill invents author decisions, permissions, legal authority, retention requirements,
  legal-hold release, consent, identity verification, signatures, envelope IDs, or receipts.
- Current legal, records, identity, consent, witness, notarization, and jurisdiction requirements
  require authoritative live verification and a qualified owner.
- Unpublished manuscripts, restricted inventories, signer references, and provider evidence remain
  inside their authorized confidentiality boundary.
- A duplicate score, clean proof, API response, request ID, email, or queued state is not proof of
  disposition authority, signing completion, or production readiness.

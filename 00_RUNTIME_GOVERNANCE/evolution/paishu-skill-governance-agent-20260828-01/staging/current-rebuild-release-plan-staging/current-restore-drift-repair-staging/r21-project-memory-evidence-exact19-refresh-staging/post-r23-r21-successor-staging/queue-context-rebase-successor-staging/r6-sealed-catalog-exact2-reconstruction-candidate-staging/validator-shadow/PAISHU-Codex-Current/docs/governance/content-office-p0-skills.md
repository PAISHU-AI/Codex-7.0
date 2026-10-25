# Content And Office P0 Skill Suite

## Read When

Before changing, routing, testing, packaging, or extending the six P0 content and office
workflow Skills promoted on 2026-07-18.

## Owner

Rule Governor + Content Expert + Office Expert + Project assistant.

## Update Trigger

A Skill boundary, output contract, validator, route, execution policy, remote-action gate,
or suite membership changes.

## Validation

Run `python3 -B scripts/validate_content_office_p0_skills.py`, then the portable-runtime and
final-release audits.

## Purpose

The suite closes six workflow gaps without creating a general-purpose content super-Skill.
Each Skill owns one durable artifact or decision boundary:

| Skill | Owns | Does Not Own |
|---|---|---|
| `brand-voice-governor` | source-linked voice contract, scorecard, holdout tests, drift audit | visual identity or finished copy |
| `content-evidence-auditor` | claim ledger, source map, evidence verdict, release calibration | the final content artifact or domain-expert conclusion |
| `search-content-optimizer` | intent clusters, content gaps, page plan, search-content measurement | ranking guarantees or technical implementation |
| `editorial-publishing-workbench` | version lock, review gates, approvals, publish packet, verification | primary writing or unauthorized remote publishing |
| `scanned-document-reconstructor` | scan reconstruction, page-region traceability, confidence and visual QA | substantive correction or general document authoring |
| `document-automation-mail-merge` | merge validation, local batch generation, dry run, manifest and delivery handoff | source-data collection or unauthorized remote sending |

## Routing Contract

- `PAISHU Source Route` remains the only active route.
- All six entries are in the lookup-only `Content / Creative` compatibility group.
- All six use bounded intent routing through `allow_implicit_invocation: true`; this does
  not make them startup hooks or globally mandatory passes.
- The router selects the smallest matching owner. A named Skill invocation activates that
  Skill, subject to higher-priority safety and project rules.
- `content-evidence-auditor` is support-only when another Skill owns the final artifact.
- Remote publication and remote email delivery require separate explicit authorization,
  provider selection, authentication verification, and receipt reconciliation.

## Shared Delivery Contract

Every Skill contains:

- a bounded `SKILL.md` under 500 lines;
- `agents/openai.yaml` with a `$skill-name` default prompt;
- a PAISHU license and source-attribution record;
- a machine-readable output contract;
- a standard-library validator;
- positive and negative unit tests;
- at least three forward-evaluation cases.

The suite validator enforces file presence, route membership, intent-routing policy, Python
syntax, evaluation fixtures, and all focused unit tests. Full acceptance also requires
frontmatter, lifecycle, source-review, execution-tier, vendor-routing, portable/live parity,
package freshness, restore, and Current-package gates.

## Safety Boundaries

- No Skill bundles a provider login, credential flow, OCR engine, CMS client, or email
  provider client.
- No Skill turns missing evidence, unreadable scan regions, empty merge fields, or absent
  approval into plausible content.
- Current legal, medical, financial, policy, product, standard, or compliance claims still
  require authoritative live verification and the matching expert review.
- Personal or sensitive documents remain inside the authorized processing boundary.
- A score, confidence value, or provider success response is not proof of truth or release
  completeness by itself.


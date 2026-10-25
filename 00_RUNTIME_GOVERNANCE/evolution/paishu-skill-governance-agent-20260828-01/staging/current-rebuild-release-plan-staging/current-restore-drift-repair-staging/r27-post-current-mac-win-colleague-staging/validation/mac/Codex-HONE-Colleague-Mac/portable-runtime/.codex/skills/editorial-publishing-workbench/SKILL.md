---
name: editorial-publishing-workbench
description: >-
  Coordinate editorial intake, version lock, reviews, approvals, metadata, rights,
  accessibility, preview, publishing handoff, verification, rollback, and post-publication
  follow-up across articles, reports, newsletters, knowledge pages, scripts, and campaign
  assets. Use when content must move through a traceable multi-role release workflow. Do
  not write the primary content, assume CMS access, log in, publish remotely, or change a
  production channel without explicit authorization and provider-specific verification.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Editorial Publishing Workbench

Move a specific content version from intake to verified release without losing ownership,
evidence, rights, approvals, or rollback control.

## Ownership boundary

This Skill owns the editorial **release workflow**, not the content thesis, copy, design,
legal conclusion, CMS implementation, or remote provider.

| Need | Owner |
|---|---|
| Editorial status, gates, approvals, release packet | `editorial-publishing-workbench` |
| Draft or rewrite | matching writing, copy, report, or office Skill |
| Claim/source review | `content-evidence-auditor` |
| Brand voice system | `brand-voice-governor` |
| Enterprise document/email/calendar action | `enterprise-collaboration-workbench` plus explicit provider adapter |
| Remote CMS implementation or deployment | matching web, API, or deployment owner |

The final content owner remains responsible for the artifact. This workbench controls when
that exact version is eligible to move.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `PLAN` | A release workflow must be designed | owners, gates, schedule, rollback plan |
| `TRACK` | An artifact is moving through review | current state and blocking queue |
| `PREFLIGHT` | Release readiness must be checked | pass/revise/block decision |
| `PUBLISH-PACKET` | A human or adapter will publish | provider-neutral handoff packet |
| `VERIFY` | A release action occurred | receipt, visible checks, and incident status |

Default to a local publish packet. Remote action is a separate, explicitly authorized step.

## Required references

Read [output-contract.md](references/output-contract.md) before producing a structured
release packet. Read [source-attribution.md](references/source-attribution.md) for
provenance or redistribution questions.

## State model

Use only these states:

```text
draft -> needs-review -> approved -> published
   |          |             |
   +--------> blocked <-----+
```

State changes require evidence. A file in a "final" folder is not automatically approved,
and a provider success message is not automatically a verified publication.

## Workflow

### 1. Register the release unit

Lock:

- artifact ID, version or content hash, source path, and owner;
- audience, channel, locale, market, and intended release window;
- content type and required output formats;
- dependencies, embargoes, campaign links, and retirement date;
- who can approve content and who can authorize remote publication.

Never mix review notes from one version with another version's approval.

### 2. Build the responsibility map

Assign one accountable owner and named reviewers for evidence, subject matter, brand,
rights, legal/compliance where applicable, accessibility, design/layout, metadata, and
channel operation. Mark checks `not-applicable` only with a reason.

Do not invent an approver or treat AI review as organizational approval.

### 3. Run ordered editorial gates

Use the smallest applicable set, in this order:

1. **Substance:** purpose, audience, completeness, and internal consistency.
2. **Evidence:** claims, quotations, figures, sources, and freshness.
3. **Risk:** privacy, rights, legal/compliance, safety, and prohibited content.
4. **Voice:** brand contract, terminology, localization, and readability.
5. **Presentation:** structure, media, captions, alt text, tables, responsive layout.
6. **Metadata:** title, description, author, date, canonical identity, tags, campaign data.
7. **Navigation:** links, downloads, CTA destinations, related content, and access rules.
8. **Preview:** exact target rendering on the relevant device or channel.

A later gate cannot average away an earlier blocker.

### 4. Resolve review findings

Every finding has an owner, severity, required action, target version, and state. Group
duplicate feedback. Return unresolved conflicts to the accountable owner rather than
silently choosing the most recent comment.

After material edits, invalidate affected checks and approvals. Cosmetic changes may keep
approval only when the workflow explicitly permits it.

### 5. Approve the exact version

Approval records must identify approver, role, artifact version, decision, timestamp, and
conditions. Separate:

- editorial approval;
- legal or compliance approval;
- rights approval;
- remote publication authority.

No approval authorizes login, setup, spending, credential use, or production mutation that
was not explicitly granted.

### 6. Create the publish packet

Package the exact artifact, destination, slug or identifier, metadata, assets, scheduling
instruction, permissions, cache or distribution notes, rollback owner, and verification
checklist. For provider action, include only the provider-neutral intent until an explicitly
selected adapter confirms capabilities and authentication state.

Do not place tokens, passwords, session cookies, or private keys in the packet.

### 7. Execute only with authority

For remote publication:

1. show the intended destination and mutation;
2. confirm the approved version and rollback path;
3. obtain explicit authority for that action;
4. use the selected provider adapter or verified project tooling;
5. stop on missing setup, authentication, ambiguity, or target drift.

Never auto-install a client, sign in, create a remote resource, or retry a mutation blindly.

### 8. Verify and close

After publication, verify the public or intended-access result, exact version, metadata,
media, links, permissions, analytics marker where applicable, and cache/CDN behavior.
Record the provider receipt and visible evidence. If verification fails, stop distribution
and run the declared rollback or incident path with authority.

Schedule freshness, correction, and retirement review when the content can become stale.

## Delivery

Return current state, blockers, owners, next authorized action, and the publish packet. For
remote execution, keep the preflight decision separate from the provider receipt.

Validate a JSON packet with:

```bash
python3 scripts/validate_publish_packet.py publish-packet.json
```

## Quality gate

- Artifact ID and version are immutable throughout one release decision.
- Every required check has status and evidence.
- Material edits invalidate affected approvals.
- Approved or published states have no blocking issues.
- Remote publication is explicitly authorized and provider capability is verified.
- No credential or login state enters the packet.
- Published state includes a receipt and visible verification.
- Rollback owner, trigger, and action are usable before release.


---
name: case-study-proof-builder
description: >-
  Build, audit, refresh, and adapt evidence-backed customer, project, implementation, and
  transformation case studies from approved interviews and records. Use when a case needs
  a verified baseline, intervention, outcome, attribution boundary, source ledger, quote
  authorization, anonymization, release variants, and approval trail. Do not use for
  fictional testimonials, unsupported success stories, generic sales copy, or disclosure
  of confidential customer or project information without authority.
metadata:
  version: "1.0.0"
  author: "PAISHU"
  active_route: "PAISHU Source Route"
---

# Case Study Proof Builder

Turn project evidence into a credible case narrative without converting correlation,
memory, or sales preference into proof.

## Ownership boundary

This Skill owns the case-study proof model and integrated case narrative. It does not own
the underlying project result, customer consent, legal approval, generic campaign strategy,
or visual production.

| Need | Owner |
|---|---|
| Baseline, intervention, outcome, proof ledger, case variants | `case-study-proof-builder` |
| Claim and source audit | `content-evidence-auditor` as support |
| Sales proposition or campaign use | `content-strategy-master` or `ad-copywriter` |
| Long-form prose unrelated to case proof | `master-voice-writer` |
| Layout, PDF, deck, or media production | the matching Office / Creative owner |

Keep one final artifact owner. Sales and writing Skills may adapt presentation, but they
cannot strengthen, generalize, or detach approved claims from their proof record.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `INTAKE` | Evidence, consent, or scope is unclear | case charter and missing-proof list |
| `PROOF-MAP` | Interviews and records need reconciliation | source, metric, and claim ledger |
| `BUILD` | Proof and release boundaries are ready | complete case-study packet |
| `VARIANTS` | Approved proof needs channel versions | claim-locked long and short variants |
| `AUDIT` | An existing case may overclaim or expose data | blocker findings and repairs |
| `REFRESH` | Outcomes, permissions, or product context changed | new version and expiry decision |

Do not draft a named customer success story before release authority and confidentiality
boundaries are known.

## Required references

Read [output-contract.md](references/output-contract.md) before producing a structured case
packet. Read [source-attribution.md](references/source-attribution.md) for provenance or
reuse questions.

## Workflow

### 1. Lock subject and release authority

Record the customer or project identity, approved display name, confidentiality level,
markets, channels, audience, intended use, release owner, expiry, and whether anonymization
is mandatory. Separate interview participation, quotation approval, logo use, metric use,
and external publication; one permission does not imply the others.

### 2. Freeze the evidence set

Inventory interviews, contracts or statements of work, implementation records, support
logs, analytics, before-and-after artifacts, approvals, and prior public claims. Assign
source IDs, owners, dates, access boundaries, and usable scope. Do not expose confidential
source details in a public proof ledger.

### 3. Establish a defensible baseline

For every material metric, record the exact definition, value, unit, population, period,
collection method, and source. Separate a measured baseline from a stakeholder memory or
estimated range. If the baseline changed during the project, preserve the version used for
comparison.

### 4. Describe the intervention precisely

Record what changed, who performed it, sequence, duration, dependencies, customer effort,
parallel initiatives, and deviations. Avoid a hero narrative that assigns the result to
one product when process, people, seasonality, policy, or other systems also contributed.

### 5. Evaluate outcomes and attribution

Reconcile outcome values against the baseline and show absolute and relative changes only
when the denominator is valid. Record timeframe, exclusions, uncertainty, counterfactors,
and attribution as direct, contributing, or unknown. Unknown attribution cannot support a
causal claim.

### 6. Govern quotations and identity signals

Keep quotations exact, traceable to a source, and authorized for the declared channel.
Label paraphrases as paraphrases. Remove names, titles, images, logos, locations, and rare
details that could re-identify an anonymized subject. Never invent a customer statement.

### 7. Build the proof-led narrative

Use the smallest structure that explains the decision:

1. context and baseline;
2. challenge and constraints;
3. decision and intervention;
4. implementation and customer contribution;
5. outcomes and attribution boundary;
6. lessons, limitations, and next step.

Lead with the decision-useful proof, not praise. Keep every result statement linked to a
claim or outcome ID during review.

### 8. Produce claim-locked variants

Create only the variants needed, such as full case, one-page summary, sales proof card,
website module, or social excerpt. Preserve numbers, qualifiers, timeframe, consent, and
anonymization across every version. Shortening cannot remove a caveat that changes meaning.

### 9. Approve, expire, and refresh

Record evidence, customer or rights, subject-matter, and editorial approvals against the
exact version. Set refresh or retirement triggers for expiring permission, changing product
behavior, revised metrics, or public correction. Material edits invalidate affected
approval.

## Delivery

Return:

1. subject, use, consent, and privacy boundary;
2. source register and baseline ledger;
3. intervention and outcome map;
4. claim and quotation ledger;
5. integrated case narrative;
6. approved channel variants;
7. unresolved proof gaps and review owners;
8. version, approval, expiry, and refresh state.

Validate a JSON packet with:

```bash
python3 scripts/validate_case_study_packet.py case-study-packet.json
```

## Quality gate

- Public identity, quote, metric, logo, and channel permissions are explicit.
- Baseline and outcome use compatible definitions, units, populations, and timeframes.
- Every intervention, result, claim, and quote points to registered evidence.
- Attribution is stated as direct, contributing, or unknown rather than implied.
- Relative change includes a usable baseline and denominator.
- Anonymization removes indirect identity signals as well as names.
- Ready status has passed evidence, rights, and editorial gates.
- Every short variant preserves the approved proof and qualification boundary.

## PAISHU Content OS controlled support hook

<!-- PAISHU-CONTENT-OS-INTEGRATION:vertical:v1:proof.case-study -->
This Skill is the single final owner for `proof.case-study`. After the host has selected `case-study-proof-builder` as that owner, use `$paishu-content-production-engine` only for an explicit PAISHU Content OS request or a host-controlled system-level support pass.

Compile `paishu-content-job/v1` with `vertical_id=proof.case-study`, `primary_owner=case-study-proof-builder`, and `single_final_owner=true`. Accept only `paishu-content-engine-result/v1` whose `primary_owner` and `return_to.owner_skill` both equal `case-study-proof-builder` and whose `engine_user_visible_final_allowed` is `false`. This vertical validates the returned invariants and emits the only user-visible final.

Do not use registry presence as proof of invocation, do not let the engine select or dispatch a vertical, and do not invoke the engine for simple one-off work that does not meet the controlled support gate.


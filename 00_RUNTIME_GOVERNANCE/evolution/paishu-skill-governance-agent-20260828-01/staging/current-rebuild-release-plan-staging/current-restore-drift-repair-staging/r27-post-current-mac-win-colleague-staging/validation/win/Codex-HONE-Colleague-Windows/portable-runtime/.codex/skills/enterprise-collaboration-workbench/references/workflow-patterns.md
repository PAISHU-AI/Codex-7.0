# Collaboration Workflow Patterns

Read When: The collaboration outcome is knowledge capture, meeting preparation or notes,
workspace research, spec-to-task conversion, support triage, email, or internal updates.

These patterns define the local artifact before any provider is selected. A local draft
does not authorize reading a remote workspace or creating, updating, sharing, or sending
anything.

## Common Intake

Capture only what the task needs:

- purpose, audience, target workspace or local destination;
- source set and date range;
- desired artifact and level of detail;
- confidentiality, redaction, retention, and citation requirements;
- whether this is a new artifact or an update to an existing one;
- exact remote action, if any, and whether it has been authorized.

When destination schemas or templates are unknown, produce a local structured draft and
list the required fields rather than inventing a remote database shape.

## Knowledge Capture

1. Classify the artifact as decision, how-to, FAQ, learning note, or reference document.
2. Check for an existing canonical artifact before creating a duplicate.
3. Extract verified facts, decisions, actions, rationale, alternatives, prerequisites,
   edge cases, owners, freshness, and source links as applicable.
4. Structure for the audience. Decisions need alternatives and rationale; how-tos need
   steps and failure cases; FAQs need concise answers plus deeper links.
5. Add related-artifact links and a short change note when updating existing knowledge.
6. Keep unknowns explicit and preserve source authority; a collaboration platform is not
   automatically the <UserName> local knowledge authority.

## Meeting Lifecycle

### Prepare

- Confirm objective, decisions or outputs needed, attendees, duration, date, prior
  materials, blockers, and preparation asks.
- Select a format such as status, decision, planning, retrospective, one-to-one, or
  ideation.
- Build an agenda whose items have an owner, timebox, evidence or pre-read, and expected
  output. Separate cited facts from recommendations.

### Convert Notes

- Preserve meaning while normalizing obvious transcript noise; never silently rewrite a
  disputed quotation.
- Produce summary, decisions, open questions, risks or blockers, and action items.
- Every action needs an owner and concrete next step. Mark due date and commitment as
  missing rather than inventing them.
- Keep names consistent and flag ambiguous speakers, dates, or commitments.

### Analyze Communication

- Use only when the user requests analysis and the source has adequate speaker labels,
  timestamps, and scope.
- Define the behavior or metric before measuring it. Report coverage, counts or ranges,
  source locations, counterexamples, and confidence.
- Pair each supported pattern with impact and a practical alternative. Include strengths
  as well as improvement areas.
- Avoid personality diagnosis, unsupported benchmarks, or performance judgments from a
  small or selectively provided sample.

## Workspace Research

1. Confirm the research question, scope, time boundary, and decision the output supports.
2. Search broadly enough to find candidates, then fetch and inspect only the relevant
   sources. Maintain source IDs or paths as an evidence ledger.
3. Choose a format: quick brief, single-topic synthesis, option comparison, or deep
   report.
4. Organize by question or theme. Distinguish evidence, interpretation, contradiction,
   gap, and recommendation.
5. Cite material claims near the claim and finish with risks, open questions, and next
   actions. Update the source ledger when the artifact changes.

## Spec To Implementation

1. Extract requirements, acceptance criteria, constraints, priorities, dependencies,
   exclusions, and unresolved assumptions from the authoritative spec.
2. Put ambiguities in a clarification block before converting them into tasks.
3. Choose a lightweight plan for a small change or a phased plan for a feature,
   migration, or cross-team change.
4. Create reviewable tasks with an action-led title, context, objective, acceptance
   checks, dependencies, owner when known, and source links.
5. Maintain traceability among spec, plan, task, decision, and verification evidence.
   Track blockers and status changes without fabricating progress.

## Support Triage

- Extract product surface, issue type, customer impact, urgency, reproduction evidence,
  blockers, plan/SLA facts when provided, privacy risk, and confidence.
- Return category, priority with rationale, missing evidence, internal diagnostic next
  step, and optional response draft.
- A response draft should acknowledge, restate the issue accurately, request only the
  missing evidence, and avoid promises or invented resolution dates.
- Redact personal or account data before moving content to another audience.

## Email And Internal Communication

- Confirm goal, audience, sensitivity, tone, length, must-include facts, prohibited
  claims, and call to action.
- Select the actual format: direct email, status update, Progress/Plans/Problems,
  leadership brief, FAQ, incident update, project update, or newsletter.
- Put the decision or requested action early, keep evidence and ownership explicit, and
  use variants only when the requested tone or length is genuinely ambiguous.
- Verify names, dates, links, commitments, and escalation language. Never over-promise.

## Artifact Contract

Return:

```yaml
mode: capture | meeting | research | spec-to-task | support | communication
sources: inspected source IDs, paths, or user-provided material
artifact: local draft or verified remote object
facts_and_decisions: observed content only
unknowns: missing or contradictory information
actions: owner, next step, due date if supplied, and status
remote_operation: none, proposed, authorized, completed, failed, or unverified
verification: local checks or remote read-back
```

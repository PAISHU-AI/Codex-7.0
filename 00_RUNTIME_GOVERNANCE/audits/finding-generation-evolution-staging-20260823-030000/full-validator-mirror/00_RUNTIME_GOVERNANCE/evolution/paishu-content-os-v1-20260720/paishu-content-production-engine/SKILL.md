---
name: paishu-content-production-engine
description: >-
  Shared PAISHU Content OS support engine for compiling and validating
  paishu-content-job/v1 packets, assembling evidence-bound writing method kernels,
  running adversarial editing and the 50-point release gate, and returning one
  engine packet to the already selected vertical writing Skill. Use explicitly
  when a PAISHU content task needs system-level planning, creation, rewriting,
  diagnosis, or channel adaptation. It never replaces the vertical final owner.
license: Proprietary
metadata:
  version: "1.0.0-candidate"
  author: "PAISHU"
  active_route: "PAISHU Source Route"
  activation: "explicit-only"
  role: "support-only"
---

# PAISHU Content OS

`paishu-content-production-engine` is the shared production engine for high-stakes
PAISHU content. It turns grounded source material into a validated content job,
applies reusable method kernels, and returns one controlled packet to the vertical
Skill that already owns the final deliverable.

It is not a global router, a second final writer, a background process, or a
replacement for existing article, speech, commercial, research, policy, tender,
case-study, ecommerce, manuscript, or personal-IP Skills.

## Activation boundary

Use this Skill only when all conditions are true:

- the user explicitly requests PAISHU Content OS or the selected vertical invokes
  this support contract;
- the host or calling workflow has selected exactly one vertical from
  `generated/vertical-registry-v1.json`;
- the final deliverable remains owned by that vertical;
- related local knowledge has been read and at least one source is available.

Reject the engine route for literal translation, API documentation, formatting-
only work, still-image-only work, or a one-off writing preference that does not
need system-level content production.

## Accepted contract

Accept only `paishu-content-job/v1` as defined in
`contracts/paishu-content-job-v1.schema.json`. The job must lock:

- one vertical ID, one matching primary owner, and `single_final_owner=true`;
- audience, situation, old model, new model, and desired action;
- one source-supported proposition and its explicit boundary;
- source references plus a claim ledger that distinguishes facts, hypotheses,
  inferences, recommendations, and illustrations;
- one primary register, forbidden patterns, structure jobs, quality tier, and
  rights/compliance limits;
- mandatory kernels `K00`, `K01`, `K04`, and `K09`.

The Skill itself remains explicit-only through `agents/openai.yaml`. Its runtime
policy must keep `allow_implicit_invocation: false`; folder presence never turns
this support engine into an implicit router.

Return `needs-input` when sources, audience, proposition, or authorization are
missing. Never fill user-specific facts from generic knowledge.

## Modes

- `PLAN`: stabilize proposition, reader migration, evidence, and structure.
- `CREATE`: produce a new source-grounded draft packet.
- `REWRITE`: preserve facts and intent while rebuilding weak structure or prose.
- `DIAGNOSE`: score failures and return the highest-leverage repair plan.
- `ADAPT`: change channel container only after the primary content passes.

Run one primary mode per job. `ADAPT` may not repair an unqualified source draft.

## Production pipeline

1. **Knowledge gate**: confirm sources, rights, freshness, and review requirements.
2. **Job compile**: validate the packet and the single final owner.
3. **Proposition**: reduce the content to one specific, bounded, defensible truth.
4. **Reader migration**: map old model to attention break, new model, trust, action.
5. **Claim ledger**: bind claims to sources and mark uncertainty or review needs.
6. **Structure**: assign one psychological or decision task to every section.
7. **Kernel assembly**: load mandatory kernels, then only relevant optional ones.
8. **Adversarial edit**: attack replaceability, evidence jumps, abstraction,
   artificial emotion, predictable structure, forced quotes, CTA overreach, and
   channel mismatch.
9. **Voice and adaptation**: vary rhythm and relationship without changing facts,
   numbers, terms, quotations, scope, or promise strength.
10. **Release gate**: apply `references/content-quality-gate-v1.md`.

The method definitions and their loading boundaries live in
`references/method-kernels.md`. Method-source names never appear in user-facing
copy unless the task requires attribution.

## Output contract

Return one internal `engine_packet` to the selected vertical with:

```text
schema_version: paishu-content-engine-result/v1
job_id: <input job_id>
vertical_id: <validated vertical>
primary_owner: <validated owner>
quality_tier: standard | flagship
release_status: ready | needs-input | needs-review | rewrite-required | blocked
hard_blockers: []
dimension_scores: <ten dimensions, 0-5 each>
total_score: <exact sum, 0-50>
highest_leverage_repair: <single next repair or null>
invariants: <facts, claims, terms, boundaries and promises that may not drift>
content_payload: <blueprint, draft, diagnosis or adaptations>
return_to:
  owner_skill: <same validated primary owner>
  single_final_owner: true
  engine_user_visible_final_allowed: false
```

The closed machine contract is
`contracts/paishu-content-engine-result-v1.schema.json`; the valid reference
packet is `examples/content-engine-result.valid.json`. Reject unknown statuses,
missing or extra score dimensions, score/total mismatch, unknown hard blockers,
incomplete invariants, internal prompt/tool/reasoning leakage, a mismatched return
owner, or any attempt by the support engine to emit the user-visible final.

The vertical owner interprets domain constraints and emits the only user-visible
final draft. Support owners return calibration packets only.

## Release rules

- `standard`: at least 42/50, every dimension at least 3, zero hard blockers.
- `flagship`: at least 46/50, every dimension at least 4, zero hard blockers.
- A score never overrides a source, rights, routing, impersonation, regulated-
  review, false-claim, internal-leakage, or semantic-drift blocker.
- Do not expose internal scores unless the user requests diagnosis.
- Do not claim publication, approval, installation, or execution that did not occur.

## Validation

Before promotion or after any contract change, run:

```bash
python3 scripts/validate_content_os.py validate-skill --skills-root <portable-skills-root>
python3 scripts/validate_content_os.py validate-result examples/content-engine-result.valid.json
python3 -B -m unittest discover -s tests
```

The validator is deterministic, network-free, and standard-library only. It does
not generate content or dispatch another Skill.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.

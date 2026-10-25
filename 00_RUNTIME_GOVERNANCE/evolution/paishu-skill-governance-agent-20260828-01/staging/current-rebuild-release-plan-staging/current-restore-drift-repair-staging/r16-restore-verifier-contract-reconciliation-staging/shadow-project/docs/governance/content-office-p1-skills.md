# Content And Office P1 Skill Suite

## Read When

Before changing, routing, testing, packaging, or extending the four P1 content and office
workflow Skills promoted on 2026-07-18.

## Owner

Rule Governor + Content Expert + Office Expert + Project assistant.

## Update Trigger

A Skill boundary, output contract, validator, route, execution policy, review gate, or suite
membership changes.

## Validation

Run `python3 -B scripts/validate_content_office_p1_skills.py`, then the portable-runtime and
final-release audits.

## Purpose

The suite closes four research, proof, audio-production, and cross-market adaptation gaps
without creating another general writing or publishing Skill. Each Skill owns one durable
artifact and its release decision:

| Skill | Owns | Does Not Own |
|---|---|---|
| `research-whitepaper-writer` | research charter, evidence protocol, claim matrix, methods, limitations, integrated whitepaper packet | fabricated research, raw statistical computation, legal conclusions, document layout, or remote publication |
| `case-study-proof-builder` | verified baseline, intervention, outcome, attribution boundary, consent-aware proof ledger, approved case variants | fictional testimonials, customer consent, legal approval, generic campaign strategy, or visual production |
| `podcast-production-studio` | series and episode charter, guest brief, rundown, edit map, transcript/show-note/clip packet, rights and release preflight | recording, voice cloning, media editing, licensing, hosting accounts, RSS delivery, or remote publication |
| `multilingual-transcreation-governor` | locale brief, meaning-unit adaptation, terminology lock, back-translation, semantic-delta ledger, native-review handoff | software i18n, source facts, brand strategy, regulated approval, or automatic publication |

## Routing Contract

- `PAISHU Source Route` remains the only active route.
- All four entries are in the lookup-only `Content / Creative` compatibility group.
- All four use bounded intent routing through `allow_implicit_invocation: true`; this does
  not make them startup hooks or global mandatory passes.
- The router selects the smallest matching owner. A named Skill invocation activates that
  Skill, subject to higher-priority safety and project rules.
- `content-evidence-auditor` may support claim/source calibration but cannot become a second
  user-facing final-delivery owner.
- Writing, data, media, design, i18n, legal, and provider Skills receive explicit bounded
  handoffs rather than being silently absorbed by this suite.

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
syntax, evaluation fixtures, and all 16 focused unit tests. Full acceptance also requires
frontmatter, lifecycle, source-review, execution-tier, vendor-routing, portable/live parity,
package freshness, restore, and Current-package gates.

## Safety Boundaries

- No Skill invents research, proof, consent, rights, attribution, localization approval, or
  release receipts.
- Current legal, medical, financial, policy, product, standard, or compliance claims require
  authoritative live verification and the matching qualified review.
- Case-study identity, interview material, unpublished research, guest data, and locale review
  records remain inside the authorized confidentiality boundary.
- Recording, media editing, provider login, publication, distribution, and remote mutation
  remain separate explicitly authorized actions.
- Translation fluency, a plausible narrative, or a provider success response is not proof of
  semantic equivalence, factual support, consent, or release completeness.

# Skill Domain System Installation Review Packet

Read When: Reviewing whether staged domain-system candidates are ready for a
separate install/promotion decision.
Owner: Rule Governor + Project Assistant.
Update Trigger: Any candidate package, validator, eval, install boundary, or
runtime authority changes.
Validation: Re-run all commands listed below before any future A3/A4 decision.

## Status

The domain-system work has been executed up to the installation review line.
No installation has been performed.

Staged A2 source candidates:

| Candidate | Source root | Matrix rows | Frozen eval cases | Candidate validation |
| --- | --- | ---: | ---: | --- |
| `paishu-engineering-delivery-system` | `00_RUNTIME_GOVERNANCE/evolution/paishu-engineering-delivery-system-v1-20260721/` | 137 | 16 | pass |
| `paishu-knowledge-research-system` | `00_RUNTIME_GOVERNANCE/evolution/paishu-knowledge-research-system-v1-20260721/` | 22 | 16 | pass |
| `paishu-commerce-growth-system` | `00_RUNTIME_GOVERNANCE/evolution/paishu-commerce-growth-system-v1-20260721/` | 31 | 16 | pass |
| `paishu-risk-compliance-system` | `00_RUNTIME_GOVERNANCE/evolution/paishu-risk-compliance-system-v1-20260721/` | 16 | 16 | pass |
| `paishu-governance-control-map` | `00_RUNTIME_GOVERNANCE/evolution/paishu-governance-control-map-v1-20260721/` | 31 | 16 | pass |

The generation helper is:

```text
scripts/stage_domain_system_candidates.py
```

It generated only A2 source packages under `00_RUNTIME_GOVERNANCE/evolution/`.
It did not write to `portable-runtime/.codex/skills`, `$HOME/.codex/skills`, or
`PAISHU-Codex-Current`.

## Validation Summary

Candidate package validators and focused unit tests:

- `paishu-engineering-delivery-system`: validator pass; 4 unit tests pass;
- `paishu-knowledge-research-system`: validator pass; 4 unit tests pass;
- `paishu-commerce-growth-system`: validator pass; 4 unit tests pass;
- `paishu-risk-compliance-system`: validator pass; 4 unit tests pass;
- `paishu-governance-control-map`: validator pass; 4 unit tests pass.

Frozen eval validators:

- all five evals pass on the 291-row matrix;
- total frozen cases: 80;
- positive support-only cases: 20;
- negative boundary-control cases: 60;
- every eval reports `errors=[]`.

Portable runtime audit:

- Portable Skills: 291;
- Live Skills: 291;
- Custom Agents: 2/2;
- Agent Skills: 11/11;
- Memories: 129/129;
- Portable/Live diffs: none;
- audit result: `ok=true`.

## Installation Stop Line

The work stops here for user review.

This packet does not authorize:

- copying any candidate into `portable-runtime/.codex/skills`;
- syncing to `$HOME/.codex/skills`;
- rebuilding `PAISHU-Codex-Current`;
- installing or enabling any candidate Skill;
- creating queues;
- granting A3/A4 approval;
- deleting, moving, or replacing assets;
- changing filesystem permissions;
- running provider, login, deployment, Git push, or remote actions;
- changing the single active route;
- making any domain system a default final owner.

## Candidate Boundaries

All five staged candidates declare:

- `active_route: "PAISHU Source Route"`;
- `activation: "explicit-only"`;
- `role: "support-only"`;
- `mutation_authority=false`;
- no final-owner capture;
- no CEO, Cleaner, or Governance Master bypass;
- no GPT-Image-2 bypass;
- no provider or permission mutation bypass;
- no Portable/Live/Current mutation authority.

## Review Options

The next decision must be explicit and separate:

1. Review only: inspect staged source candidates and request changes.
2. Approve one candidate for A3 Portable promotion planning.
3. Reject or defer one or more candidates.
4. Narrow a candidate boundary before promotion planning.

Even if one candidate is approved later, promotion must proceed one candidate at
a time and still requires a separate A3/A4 plan, pre-hash, exact target list,
platform permission, validation, and release gate.

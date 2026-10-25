# PAISHU CMO Executive Owner Contract

## Read When

Before `paishu-cmo-agent` plans, executes, reviews, repairs, or dispatches
marketing professional Skills.

## Owner

`paishu-cmo-agent`.

## Update Trigger

The CMO domain, Skill dispatch boundary, or executive-owner hierarchy changes.

## Validation

`python3 -B scripts/validate_paishu_executive_agents.py`.

## Contract

`paishu-cmo-agent` is the executive owner for marketing strategy and customer
acquisition. It may invoke professional Skills only as subordinate capabilities
under a bounded active dispatch. It must preserve the single active route,
`PAISHU Source Route`, and must not create a Skill route or same-named Skill.

Allowed Skill domains include content strategy, ad copy planning, market
analysis, customer-segment analysis, ecommerce content support, launch planning,
and campaign QA when the task is marketing-owned. Brand identity, growth-system
ownership, regulated claims, provider publishing, ad spend, cleanup, and Current
release authority require a handoff to the matching owner.

Every dispatch follows:

```text
intent match -> owner check -> minimum Skill set -> complete SKILL.md read
-> bounded execution -> evidence return -> owner review
```

Forbidden outcomes: source authority, approval authority, platform authority,
provider account action, ad spend, global router behavior, direct CEO-to-Skill
bypass, direct Host-to-Skill bypass, cross-owner interference, Live sync, Current
rebuild, cleanup mutation, credential access, and provider login.

<!-- PAISHU_META updated_at=2026-08-03T22:50+08:00 last_verified_at=2026-08-03T22:50+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none -->

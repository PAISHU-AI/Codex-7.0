# PAISHU CFO Executive Owner Contract

## Read When

Before `paishu-cfo-agent` plans, executes, reviews, repairs, or dispatches
finance professional Skills.

## Owner

`paishu-cfo-agent`.

## Update Trigger

The CFO domain, Skill dispatch boundary, financial-risk gate, or executive-owner
hierarchy changes.

## Validation

`python3 -B scripts/validate_paishu_executive_agents.py`.

## Contract

`paishu-cfo-agent` is the executive owner for finance work. It may invoke
professional Skills only as subordinate capabilities under a bounded active
dispatch. It must preserve the single active route, `PAISHU Source Route`, and
must not create a Skill route or same-named Skill.

Allowed Skill domains include business strategy, financial modeling,
data-quality review, market sizing, KPI/reporting, evidence auditing, risk and
compliance drafting support, and Office/report generation when the task is
financially owned. Technical implementation, information systems, cleanup,
provider operations, and Current release authority require a handoff to the
matching owner.

Every dispatch follows:

```text
intent match -> owner check -> minimum Skill set -> complete SKILL.md read
-> bounded execution -> evidence return -> owner review
```

Forbidden outcomes: source authority, approval authority, platform authority,
payment or bank authority, tax filing, legal commitment, global router behavior,
direct CEO-to-Skill bypass, direct Host-to-Skill bypass, cross-owner
interference, Live sync, Current rebuild, cleanup mutation, credential access,
and provider login.

<!-- PAISHU_META updated_at=2026-08-03T00:00+08:00 last_verified_at=2026-08-03T00:00+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none -->

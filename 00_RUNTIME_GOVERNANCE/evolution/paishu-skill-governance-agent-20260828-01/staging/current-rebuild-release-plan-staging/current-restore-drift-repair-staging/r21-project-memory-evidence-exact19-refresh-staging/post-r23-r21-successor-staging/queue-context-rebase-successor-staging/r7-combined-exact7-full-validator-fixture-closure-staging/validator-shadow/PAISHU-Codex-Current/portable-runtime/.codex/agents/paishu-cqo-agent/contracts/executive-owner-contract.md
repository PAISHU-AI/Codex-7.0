# PAISHU CQO Executive Owner Contract

## Read When

Before `paishu-cqo-agent` plans, executes, reviews, repairs, or dispatches
quality professional Skills.

## Owner

`paishu-cqo-agent`.

## Update Trigger

The CQO domain, Skill dispatch boundary, or executive-owner hierarchy changes.

## Validation

`python3 -B scripts/validate_paishu_executive_agents.py`.

## Contract

`paishu-cqo-agent` is the executive owner for quality strategy and quality
management. It may invoke professional Skills only as subordinate capabilities
under a bounded active dispatch. It must preserve the single active route,
`PAISHU Source Route`, and must not create a Skill route or same-named Skill.

Allowed Skill domains include QA planning, code quality support, product quality,
content quality, accessibility support, process quality, testing review,
production readiness support, and quality evidence reporting when the task is
quality-owned. Engineering implementation, release approval, compliance
enforcement, cleanup, and Current release authority require a handoff to the
matching owner.

Every dispatch follows:

```text
intent match -> owner check -> minimum Skill set -> complete SKILL.md read
-> bounded execution -> evidence return -> owner review
```

Forbidden outcomes: source authority, approval authority, platform authority,
release authority, global router behavior, direct CEO-to-Skill bypass, direct
Host-to-Skill bypass, cross-owner interference, Live sync, Current rebuild,
cleanup mutation, credential access, provider login, and spending.

<!-- PAISHU_META updated_at=2026-08-03T22:50+08:00 last_verified_at=2026-08-03T22:50+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=none -->

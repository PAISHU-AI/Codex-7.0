"""Blank target-owned personal memory templates for colleague initialization."""


def profile_template(owner_name: str, brand_name: str) -> str:
    return f"""# Personal Profile Template

Owner: {owner_name}
Brand or workspace name: {brand_name}
Status: draft

Fill this in gradually with the user's own choices.

## Communication

- Preferred name:
- Language:
- Tone:
- Output folder:

## Workflows

- Repeated tasks worth turning into Skills:
- Tools used:
- External providers that need separate approval:

## Boundaries

- Never store secrets here.
- Never copy another user's memories or private facts here.
- Mark unverified claims as pending source.
"""


def personal_memory_readme(owner_name: str, brand_name: str) -> str:
    return f"""# {brand_name} Personal Memory

Owner: {owner_name}
Status: blank target-owned framework

This folder is the user's editable long-term memory layer for this workspace.
It starts with templates only and contains no source-owner memory. Fill it with
reviewed, durable facts that improve future work.

## Files

- `MEMORY.md`: compact index of durable facts and the file that owns each fact.
- `PROFILE.md`: communication preferences, recurring workflows, and boundaries.
- `WORKING_STYLE.md`: collaboration and delivery preferences proven by use.
- `DECISIONS.md`: durable decisions, scope, evidence, and supersession notes.

## Rules

- Keep only stable, reusable information supplied or approved by this user.
- Do not store secrets, credentials, raw chats, private account exports, or
  another person's memory.
- Add source and verification dates when a fact may become stale.
- Replace or supersede obsolete entries instead of keeping conflicting truths.
- This workspace framework does not automatically write global
  `$HOME/.codex/memories`; global promotion remains a separate reviewed action.
"""


def memory_index_template(owner_name: str, brand_name: str) -> str:
    return f"""# {brand_name} Memory Index

Owner: {owner_name}
Status: blank
Last reviewed: pending

## Stable Profile

- Preferred name: pending
- Primary language: pending
- Default output style: pending

## Working Preferences

- See `WORKING_STYLE.md`.

## Durable Decisions

- See `DECISIONS.md`.

## Knowledge Authority

- Approved source roots: pending
- Facts requiring re-verification: pending
"""


def working_style_template(owner_name: str) -> str:
    return f"""# Working Style

Owner: {owner_name}
Status: blank

Record only preferences demonstrated in real work or explicitly stated by the
owner.

## Communication

- Preferred response length: pending
- Preferred structure: pending
- Terms or endings to use: pending

## Execution

- Default autonomy boundary: pending
- Validation expected before delivery: pending
- Actions that always require confirmation: pending

## Deliverables

- Default delivery folders: pending
- Preferred editable formats: pending
- Retention and version rules: pending
"""


def decisions_template(owner_name: str) -> str:
    return f"""# Durable Decisions

Owner: {owner_name}
Status: blank

Add one reviewed decision per section.

## Decision Template

- Decision:
- Scope:
- Source or evidence:
- Decided at:
- Last verified at:
- Supersedes:
- Superseded by:
"""

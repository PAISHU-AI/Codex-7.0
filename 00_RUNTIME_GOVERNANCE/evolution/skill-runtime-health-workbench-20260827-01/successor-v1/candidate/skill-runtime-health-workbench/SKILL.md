---
name: skill-runtime-health-workbench
description: "Use only when explicitly asked to inspect the runtime status, health, activity evidence, or repair plan of 1-5 exact local Agent Skill targets. Do not use for general Skill questions, broad inventories, global governance, installation, deletion, publishing, or Portable/Live/Current work."
---

# Skill Runtime Health Workbench

## Purpose

Diagnose one to five exact local Skill targets without changing them. Separate
what exists now, what is healthy, and what has evidence of runtime activity.
Produce a mutation-free repair plan when a concrete local defect is found.

## Explicit-Only Boundary

- Run only after the user explicitly names this Skill or explicitly requests a
  bounded check of one to five exact Skill targets.
- Do not treat the word "skill" or a general question about Skill rules as a
  trigger.
- Never run as a daemon, scheduled task, startup scan, background monitor, or
  whole-environment inventory.
- Route broad Skill-pack governance, G01-G15, Portable, Live, Current, global
  roots, installation, deletion, publication, permissions, and provider work to
  the applicable governance owner.

## Modes

- `status`: existence, readability, encoding, Frontmatter, enablement evidence,
  discoverability evidence, and scope conflicts.
- `health`: structure, metadata, local references, declared dependency evidence,
  routing evidence, safety boundaries, and runtime discovery evidence.
- `activity`: report `discoverable`, `eligible`, `invoked_observed`, and
  `fresh_session_verified` independently.
- `repair_plan`: generate exact, hash-bound, non-authorizing repair proposals.
- `verify`: rerun the same read-only checks after a separately authorized repair.

## Workflow

1. Freeze one to five absolute, exact target directories and exclusions.
2. Reject targets with a symlink at any existing path component, and evaluate
   both the declared and resolved paths against the governed
   Portable/Live/Current boundary.
3. Read only each target's `SKILL.md`. Check referenced local paths by metadata
   only; do not read their contents.
4. Accept activity and dependency facts only from a strict evidence JSON file.
5. Run `scripts/diagnose.py` with the selected mode and exact targets.
6. Return `paishu-skill-health/local-diagnostic-v1` JSON.
7. If repair is requested, stop at a plan with `mutation_authority=false` and
   `approval_required=A2`. When a finding is non-repairable or belongs to a
   governed surface, emit a typed blocked/manual-review next action instead of
   suggesting approval.

## Evidence Rules

- File mtime is asset-change metadata, never invocation evidence.
- `discoverable` means the current registry or catalog explicitly lists the
  target.
- `eligible` means the target is enabled and its invocation policy permits the
  tested route.
- `invoked_observed` needs an observable current-task invocation receipt.
- `fresh_session_verified` needs a new-session discovery receipt bound to the
  tested Skill bytes or registry state.
- Missing evidence is `manual_check` or `unavailable`, never `pass`.
- Do not retain raw prompts, conversations, secrets, credentials, tool payloads,
  or browser/account state as evidence.

## Diagnostic Command

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/diagnose.py \
  --mode health \
  --target /absolute/path/to/exact-skill \
  --evidence /absolute/path/to/redacted-evidence.json
```

The evidence file may contain only:

```json
{
  "skills": {
    "/absolute/path/to/exact-skill": {
      "discoverable": true,
      "eligible": true,
      "invoked_observed": null,
      "fresh_session_verified": null,
      "dependencies": {"python-module": true}
    }
  }
}
```

Boolean `false` is negative evidence. `null` means evidence is unavailable.

## Repair Boundary

A repair plan must bind every mutable Finding to an exact target file, its
SHA-256 pre-hash, the Finding ID, intended minimal action, and the plan digest.
It must state `mutation_authority=false` and `approval_required=A2`. This Skill
never applies a plan. A later executor needs explicit user approval for the exact
targets and digest plus unchanged pre-hashes and independent platform permission.

## Output

Return JSON conforming to `references/output-schema.json`. Keep these conclusions
separate:

- status facts;
- health status, nullable score, and evidence coverage;
- four independent activity evidence fields;
- Findings and residual risk;
- optional mutation-free repair plan;
- the single typed, Finding-bound next safe action.

Do not claim that format validity proves discovery, that discovery proves
invocation, or that a current-session result proves fresh-session readiness.

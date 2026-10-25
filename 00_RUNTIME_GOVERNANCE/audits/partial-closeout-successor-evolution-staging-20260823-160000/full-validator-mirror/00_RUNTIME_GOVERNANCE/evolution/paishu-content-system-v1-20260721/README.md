# PAISHU Content System A3 Portable Promotion Candidate

Read When: Before reviewing, validating, promoting, or packaging the PAISHU Content System ecosystem candidate.

Owner: Rule Governor + Project assistant + Runtime Agent Expert.

Status: A3 approved for narrow Portable promotion of `paishu-content-system-engine` only.

## Purpose

PAISHU Content System is the proposed ecosystem-level content production system.
It merges the existing PAISHU Content OS candidate with current content chains,
content/office suites, writing stack, ecommerce six-blades, and cross-format
content-asset rules into one governed source asset.

It keeps the GPT-Image-2 still-image system unchanged. The only allowed
connection is a handoff contract:

```text
PAISHU Content System
  -> paishu-content-visual-brief/v1
  -> paishu-content-to-image-handoff/v1
  -> selected GPT-Image-2 vertical owner
  -> paishu-image-job/v1
  -> gpt-image-2-visual-engine
```

The content system never calls the system built-in GPT-Image-2 surface directly
and never edits `gpt-image-2-visual-engine` internals.

## Candidate Files

- `paishu-content-system-engine/SKILL.md`
- `paishu-content-system-engine/contracts/content-system-registry.source.json`
- `paishu-content-system-engine/contracts/ecosystem-integration-v1.json`
- `paishu-content-system-engine/contracts/paishu-content-visual-brief-v1.schema.json`
- `paishu-content-system-engine/contracts/paishu-content-to-image-handoff-v1.schema.json`
- `paishu-content-system-engine/generated/content-system-registry-v1.json`
- `paishu-content-system-engine/examples/content-to-image-handoff.valid.json`
- `paishu-content-system-engine/examples/visual-brief.valid.json`
- `paishu-content-system-engine/scripts/validate_content_system.py`
- `paishu-content-system-engine/tests/test_content_system.py`
- `plans/A2-staging-plan.json`

## Promotion Boundary

A3 may promote only `paishu-content-system-engine` to
`portable-runtime/.codex/skills/paishu-content-system-engine`. Live sync and
Current rebuild remain separate A4 work.

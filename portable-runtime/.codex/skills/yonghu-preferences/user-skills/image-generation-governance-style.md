---
name: image-generation-governance-style
description: >-
  Global PAISHU still-image routing, built-in image provenance boundary, vertical
  registry, completion fingerprint, and more-than-three Skill Factory hook.
version: "1.0.0"
license: Proprietary
---

# Image Generation Governance Style

Read When: A task creates, edits, localizes, varies, or quality-checks a still
image, or when an upstream workflow needs a still-image handoff.

Owner: Rule Governor + Multimedia Expert.

Update Trigger: The engine contract, a vertical owner manifest, repetition
threshold, or still-image execution boundary changes.

Validation: Run `scripts/validate_gpt_image_skill_system.py` from the project
root and require the generated registry check plus focused repetition tests.

## Canonical Flow

1. Determine the semantic image-demand class without storing the user's prompt.
2. Read the generated `image-generation-registry/v1` and select exactly one
   vertical owner. Do not maintain a handwritten vertical list in the engine.
3. The vertical compiles `paishu-image-job/v1`; only
   `gpt-image-visual-engine` may invoke the system built-in image surface.
   The job and result must declare `model_execution_path =
   system-built-in-gpt-image-surface`, `softwareAgent.name = ChatGPT`, and
   `softwareAgent.version = gpt-image`.
4. The engine returns `paishu-image-result/v1`; the vertical performs its declared
   QA profile. Exact text requires region-by-region glyph QA.
5. If the built-in surface is unavailable, return status unavailable or
   manual_check. Do not switch execution paths.

The engine is a thin support capability, not a global router and not a domain
strategy owner. Every vertical is self-describing through
`references/image-generation-manifest.json`.

## Hard Boundaries

- No external image API, HTTP client, SDK, vendor adapter, or alternate still-image
  execution path may enter this governed flow.
- No generated SVG, HTML/CSS, Canvas, or Python-rendered image may be substituted
  for a model result. Exact-layout code-rendered cards and pages are a separately
  named deliverable class and must never be reported as output attributed to
  `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image`.
- Transparency is ask-first. Do not silently remove a background, post-process an
  alpha channel, or promise transparent output without confirmation and QA.
- Video-only tooling may remain only in an explicitly isolated video workflow and
  can never be selected for a still image.

## One Completion Occurrence Per User Task

After a supported still-image task is completed and validated, record at most one
redacted occurrence for the dominant semantic demand class, not one per image,
variant, retry, or asset. Use
`scripts/image_generation_governance.py`; the payload may contain only opaque task
and run IDs, UTC time, one demand-class slug, completion/support status, a hash of
redacted completion evidence, and three explicit false privacy flags.

Never store raw prompts, source or generated images, attachments, personal or
customer identity, hidden instructions, tool payloads, credentials, or absolute
source paths. Partial, unavailable, and unsupported tasks do not count.

Counts 1 through 3 do not create a candidate. The first eligible task at or after
the fourth supported completion qualifies when at least two independent run IDs
exist. This is normally the fourth task; if independent-run evidence arrives
later, qualification occurs on that later task. Re-recording the same task does
not count. At qualification, the executable hook searches the generated registry
first:

- existing owner: emit decision extend-existing;
- no owner: emit decision new-skill.

Emit exactly one foreground packet with `route_contract=CEO_SCOPE_V1` and
`mode=SKILL_FACTORY`. The host must immediately route that packet as a foreground
transaction; no daemon or scheduler is created. Candidate generation and frozen
evaluation are automatic inside that later transaction. Portable promotion, Live
sync, deletion, and Current replacement remain false until separately approved.

Emit only one Skill Factory task for a semantic demand class; later occurrences
update the count but do not create duplicate foreground tasks.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.

---
name: paihang-srt-whiteboard-animation
description: >-
  Plan and validate an SRT-driven whiteboard-animation workflow with scene
  segmentation, semantic annotation, staged rendering, and video QA. Use when a
  user supplies lawful local SRT content and asks for a whiteboard or hand-drawn
  explainer video; do not use for ordinary subtitles, generic video editing, or
  direct still-image generation.
license: MIT
metadata:
  version: "0.2.0-candidate"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
  source_attribution: "geeklee/srt-whiteboard-animation@696a7243c0e6ffb6827676e539c2ca5ebae2bf6b"
---

# <UserName> SRT Whiteboard Animation

Turn an approved local SRT into a reviewable whiteboard-animation production
packet. This Skill owns the scene plan, annotation contract, render preflight,
and QA. It does not own still-image generation, dependency installation,
provider access, publishing, or runtime promotion.

## Intake

Require the exact SRT path, language, audience, aspect ratio, target duration,
output directory, rights confirmation, and whether a visual style/reference has
been approved. Preserve the source SRT and source images. New artifacts go only
to the user-approved project output directory.

## Workflow

1. Run `scripts/parse_srt.py` to produce cues and 25-35 second scene candidates.
   Review boundaries semantically; the duration heuristic is a proposal, not an
   editorial decision.
2. Produce a scene ledger: scene id, cue range, core teaching point, visual
   subject, duration, source facts, forbidden invention, and required continuity.
3. When a scene source image is missing, compile a
   `whiteboard-scene-image-brief/v1` and hand it to
   `gpt-image-2-knowledge-visualizer`. That vertical may compile the registered
   `paihang-image-job/v1` for `gpt-image-2-visual-engine`. Never invoke another
   image provider or substitute SVG, HTML, Canvas, Python, or screenshots for the
   still-image result. Read `references/image-handoff.md` for the packet fields.
4. After the user approves the scene images, create one annotation JSON per
   scene. Use semantic event order rather than screen position. Run
   `scripts/validate_annotation.py` before any renderer.
5. Run `scripts/check_runtime.py --json`. A missing dependency is
   `manual_check`; never install, upgrade, or create an environment automatically.
   Any approved environment must live outside the Skill tree and be supplied by
   the project execution profile or a separately governed runtime action.
6. Before any `--execute`, read and satisfy both
   `references/external-cache-runtime.md` and
   `references/runtime-contract.md`, including its caller-selected bounded
   wall-clock timeout and termination/partial-artifact rules. Then use
   `scripts/renderer_adapter.py check` against the exact external-cache source
   snapshot. Render only by running that adapter from the separately provisioned
   locked interpreter and adding its explicit `--execute` flag. The adapter
   refuses existing output/work paths, retains intermediates, verifies source and
   input hashes, and never calls the upstream delete-capable transcode function.
   The candidate does not authorize dependency provisioning, browser launch,
   overwrite, deletion, upload, or publish.
7. QA the first frame, one frame during every reveal, final hold, mask leakage,
   pen-to-stroke alignment, caption timing, aspect ratio, codec, audio continuity,
   and scene order. Report actual evidence; a successful command is not visual QA.

## Annotation invariants

- `canvas.width` and `canvas.height` are positive integers.
- `sceneDurationMs` is positive and leaves at least 500 ms after the last reveal.
- `sequence` is exactly `1..N`; element ids are unique.
- Regions and protected regions use integer pixel coordinates and remain inside
  the canvas.
- Reveals are serial, non-negative, and finish within the scene.
- Every element contains `narrativeRole` and the source `subtitle`; labels do not
  replace source evidence.

Read `references/annotation-contract.md` before authoring or changing annotations.

## Hard boundaries

- No `.venv`, caches, rendered media, or resolved environment values inside the
  Skill folder.
- No `pip install`, network installer, symlink, login, provider call, or hidden
  browser action.
- No implicit overwrite: fail if an intended output already exists unless the
  user separately approves that exact overwrite.
- Do not copy the upstream `prepare_env.py`; it creates `.venv` under the Skill
  and performs an unpinned network install.
- The external cache is derived runtime state, not Portable source authority. Do
  not vendor environments, wheels, caches, or the 100 KB renderer source into
  the Skill tree.
- Do not claim render readiness until the renderer, dependencies, codec path, and
  representative SRT-to-MP4 visual test have all passed.

## Result

Return the scene ledger, image handoff receipts, annotation validation results,
runtime preflight, render artifact paths and hashes, visual QA evidence, missing
gates, and the next safe action.

<!-- <UserName>_META updated_at=2026-08-26T00:00+08:00 last_verified_at=2026-08-26T00:00+08:00 authority_scope=external-source source_hash=sha256:0778b795cc53856b4841eb5ce65d879936bacaf79840a17b188011edd7caab11 freshness_status=intake-candidate supersedes=none -->

---
name: gpt-image-visual-engine
description: >-
  Thin PAISHU support engine that accepts a validated paishu-image-job/v1 from one
  registered vertical image Skill, invokes only the system built-in image surface
  identified by `softwareAgent.name = ChatGPT` and
  `softwareAgent.version = gpt-image`, performs shared safety and QA gates, and returns
  paishu-image-result/v1. It does not own domain strategy, choose a vertical, or act
  as a second global router.
license: Proprietary
metadata:
  version: "1.0.0"
  author: "PAISHU"
  active_route: "PAISHU Source Route"
---

# GPT-Image Visual Engine

This is the sole PAISHU still-image execution owner. It is a support engine, not a
domain strategist or global router.

## Accepted input

Accept only a `paishu-image-job/v1` packet compiled by a vertical listed in the
generated `registry/image-generation-registry.json`.

Reject or return `manual_check` when:

- the caller is not a registered vertical;
- the packet fails `contracts/paishu-image-job.schema.json`;
- the vertical tries to invoke image generation directly;
- the job requests a non-built-in execution path, external dependency, network
  image service, or code-rendered image fallback;
- `generation_instruction` is not a final image prompt, or it contains upstream
  reasoning, strategy notes, evidence ledgers, analysis sections, source packet
  dumps, or other non-prompt material;
- an edit job lacks every required reference image;
- transparency is requested but `user_confirmed` is not true.

## Execution contract

1. Validate the job and its vertical registry entry.
2. Confirm `model_execution_path` is exactly `system-built-in-gpt-image-surface`,
   `softwareAgent.name` is `ChatGPT`, and `softwareAgent.version` is `gpt-image`.
3. Confirm the vertical supplied domain strategy, constraints, exclusions, and QA
   profile. Do not reinterpret ownership or select another vertical.
4. Build the host model payload from `generation_instruction` only, plus any
   required reference-image handles or host options. Keep `creative_brief`,
   reasoning, analysis, strategy, evidence, handoff packets, QA notes, and source
   materials out of the image-model input.
5. Invoke the host's system built-in image generation/editing surface identified
   by `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image` once
   per approved job or bounded variant set.
6. If that built-in surface is unavailable, stop with `unavailable` or
   `manual_check`. Never switch execution paths.
7. Inspect each returned artifact against the job constraints and vertical QA
   profile.
8. Return `paishu-image-result/v1`.

## Shared hard gates

- `direct_invocation_by_vertical` must be false.
- `code_rendered_deliverable` must be false. Exact-layout cards/pages rendered by
  code are a different deliverable class and cannot be reported as engine output.
- Reference edits preserve every `must_preserve` item and modify only `may_change`.
- Transparency is ask-first. No silent alpha processing or alternate execution.
- `model_prompt_boundary.model_receives_only_generation_instruction` must be
  true. Upstream thought process, content strategy, evidence, and handoff data
  are validation context only and must not be fed to that image surface.
- If `text_lock.exact_glyphs` is non-empty, compare every required glyph exactly.
  Any missing, substituted, malformed, or extra controlled glyph yields
  `manual_check`; visual similarity is not a pass.
- A completed result must include actual built-in generation evidence and artifact
  references. A prompt or plan alone is not a generated image.

## Registry boundary

The engine never contains a handwritten vertical list. Project governance runs
`scripts/generate_gpt_image_registry.py` to discover per-vertical manifests and
regenerate the sorted registry. New verticals change their own folder, not this
engine.

## Output

Return only the result contract defined in
`contracts/paishu-image-result.schema.json`, plus a concise user-facing summary when
the calling vertical requests one.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.

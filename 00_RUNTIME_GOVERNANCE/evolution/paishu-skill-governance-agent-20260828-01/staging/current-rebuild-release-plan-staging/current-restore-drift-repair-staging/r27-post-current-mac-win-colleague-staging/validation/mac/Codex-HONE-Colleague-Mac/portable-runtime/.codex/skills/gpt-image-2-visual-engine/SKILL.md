---
name: gpt-image-2-visual-engine
description: >-
  Thin <UserName> support engine that accepts a validated paihang-image-job/v1 from one
  registered vertical image Skill, invokes only the system built-in GPT-Image-2
  generation or editing surface, performs shared safety and QA gates, and returns
  paihang-image-result/v1. It does not own domain strategy, choose a vertical, or act
  as a second global router.
license: Proprietary
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# GPT-Image-2 Visual Engine

This is the sole <UserName> still-image execution owner. It is a support engine, not a
domain strategist or global router.

## Accepted input

Accept only a `paihang-image-job/v1` packet compiled by a vertical listed in the
generated `registry/image-generation-registry.json`.

Reject or return `manual_check` when:

- the caller is not a registered vertical;
- the packet fails `contracts/paihang-image-job.schema.json`;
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
2. Confirm `model_execution_path` is exactly `system-built-in-gpt-image-2`.
3. Confirm the vertical supplied domain strategy, constraints, exclusions, and QA
   profile. Do not reinterpret ownership or select another vertical.
4. Build the host model payload from `generation_instruction` only, plus any
   required reference-image handles or host options. Keep `creative_brief`,
   reasoning, analysis, strategy, evidence, handoff packets, QA notes, and source
   materials out of the GPT-Image-2 model input.
5. Invoke the host's system built-in GPT-Image-2 generation/editing surface once
   per approved job or bounded variant set.
6. If that built-in surface is unavailable, stop with `unavailable` or
   `manual_check`. Never switch execution paths.
7. Inspect each returned artifact against the job constraints and vertical QA
   profile.
8. Return `paihang-image-result/v1`.

## Shared hard gates

- `direct_invocation_by_vertical` must be false.
- `code_rendered_deliverable` must be false. Exact-layout cards/pages rendered by
  code are a different deliverable class and cannot be reported as engine output.
- Reference edits preserve every `must_preserve` item and modify only `may_change`.
- Transparency is ask-first. No silent alpha processing or alternate execution.
- `model_prompt_boundary.model_receives_only_generation_instruction` must be
  true. Upstream thought process, content strategy, evidence, and handoff data
  are validation context only and must not be fed to GPT-Image-2.
- If `text_lock.exact_glyphs` is non-empty, compare every required glyph exactly.
  Any missing, substituted, malformed, or extra controlled glyph yields
  `manual_check`; visual similarity is not a pass.
- A completed result must include actual built-in generation evidence and artifact
  references. A prompt or plan alone is not a generated image.

## Registry boundary

The engine never contains a handwritten vertical list. Project governance runs
`scripts/generate_gpt_image_2_registry.py` to discover per-vertical manifests and
regenerate the sorted registry. New verticals change their own folder, not this
engine.

## Output

Return only the result contract defined in
`contracts/paihang-image-result.schema.json`, plus a concise user-facing summary when
the calling vertical requests one.

**<UserName>** | Copyright (c) 2026 <UserName>. All rights reserved.

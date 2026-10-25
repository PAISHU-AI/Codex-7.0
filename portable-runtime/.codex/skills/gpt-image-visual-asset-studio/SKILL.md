---
name: gpt-image-visual-asset-studio
description: >-
  Registered GPT-Image vertical for a user-requested, reference-bound,
  single-subject professional visual asset card: a multi-view sheet of a person,
  animal, plant, building, product, prop, or other subject. It receives a typed
  brief from the selected Owner after visual-asset-card intake, compiles
  paishu-image-job/v1, and sends it only to gpt-image-visual-engine. Not the
  semantic entrypoint for generic character variants, ecommerce listings,
  brand identity boards, or an unreferenced moodboard.
metadata:
  version: "1.1.0"
  active_route: "PAISHU Source Route"
  owner: "gpt-image-visual-asset-studio"
---

# GPT-Image Visual Asset Studio

This is the one registered image-job Owner for a professional **single-subject
multi-view visual asset card**. The user-facing `visual-asset-card` method
collects the reference and asset brief; the selected PAISHU Owner dispatches
this vertical. This Skill is explicit-only to avoid a second semantic entry for
the same request. It never invokes the built-in image surface directly.

## Intake and routing boundary

Accept one user-authorized, actually readable subject reference and a final
asset-card intent. Support people/characters, animals, plants/fungi, buildings,
products, props/accessories, and other single subjects through the same
reference-bound card contract. A category alone does not change ownership.

Reject or request one choice when multiple unrelated subjects or conflicting
versions have no designated primary. A text-only description, an opaque image
ID, or a supposed ZIP validation report is not a real reference. Without an
actual reference return `waiting_input`. A legal/rights/portrait-consent
boundary that cannot be resolved returns `manual_check` before execution.

This Owner owns only the final asset-card form: one coherent **professional
eight-slot board**: 01 reference main view, 02 distinct 3/4 view, 03 genuine
side view, 04 rear view, 05 subject key detail, 06 different structural or
material detail, 07 visible-subject palette, and 08 grounded 3–6 visual style
keywords. Unknown 02–04 views are concept panels labelled `概念视图`, not
observed facts. Generic character pose/expression/wardrobe or scene sets remain with
`gpt-image-character-consistency-studio`; commercial main images, SKU packs
and product photography remain with `gpt-image-ecommerce-visual-studio`;
brand identity exploration remains with `gpt-image-brand-identity-studio`.
Do not relabel those requests as asset cards merely because the subject is a
person, product, or logo.

## Compile one bounded image job

1. Read the real reference. Lock 3–8 visible identifying anchors: silhouette,
   proportions, palette, surface/texture, asymmetric marks, component count,
   connections, and any exact subject text. Do not infer a person's sensitive
   identity, exact physical measurements, botanical conclusions, internal
   architecture, or unseen product mechanisms.
2. Distinguish `reference_visible`, `user_provided`, and `concept_view` for every
   planned panel. A requested unseen side may be a design completion but must
   carry the short exact label `概念视图`; it is not discovered fact. If the user
   prohibits completion, do not fabricate unseen views; register a user-approved
   simplified exception or request more reference angles, not a false full
   eight-slot pass.
3. Freeze 01–08 as eight different roles in the internal brief **before**
   compiling the image job. Four whole-body/object views must show real camera
   variation; 03 cannot be a back-looking 3/4 pose. The two detail slots must
   be useful and nonduplicate. 07 uses subject-visible approximate swatches,
   never invented physical-standard color codes; 08 uses only short grounded
   visual/material/medium terms. A mug, room, street, table or background prop
   is not a substitute for a subject slot unless the user has defined it as
   part of the one asset. A three-view/two-detail plan without explicit user
   exception is rejected before model invocation.
4. Choose a clean neutral-background board, generally horizontal but only at
   an aspect ratio the Host actually supports. Reflow all eight slots rather
   than dropping palette/keywords for space. Remove non-subject scenery unless
   the user explicitly needs it. Keep only title, panel labels, required
   concept labels, approximate color names and a few direct keywords; no
   marketing copy or decorative English.
5. Compile `paishu-image-job/v1` with this Skill as `vertical_skill`, operation
   `generate` or a bounded reference/result edit, real reference asset IDs,
   must-preserve anchors, allowed presentation changes, forbidden drift,
   actual aspect ratio and variant count. Set `model_execution_path` to
   `system-built-in-gpt-image-surface`, `softwareAgent.name` to `ChatGPT`, and
   `softwareAgent.version` to `gpt-image`. Keep the full brief in
   `creative_brief`; put only the finished generation prompt in
   `generation_instruction`. Set the schema's prompt-only boundary, ask-first
   transparency, exact-glyph ledger, and QA profile `visual-asset-card-v2`.
6. Hand the validated job to `gpt-image-visual-engine`; only it calls the
   system built-in image surface identified by `softwareAgent.name = ChatGPT`
   and `softwareAgent.version = gpt-image`, then returns
   `paishu-image-result/v1`. There is
   no direct tool call, external model, provider, SVG/HTML/Canvas/Python image
   substitute, or silent fallback. If the built-in surface is unavailable,
   return `unavailable` or `manual_check`.

## Result and revision QA

First enumerate the actual returned image's 01–08 slots and match each to its
planned role. Missing 3/4, palette, keywords or another required module
without an explicit user-approved exception is `needs_revision`, not a
"partial but complete" professional card. If one bounded revision cannot
restore it, report incomplete rather than claiming acceptance. Then compare
every rendered view to the original reference, not only to sibling panels.
Reject mixed individuals/versions, duplicated camera angles described
as a turnaround, mirrored asymmetry, invented components, subject-background
contamination, unreadable tiny labels, extra slogans, malformed exact glyphs,
or unlabeled concept views. Inspect edges, crops, subject scale and board
hierarchy. Record `pass`, `needs_revision`, `partial`, or `not_run` according to
actual returned images and inspection. A prompt/brief or static test is never
a generated card.

Default is one main card and at most one targeted revision when the Host/tool
permits it. Freeze correct anchors and panels; do not redraw indefinitely.
Only claim the actual tool-returned dimensions, format, alpha and file location.
No source image, generated image, or private reference is written to runtime
memory or a Skill folder by this contract.

Read `references/image-generation-manifest.json` for the registered demand,
model and QA contract. The source method is the user-supplied
`visual-asset-card` Skill; its unlicensed ZIP is not repackaged or declared
redistributable by this vertical.

<!-- PAISHU_META updated_at=2026-09-15T13:20+08:00 last_verified_at=2026-09-15T13:20+08:00 authority_scope=portable source_hash=unknown freshness_status=intake-candidate supersedes=visual-asset-card-five-slot-default-v1.0.0 -->

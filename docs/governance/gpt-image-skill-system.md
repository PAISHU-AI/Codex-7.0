# GPT-Image Skill System Governance

## Read When

Before creating, routing, editing, validating, extending, installing, or packaging a PAISHU still-image Skill.

## Owner

Rule Governor + Multimedia Expert + Project assistant.

## Update Trigger

The image engine, a vertical manifest, task/result contract, repetition threshold, CEO handoff, or still-image execution boundary changes.

## Validation

Run `python3 scripts/validate_gpt_image_skill_system.py --run-tests`, then the portable parity and final-release gates.

## Canonical Architecture

PAISHU uses one thin execution engine plus independently extensible vertical Skills:

```text
user or upstream workflow
  -> one registered vertical owner
  -> paishu-image-job/v1
  -> gpt-image-visual-engine
  -> system built-in GPT-Image
  -> paishu-image-result/v1
  -> vertical QA
```

`gpt-image-visual-engine` is the only direct built-in invocation owner. It does not own domain strategy, global intent routing, or fallback selection. Vertical owners compile jobs and perform domain QA; they do not invoke the image surface directly.

The generated registry at `portable-runtime/.codex/skills/gpt-image-visual-engine/registry/image-generation-registry.json` is the routing authority. `scripts/generate_gpt_image_registry.py` discovers self-describing vertical manifests, rejects duplicate demand classes, and regenerates the registry without editing the engine.

## Current Vertical Owners

- `gpt-image-brand-identity-studio`
- `gpt-image-character-consistency-studio`
- `gpt-image-collage-editor`
- `gpt-image-ecommerce-visual-studio`
- `gpt-image-frontend-mobile`
- `gpt-image-frontend-web`
- `gpt-image-in-image-localization-editor`
- `gpt-image-knowledge-visualizer`
- `gpt-image-poster-studio`
- `gpt-image-ppt-expert`
- `gpt-image-sequential-story-studio`
- `gpt-image-typography-studio`
- `gpt-image-visual-asset-studio`

The first twelve are the established core set; `gpt-image-visual-asset-studio` is the registered thirteenth Owner for reference-bound, single-subject multi-view asset cards across people, animals, plants, buildings, products and props. It is explicit-only support behind the semantic `visual-asset-card` intake and selected Owner, not a competing user entrypoint. This list describes the current source release, not a fixed engine dependency. New verticals must declare a unique owner, demand classes, operations, exclusions, model policy, engine dependency, contracts, and QA profile in `references/image-generation-manifest.json`.

The asset-card vertical's current QA profile is `visual-asset-card-v2`: professional default 01–08 means four genuinely different whole views, two nonduplicate subject details, visible palette and grounded style keywords. Missing unapproved modules are `needs_revision`; concept labels distinguish unseen angles from source evidence. A simplified/no-concept card may follow the user's exact request but must not be reported as complete professional eight-slot output. This QA rule changes no model-execution Owner or demand class.

## Hard Boundaries

- Still-image generation and editing use only the system built-in GPT-Image path.
- The GPT-Image model payload is prompt-only: the engine sends only the final
  `generation_instruction`, required reference-image handles, and host generation
  options. Upstream thinking, strategy, evidence, source packets, and QA notes are
  retained only as validation context and must not be fed to GPT-Image.
- No external image API, SDK, provider adapter, Gamma image generator, alternate still-image model, or silent fallback is allowed.
- SVG, HTML/CSS, Canvas, Python rendering, and other code-rendered output cannot substitute for a GPT-Image result.
- Transparency is ask-first and requires output QA.
- Exact text requires a glyph ledger and region-by-region glyph verification.
- Video-only models remain isolated in explicit video workflows and cannot satisfy a still-image task.
- If the built-in surface is unavailable, return `unavailable` or `manual_check`.

## Repetition And Skill Evolution

After each supported, completed still-image user task, the host may record one redacted occurrence for the dominant semantic demand class. Variants, retries, and multiple images inside the same task do not create extra occurrences. The record excludes raw prompts, source/generated images, identities, attachments, hidden instructions, credentials, tool payloads, and absolute source paths.

The first eligible task at or after four supported completions triggers once when the evidence contains at least two independent run IDs. The hook searches the generated registry before emitting a foreground packet:

- registered owner: `extend-existing`;
- no registered owner: `new-skill`.

The packet must use `route_contract=CEO_SCOPE_V1` and `mode=SKILL_FACTORY`, and the host immediately delegates it to the personal `paishu-ceo-agent` as one foreground transaction. No daemon, scheduler, recursive CEO delegation, or background mutation is created. Candidate generation and frozen evaluation may run automatically; Portable promotion, Live synchronization, deletion, installation, and Current replacement remain separately approval-bound.

## Release Gate

Acceptance requires all of the following:

1. Registry regeneration is deterministic and every demand class has one owner.
2. The twelve established core verticals, the added asset-card vertical, and main engine pass contract, boundary, and invocation-policy checks.
3. Frozen positive, negative, and adversarial routing cases pass without regression.
4. Repetition tests prove counts 1-3 do not trigger, late independent-run evidence does trigger, duplicate tasks do not count, and one demand class emits one foreground task.
5. Retired image Skill folders and active alternate-model branches are absent.
6. Portable validates first; only then may the approved Live mirror, manifests, memory, and `PAISHU-Codex-Current` be refreshed.

The permanent gate is `scripts/validate_gpt_image_skill_system.py`, invoked by `scripts/final_release_check.sh`.

<!-- PAISHU_META updated_at=2026-09-15T13:36+08:00 last_verified_at=2026-09-15T13:36+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=visual-asset-card-five-slot-default-v2.2.0-paishu.1 -->

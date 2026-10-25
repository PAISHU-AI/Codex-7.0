# 光核超级智能 Web Agent Demo

## Read When

Before revising the public-facing 光核超级智能 web agent prototype.

## Owner

Project assistant + frontend UI engineering.

## Update Trigger

Demo scope, page structure, Skill-package list, public-facing compliance boundary, or media-material workflow changes.

## Validation

Open `输出/开发原型/ip-agent-web-agent-20260706/index.html`; verify sidebar view switching, AI generation-process display, queue task detail switching, knowledge detail switching, Skill detail switching, asset thumbnail switching/download links, AI composer task submission, and image/video material mode switching work without console errors.

## Purpose

`输出/开发原型/ip-agent-web-agent-20260706/` is a static, directly browsable prototype for showing an external customer how the `光核超级智能` web agent can combine:

- IP knowledge-base intake;
- reusable Skill packages, starting with public-account HTML layout, rewriting, Moments posts, spoken scripts, strategy/decision, and PPT;
- customer-specific customization;
- AI chat that can call both the knowledge base and Skill library;
- image and video material generation as draft assets only.

## Scope

The prototype is intentionally static. It does not call external APIs, store secrets, upload files, or run real image/video generation.

The current UI models four first-level product areas:

1. `AI对话`: task input, knowledge-base call, Skill call, and material generation call.
2. `知识库`: people/opinion, product/service, case/material, and industry/research knowledge categories.
3. `Skill库`: public-account HTML, rewriting, Moments posts, spoken scripts, strategy/decision, PPT, and customer customization placeholders.
4. `素材库`: image generation and video generation material modes.

The UI deliberately excludes agent creation for now. It borrows the dark console layout from a desktop agent tool but presents the product as a web agent surface.

## Interaction Baseline

- `AI对话` should show both generation progress and successful result display, not only a chat transcript.
- The right-side generation queue is interactive; clicking a task updates the task detail panel and the main result preview.
- `知识库` and `Skill库` use an upper detail panel plus lower selectable cards, so the top content area is never blank.
- `素材库` displays generated material thumbnails with download/copy actions; it should not use generic input/output cards.

## Public Boundary

The page follows the existing commercial-content compliance boundary:

- present this as non-official training/workflow material when Codex-related language appears;
- show structure, process, sample 输出/PPT与演示/outputs, and material directions;
- do not expose complete core Skill instructions, private paths, account details, API keys, or delivery links;
- do not promise official authorization, guaranteed performance, guaranteed revenue, or permanent availability.

## Next Implementation Path

If this becomes a real product, connect the same front-end surface to backend modules in this order:

1. Knowledge ingestion and retrieval service.
2. Skill routing and prompt-template registry.
3. Content generation queue with human review.
4. Image prompt/material generation gateway.
5. Video storyboard/material generation gateway.

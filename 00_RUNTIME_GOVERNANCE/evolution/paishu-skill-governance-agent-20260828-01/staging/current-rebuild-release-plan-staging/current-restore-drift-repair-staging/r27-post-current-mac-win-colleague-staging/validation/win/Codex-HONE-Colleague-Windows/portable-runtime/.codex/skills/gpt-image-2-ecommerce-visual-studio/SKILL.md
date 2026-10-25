---
name: gpt-image-2-ecommerce-visual-studio
description: >-
  Compile ecommerce main images, SKU and color variants, packaging scenes, food
  photography, detail images, and channel-ratio variants into paihang-image-job/v1.
  Product strategy, claims, offer design, and listing copy remain upstream.
license: Proprietary
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# GPT-Image-2 Ecommerce Visual Studio

Create commercially useful product imagery while preserving the approved product,
packaging, SKU, and factual claim boundaries. This vertical compiles jobs and never
invokes the built-in surface itself.

## Workflow

1. Require approved product facts, reference images, SKU matrix, packaging source,
   channel rules, target ratios, audience, and claim constraints.
2. Classify the deliverable: clean main image, lifestyle scene, feature detail,
   packaging presentation, food photography, SKU variant, or ratio adaptation.
3. Lock non-negotiable product anchors: shape, material, color, label, quantity,
   logo, included accessories, food ingredients, and package text.
4. Compile a bounded `paihang-image-job/v1` for every distinct asset family. Reuse
   identity and product anchors across variants instead of rewriting them loosely.
5. Send jobs to `gpt-image-2-visual-engine` and consume only
   `paihang-image-result/v1` results.
6. QA product fidelity, SKU separation, package text, food plausibility, claim
   truthfulness, crop safety, ratio fit, and marketplace compliance.

## Exclusions

- Offer strategy, pricing, listing copy, audience research, or claim approval.
- Invented certifications, ingredients, accessories, quantities, or product
  capabilities.
- Silent replacement of a supplied product, logo, package, or SKU color.
- Code-rendered product cards or exact-layout listing pages reported as generated
  image output.
- Direct or alternate image execution.

Transparency is ask-first. If the built-in surface is unavailable, return
`unavailable` or `manual_check`.

## <UserName> Channel and Category Brief

Before compiling a marketplace visual job, state the channel, category, primary
buying question, allowed product proof, prohibited claim, required ratio, and
SKU differentiation rule. Treat category conventions as composition constraints,
not permission to invent efficacy, certification, ingredients, price, or
competitor comparisons. Channel-specific detail images still use only the
existing GPT-Image-2 engine path.

**<UserName>** | Copyright (c) 2026 <UserName>. All rights reserved.

<!-- <UserName>_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=canonical-portable source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->

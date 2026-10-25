---
name: gpt-image-2-frontend-mobile
description: >-
  Compile mobile app screen references, onboarding flows, and coherent multi-screen
  visual systems into paihang-image-job/v1. Owns device context, safe areas,
  navigation consistency, screen flow, readability, and mobile visual QA; it does
  not implement the app or invoke image generation directly.
license: Proprietary
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# GPT-Image-2 Frontend Mobile

Compile coherent, buildable mobile references. The visual engine is the only image
executor.

## Workflow

1. Lock platform intent, device frame policy, screen list, user flow, navigation,
   state changes, safe areas, required copy, and visual constraints.
2. Build one app design bible: grid, type scale, color, surfaces, iconography,
   imagery, motion implication, and component rules.
3. Generate enough complete screens to prove the flow. Do not crop a large board
   into fake individual screens; request fresh full-screen references.
4. Keep the first screen focused, touch targets plausible, system regions clear,
   and navigation consistent across the series.
5. Compile bounded jobs for `gpt-image-2-visual-engine` and consume only the result
   contract.
6. Hand references to the mobile implementation owner; never present the images as
   executable UI.

For multi-screen art direction, style variation, category bias, regeneration, and
screen-series QA, read
[mobile-design-direction-method.md](references/mobile-design-direction-method.md).

## Exclusions

- App code, interaction implementation, accessibility verification, or store release.
- Web-page visual systems.
- Exact-layout code screens reported as generated-image output.
- Direct image execution or fallback paths.

Controlled UI copy requires exact glyph QA.

**<UserName>** | Copyright (c) 2026 <UserName>. All rights reserved.

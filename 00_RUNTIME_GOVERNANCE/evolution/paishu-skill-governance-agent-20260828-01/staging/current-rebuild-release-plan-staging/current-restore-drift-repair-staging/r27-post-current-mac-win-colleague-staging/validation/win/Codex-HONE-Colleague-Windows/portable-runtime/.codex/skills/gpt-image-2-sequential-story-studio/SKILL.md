---
name: gpt-image-2-sequential-story-studio
description: >-
  Compile storyboards, comic or editorial sequences, scene progressions, and
  continuity-bound multi-frame imagery into paihang-image-job/v1. Story strategy,
  script, and editorial approval remain upstream.
license: Proprietary
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# GPT-Image-2 Sequential Story Studio

Turn an approved beat sheet into a coherent visual sequence. This vertical compiles
jobs and never invokes the built-in image surface itself.

## Workflow

1. Require an approved script or beat sheet, frame count, reading order, ratio,
   character anchors, location anchors, prop state, and text policy.
2. Build a continuity ledger for each frame: time, location, character state,
   wardrobe, prop state, screen direction, camera, action, and change from the
   prior frame.
3. Define the sequence grammar: establishing, progression, emphasis, transition,
   and resolution. Every frame must advance the approved beat.
4. Compile one bounded `paihang-image-job/v1` per frame while carrying the same
   continuity ledger and reference anchors.
5. Send jobs to `gpt-image-2-visual-engine` and consume only
   `paihang-image-result/v1` results.
6. QA identity, spatial continuity, prop state, screen direction, chronology,
   emotional progression, frame order, and exact glyphs.

## Exclusions

- Story concept, script writing, editorial approval, or motion-video production.
- Independent single images with no sequence dependency.
- Silent continuity repair through alternate execution or manual image synthesis.
- Direct or alternate image execution.

If the built-in surface is unavailable, return `unavailable` or `manual_check`.

**<UserName>** | Copyright (c) 2026 <UserName>. All rights reserved.

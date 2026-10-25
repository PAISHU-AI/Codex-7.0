---
name: paishu-content-system-engine
description: >-
  Explicit-only PAISHU Content System ecosystem support engine. It
  coordinates content production registries, content/office suites, writing
  stack, ecommerce pipeline, content-asset rules, and a contract-only handoff to
  the unchanged registered still-image system. It never emits the user-visible
  final.
license: Proprietary
metadata:
  version: "1.0.0-a3-portable"
  author: "PAISHU"
  active_route: "PAISHU Source Route"
  activation: "explicit-only"
  role: "support-only"
---

# PAISHU Content System Engine

`paishu-content-system-engine` is an installed explicit-only support Skill in
Canonical Portable with a verified Live execution mirror. It expands the PAISHU
Content OS concept into a governed content ecosystem that coordinates existing
vertical content Skills, support owners, and content-asset rules while preserving
one final-delivery owner.

Its earlier A3 Portable promotion and separately authorized Live synchronization
have completed. This installed status grants no new Live synchronization,
Current rebuild, fresh-session invocation claim, or change to the registered
still-image system.

## Boundary

The engine may:

- validate ecosystem registry membership;
- stabilize knowledge, audience, claim, channel, and artifact constraints;
- record an optional, Owner-selected `short-video-title-lab` handoff when a
  WeChat Official Account, Xiaohongshu, Douyin image-post, or Douyin-video
  deliverable explicitly needs a platform-native title-and-tag package after
  facts, claims, channel, and content form are frozen;
- return support packets to the selected final owner;
- emit a `paishu-content-visual-brief/v1` when a still-image asset is required;
- emit a `paishu-content-to-image-handoff/v1` that targets a selected
  registered still-image vertical owner. The handoff is upstream context for
  that vertical; it is not the built-in image-surface payload identified by
  `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image`.

The engine may not:

- select itself as final content owner;
- act as an implicit global router;
- select or invoke `short-video-title-lab` directly, treat it as a final content
  owner, or let a title/tag request rewrite frozen content facts or claims;
- directly call the built-in image surface or `gpt-image-visual-engine`;
- pass its own analysis, strategy, evidence, visual brief, or handoff packet into
  the built-in image surface identified by `softwareAgent.name = ChatGPT` and
  `softwareAgent.version = gpt-image`. The selected image vertical must distill a final
  `generation_instruction`, and the visual engine may send only that prompt plus
  required reference handles/options to the built-in model surface;
- modify the registered still-image registry or vertical manifests;
- create a seventh ecommerce orchestrator Skill;
- promote itself to Portable, Live, or Current without A3/A4 gates.

## Integration Flow

```text
user or upstream workflow
  -> host selects one content final owner
  -> PAISHU Content System support gate
  -> selected content owner emits content result
  -> optional Owner-selected short-video-title-lab title-and-tag support
  -> selected content owner runs title/tag consistency QA
  -> optional paishu-content-visual-brief/v1
  -> optional paishu-content-to-image-handoff/v1
  -> selected registered still-image vertical owner
  -> paishu-image-job/v1
  -> gpt-image-visual-engine
  -> paishu-image-result/v1
  -> image QA
  -> content consistency QA
  -> selected content owner emits final
```

## Validation

Run from this directory:

```bash
python3 scripts/validate_content_system.py validate-candidate
python3 -B -m unittest discover -s tests
```

The validator is standard-library only and performs no remote calls.

<!-- PAISHU_META updated_at=2026-09-26T03:12:25+08:00 last_verified_at=2026-09-26T03:12:25+08:00 authority_scope=portable source_hash=sha256:649bb307d7070c80d72925ba643b6a475bc4ac7a99e33b44aaa2c45b1c1ff864 freshness_status=current supersedes=none superseded_by=none -->

---
name: paihang-content-system-engine
description: >-
  Explicit-only <UserName> Content System ecosystem support engine. It
  coordinates content production registries, content/office suites, writing
  stack, ecommerce pipeline, content-asset rules, and a contract-only handoff to
  the unchanged GPT-Image-2 still-image system. It never emits the user-visible
  final.
license: Proprietary
metadata:
  version: "1.0.0-a3-portable"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
  activation: "explicit-only"
  role: "support-only"
---

# <UserName> Content System Engine

`paihang-content-system-engine` is an A2 staged candidate for an ecosystem-level
content production system. It expands the existing <UserName> Content OS candidate
from a writing-method support engine into a governed content ecosystem that can
coordinate existing vertical content Skills, support owners, and content-asset
rules while preserving one final-delivery owner.

After A3 approval, this engine may be promoted as an explicit-only support Skill
under the project canonical Portable skill authority. A3 promotion does not
authorize Live synchronization, fresh-session discovery, Current rebuild, or
changes to the GPT-Image-2 system.

## Boundary

The engine may:

- validate ecosystem registry membership;
- stabilize knowledge, audience, claim, channel, and artifact constraints;
- record an optional, Owner-selected `short-video-title-lab` handoff when a
  WeChat Official Account, Xiaohongshu, Douyin image-post, or Douyin-video
  deliverable explicitly needs a platform-native title-and-tag package after
  facts, claims, channel, and content form are frozen;
- return support packets to the selected final owner;
- emit a `paihang-content-visual-brief/v1` when a still-image asset is required;
- emit a `paihang-content-to-image-handoff/v1` that targets a selected
  GPT-Image-2 vertical owner. The handoff is upstream context for that vertical;
  it is not the GPT-Image-2 model payload.

The engine may not:

- select itself as final content owner;
- act as an implicit global router;
- select or invoke `short-video-title-lab` directly, treat it as a final content
  owner, or let a title/tag request rewrite frozen content facts or claims;
- directly call GPT-Image-2 or `gpt-image-2-visual-engine`;
- pass its own analysis, strategy, evidence, visual brief, or handoff packet into
  GPT-Image-2. The selected image vertical must distill a final
  `generation_instruction`, and the visual engine may send only that prompt plus
  required reference handles/options to the built-in model surface;
- modify the GPT-Image-2 registry or vertical manifests;
- create a seventh ecommerce orchestrator Skill;
- promote itself to Portable, Live, or Current without A3/A4 gates.

## Integration Flow

```text
user or upstream workflow
  -> host selects one content final owner
  -> <UserName> Content System support gate
  -> selected content owner emits content result
  -> optional Owner-selected short-video-title-lab title-and-tag support
  -> selected content owner runs title/tag consistency QA
  -> optional paihang-content-visual-brief/v1
  -> optional paihang-content-to-image-handoff/v1
  -> selected GPT-Image-2 vertical owner
  -> paihang-image-job/v1
  -> gpt-image-2-visual-engine
  -> paihang-image-result/v1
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

<!-- <UserName>_META updated_at=2026-08-07T22:49+08:00 last_verified_at=2026-08-07T22:49+08:00 authority_scope=portable source_hash=sha256:e2511639e50276b9748b18b57ea2b20e9cedfede00cb534a26fe28aafed91f50 freshness_status=current supersedes=none -->

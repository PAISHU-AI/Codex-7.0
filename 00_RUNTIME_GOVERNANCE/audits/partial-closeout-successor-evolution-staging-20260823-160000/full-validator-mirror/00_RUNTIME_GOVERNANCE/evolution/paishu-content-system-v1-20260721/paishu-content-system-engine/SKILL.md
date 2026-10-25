---
name: paishu-content-system-engine
description: >-
  Explicit-only PAISHU Content System ecosystem support engine. It
  coordinates content production registries, content/office suites, writing
  stack, ecommerce pipeline, content-asset rules, and a contract-only handoff to
  the unchanged GPT-Image-2 still-image system. It never emits the user-visible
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

`paishu-content-system-engine` is an A2 staged candidate for an ecosystem-level
content production system. It expands the existing PAISHU Content OS candidate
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
- return support packets to the selected final owner;
- emit a `paishu-content-visual-brief/v1` when a still-image asset is required;
- emit a `paishu-content-to-image-handoff/v1` that targets a selected
  GPT-Image-2 vertical owner.

The engine may not:

- select itself as final content owner;
- act as an implicit global router;
- directly call GPT-Image-2 or `gpt-image-2-visual-engine`;
- modify the GPT-Image-2 registry or vertical manifests;
- create a seventh ecommerce orchestrator Skill;
- promote itself to Portable, Live, or Current without A3/A4 gates.

## Integration Flow

```text
user or upstream workflow
  -> host selects one content final owner
  -> PAISHU Content System support gate
  -> selected content owner emits content result
  -> optional paishu-content-visual-brief/v1
  -> optional paishu-content-to-image-handoff/v1
  -> selected GPT-Image-2 vertical owner
  -> paishu-image-job/v1
  -> gpt-image-2-visual-engine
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

---
name: paihang-engineering-delivery-system
description: >-
  Explicit-only <UserName> Engineering Delivery System support engine. It
  coordinates cross-domain engineering delivery boundaries across frontend,
  backend, API, database, desktop, testing, debugging, performance, DevOps,
  architecture, product delivery, and release planning. It returns support
  handoffs to the selected final owner and never performs deployment, provider
  setup, Git commits, permission changes, runtime mutation, or user-visible
  final delivery by default.
license: Proprietary
metadata:
  version: "1.0.0-a2-candidate"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
  activation: "explicit-only"
  role: "support-only"
---

# <UserName> Engineering Delivery System

`paihang-engineering-delivery-system` is an A2 staged candidate for cross-domain
engineering delivery coordination. It helps the Host and selected final owner
map engineering tasks across existing Skills while preserving one final-delivery
owner.

This candidate is explicit-only and support-only. It is not promoted to
Portable, not mirrored Live, not included in Current, and not eligible for
implicit routing unless a future frozen-eval and A3/A4 plan approves that exact
change.

## Boundary

The system may:

- classify engineering subdomains and owners;
- identify the final owner and support owners;
- produce `paihang-engineering-delivery-handoff/v1`;
- list required validation gates;
- surface conflicts and stop conditions.

The system may not:

- select itself as final user-facing owner;
- act as a global router;
- bypass CEO, Cleaner, or Governance Master;
- directly trigger provider adapters, deployment, Git commit, Git push, package
  rebuild, permission changes, deletion, production migration, or remote setup;
- modify Portable, Live, Current, prompts, Skills, Agents, memories, or provider
  state.

## Integration Flow

```text
user or upstream workflow
  -> Host selects one engineering final owner
  -> Engineering Delivery support gate
  -> support packet with owner slices, handoffs, risks, validators
  -> selected final owner executes or plans the artifact
  -> normal project validation and governance gates
```

## Validation

Run from this directory:

```bash
python3 scripts/validate_engineering_delivery_system.py validate-candidate
python3 -B -m unittest discover -s tests
```

The validator is standard-library only and performs no remote calls.


---
name: paishu-engineering-delivery-system
description: >-
  Explicit-only PAISHU Engineering Delivery System support engine. It
  coordinates cross-domain engineering delivery boundaries across frontend,
  backend, API, database, desktop, testing, debugging, performance, DevOps,
  architecture, product delivery, and release planning. It returns support
  handoffs to the selected final owner and never performs deployment, provider
  setup, Git commits, permission changes, runtime mutation, or user-visible
  final delivery by default.
license: Proprietary
metadata:
  version: "1.0.0"
  author: "PAISHU"
  active_route: "PAISHU Source Route"
  activation: "explicit-only"
  role: "support-only"
---

# PAISHU Engineering Delivery System

`paishu-engineering-delivery-system` is installed in Canonical Portable
and mirrored to Live as an explicit-only, support-only Skill. It helps the Host
and selected final owner map engineering tasks across existing Skills while
preserving one final-delivery owner.

Its installation does not make it a semantic route, final owner, provider
executor, or permission source. Current is a separate delivery derivative;
future lifecycle changes require their own exact approval and validation.

## Boundary

The system may:

- classify engineering subdomains and owners;
- identify the final owner and support owners;
- produce `paishu-engineering-delivery-handoff/v1`;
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

<!-- PAISHU_META updated_at=2026-09-26T03:12:25+08:00 last_verified_at=2026-09-26T03:12:25+08:00 authority_scope=portable source_hash=sha256:a43f69471173f4e5e9b9dc32b8706fafedfe013b0b8e1c671ad89523cf544476 freshness_status=current supersedes=none superseded_by=none -->

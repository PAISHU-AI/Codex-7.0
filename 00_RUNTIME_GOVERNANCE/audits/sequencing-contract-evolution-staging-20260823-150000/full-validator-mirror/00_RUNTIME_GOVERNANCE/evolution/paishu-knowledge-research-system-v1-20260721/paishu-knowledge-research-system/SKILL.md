---
name: paishu-knowledge-research-system
description: >-
  Explicit-only PAISHU Knowledge Research System support engine. It coordinates local knowledge, research evidence, RAG/retrieval readiness, vector source parity, training/courseware knowledge, and structured text extraction boundaries. It returns support handoffs to the selected
  final owner and never performs provider actions, queue creation,
  permission changes, runtime mutation, or user-visible final delivery
  by default.
license: Proprietary
metadata:
  version: "1.0.0-a2-candidate"
  author: "PAISHU"
  active_route: "PAISHU Source Route"
  activation: "explicit-only"
  role: "support-only"
---

# PAISHU Knowledge Research System

`paishu-knowledge-research-system` is an A2 staged candidate. It helps the Host and selected
final owner map domain-system work across existing Skills while preserving
one final-delivery owner.

This candidate is explicit-only and support-only. It is not promoted to
Portable, not mirrored Live, not included in Current, and not eligible for
implicit routing unless a future frozen-eval and A3/A4 plan approves that
exact change.

## Boundary

The system may:

- classify domain slices and existing owners;
- identify a selected final owner and support owners;
- produce `paishu-knowledge-research-handoff/v1`;
- list required validation gates;
- surface conflicts and stop conditions.

The system may not:

- select itself as final user-facing owner;
- act as a global router;
- bypass CEO, Cleaner, or Governance Master;
- silent ingestion;
- vector publish or mutation;
- source deletion;
- provider ingestion;
- permission mutation;
- Portable/Live/Current mutation;
- modify Portable, Live, Current, prompts, Skills, Agents, memories, or provider state.

## Integration Flow

```text
user or upstream workflow
  -> Host selects one final owner
  -> PAISHU Knowledge Research System support gate
  -> support packet with owner slices, handoffs, risks, validators
  -> selected final owner executes or plans the artifact
  -> normal project validation and governance gates
```

## Validation

Run from this directory:

```bash
python3 scripts/validate_knowledge_research_system.py validate-candidate
python3 -B -m unittest discover -s tests
```

The validator is standard-library only and performs no remote calls.

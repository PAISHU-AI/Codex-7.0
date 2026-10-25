---
name: paihang-knowledge-research-system
description: >-
  Explicit-only <UserName> Knowledge Research System support engine. It coordinates local knowledge, research evidence, RAG/retrieval readiness, vector source parity, training/courseware knowledge, and structured text extraction boundaries. It returns support handoffs to the selected
  final owner and never performs provider actions, queue creation,
  permission changes, runtime mutation, or user-visible final delivery
  by default.
license: Proprietary
metadata:
  version: "1.0.1"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
  activation: "explicit-only"
  role: "support-only"
---

# <UserName> Knowledge Research System

`paihang-knowledge-research-system` is installed in Canonical Portable and mirrored
to Live as an explicit-only, support-only Skill. It helps the Host and selected
final owner map domain-system work across existing Skills while preserving
one final-delivery owner.

Its installation does not make it a router, final owner, provider executor, or
permission source. It remains ineligible for implicit routing. Portable is its
source authority; Live is only an execution mirror. Current inclusion and any
future lifecycle change remain separate governed decisions.

## Boundary

The system may:

- classify domain slices and existing owners;
- identify a selected final owner and support owners;
- produce `paihang-knowledge-research-handoff/v1`;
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
  -> <UserName> Knowledge Research System support gate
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

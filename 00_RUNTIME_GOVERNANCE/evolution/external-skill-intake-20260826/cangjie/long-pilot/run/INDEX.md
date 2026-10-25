# Cangjie repository distilled Skill index

## Skill list

1. [`whole-source-method-map`](skills/whole-source-method-map/SKILL.md) — source-wide interpretation and critique before extraction.
2. [`triple-verified-method-unit`](skills/triple-verified-method-unit/SKILL.md) — evidence-lane extraction and accept/merge/evidence-only/reject decisions.
3. [`trigger-bound-skill-construction`](skills/trigger-bound-skill-construction/SKILL.md) — RIA++ construction, sparse links, and sibling-decoy evaluation.

## Relationship graph

```mermaid
flowchart LR
    A[whole-source-method-map] -->|produces global context for| B[triple-verified-method-unit]
    B -->|accepted units feed| C[trigger-bound-skill-construction]
    A -.->|source boundaries constrain| C
```

The first two edges are workflow dependencies. The dotted edge is composition: source limitations remain visible during construction. No contrast relationship is asserted.

## Installation status

All three are `candidate_only`. This index grants no installation or promotion authority.

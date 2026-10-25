# B+ Closed Loop Contract

## Read When

Read before any final or near-final content package.

## Owner

PAISHU Content Design Agent.

## Required Loop

1. Demand loop: produce `content-brief-v1`.
2. Knowledge loop: produce `knowledge-gate-receipt-v1`.
3. Owner loop: bind `primary_owner` and `final_owner` for every artifact.
4. Handoff loop: use `owner-handoff-v1` for cross-owner work.
5. Execution loop: receive `artifact-manifest-v1` for every returned artifact.
6. QA loop: produce `qa-evidence-v1` before delivery.
7. Delivery loop: produce `delivery-package-v1`.
8. Reuse loop: produce mutation_authority=false closeout; repeated work may become a later Skill Factory or Agent evolution candidate only through the upstream governance path.

## Status Values

Use only:

```text
complete
partial
waiting_input
manual_check
blocked
waiting_approval
```

## Knowledge Gate

Final or near-final user-specific content requires local knowledge grounding.
When no usable knowledge or user-supplied source exists, the only allowed output
is a concise source-material request plus `waiting_input`.

## Image Gate

Still-image output is never produced directly by this Agent. Use a visual brief
and typed handoff to the Multimedia Owner and one registered GPT-Image-2
vertical owner.

## Closeout Gate

Closeout may stage only a `mutation_authority=false` memory proposal and a
read-only residue report. It must not delete files, mirror Live, rebuild Current,
or claim memory synchronization.


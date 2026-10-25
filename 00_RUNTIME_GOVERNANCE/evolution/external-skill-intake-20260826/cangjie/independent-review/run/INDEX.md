# Skill card index

| Skill | Trigger | Boundary |
|---|---|---|
| `probe-before-scale` | uncertain pre-scale commitment with a safe reversible probe | not post-launch monitoring |
| `rollback-trigger-ledger` | planned or active scale needing observable pause/restart rules | not first-pilot selection |

## Relationships

- `probe-before-scale` `composes-with` `rollback-trigger-ledger`: probe evidence can justify scale; rollback governance controls the scaled phase.
- `probe-before-scale` `contrasts-with` `rollback-trigger-ledger`: the former resolves pre-scale uncertainty; the latter prevents post-launch reinterpretation.

No `depends-on` edge is asserted: either Skill can be useful independently.

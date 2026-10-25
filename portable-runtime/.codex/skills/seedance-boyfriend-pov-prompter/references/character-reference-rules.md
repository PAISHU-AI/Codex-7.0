# Character and Reference Rules

## Identity lock
Treat all designated reference views of one person as one adult identity. Preserve recognizable face structure, facial proportions, skin tone, hair color, age impression, head-to-body ratio, and natural body proportions across scenes.

Identity must survive changes in:
- lighting;
- facial expression;
- camera distance;
- outfit;
- location;
- reflection;
- time of day.

## Asset-sheet decontamination
Reference images may contain white backgrounds, multi-view layouts, labels, grids, measurement marks, static T-poses, or product-card presentation. These are metadata, not scene content. Never inherit them unless explicitly requested.

Extract only relevant visual attributes:
- face and body identity;
- wardrobe cut, color, material, pattern, layering;
- hairstyle and hair accessories;
- jewelry and other accessories;
- footwear;
- makeup when visually important.

## Look extraction
When references show different styling, assign stable looks:

```text
LOOK_01 = outfit + hairstyle + accessories + footwear
LOOK_02 = ...
```

Map every scene to exactly one look unless the user explicitly requests an on-camera change.

## Continuity inside a shot
Within a continuous shot, prohibit:
- pattern drift;
- fabric/color swaps;
- disappearing jewelry;
- hairstyle switching;
- footwear changes;
- sleeve/neckline redesign;
- spontaneous makeup change.

Natural cloth movement, wrinkles, gravity, and occlusion are allowed.

## Multiple people
Do not merge identities. If references contain multiple adults, establish one identity lock per person and specify who occupies which role.

## Reference priority
If a user says one image is the identity reference and another is only a clothing reference, do not copy the clothing model's face/body identity.

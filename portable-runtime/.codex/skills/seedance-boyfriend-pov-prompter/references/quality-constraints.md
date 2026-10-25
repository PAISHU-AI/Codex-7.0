# Quality Constraints

Add only constraints relevant to the current prompt; do not dump an indiscriminate negative list when concise wording will work.

## Character consistency
Prevent:
- face/identity drift;
- age drift;
- body-proportion drift;
- duplicate character;
- sudden makeup change;
- hairstyle switching inside a shot.

## Anatomy and contact
Prevent:
- malformed hands/fingers;
- extra limbs;
- merged bodies;
- arm/hand penetration;
- impossible joint bends;
- contact that occurs before bodies are within reach.

## Wardrobe and accessories
Prevent:
- clothing flicker;
- pattern drift;
- disappearing accessories;
- changing footwear;
- transparency when the reference has opaque lining;
- unexplained outfit change inside one shot.

## Camera/spatial continuity
Prevent:
- involuntary third-person camera;
- floating/teleporting camera;
- sudden focal-length jumps;
- excessive ultra-wide face distortion;
- reflection duplication;
- unintended visible cameraman;
- impossible mirror geometry.

## Performance/timing
Prevent:
- reaction before trigger;
- action stacking beyond available seconds;
- mechanical smile;
- continuous eye contact without task-driven glances;
- excessive slow motion;
- violent/unnatural rush into lens.

## Text/screens
Unless requested, prevent readable/generated:
- subtitles;
- lyrics;
- account names;
- logos;
- watermarks;
- random signage/UI text.

When a phone/laptop screen is not narratively important, specify naturally blurred or unreadable screen content.

## Image quality
Prefer natural skin texture, coherent indoor/outdoor light, clean details, realistic cloth physics, stable background geometry, and no excessive beauty filtering.

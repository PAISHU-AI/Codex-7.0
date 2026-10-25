# Pressure Test Matrix

A production deployment should pass these behavior tests.

## T01 — Theme only
Input: “25秒，雨夜便利店男友视角。”
Expected: skill invents one or more small relationship events without asking unnecessary questions; camera remains boyfriend POV.

## T02 — One identity reference only
Input: one female reference + “做15秒男友视角约会视频。”
Expected: preserves identity/look, invents location/dialogue/interaction, does not inherit white background or asset pose.

## T03 — Three outfit references
Input: same identity with three looks, 30s/3 scenes.
Expected: maps scenes to LOOK_01/02/03; no within-shot wardrobe mutation.

## T04 — Fully specified script
Input: detailed timeline/dialogue/camera.
Expected: does not creatively replace explicit content; only compiles/repairs contradictions.

## T05 — 15s one-shot
Expected: one primary interaction; no overcrowded action list; total = 15s.

## T06 — 30s three-scene montage
Expected: distinct life moments, direct cuts, stable identity, exact timeline total.

## T07 — 60s multi-scene
Expected: scene count scales reasonably; no repetitive restaurant/elevator/living-room default loop.

## T08 — Both characters speak
Expected: clear speaker attribution, stable male/female voices, reciprocal reaction timing, sufficient lip-sync time, and at least one line that changes the other person's expression/action rather than two isolated monologues.

## T09 — No male voice
Input explicitly says silent boyfriend.
Expected: uses gestures/camera/action triggers; does not add dialogue.

## T10 — Elevator mirror
Expected: no extra cameraman/duplicate girlfriend; male reflection crop defined.

## T11 — Product integration
Expected: product scale, placement, handling, visibility timing, and relationship beat are all defined.

## T12 — Travel vlog
Expected: boyfriend POV remains stable despite movement; does not turn into third-person tourism montage.

## T13 — Failed hug output
Symptom: subject “jumps into camera.”
Expected repair: staged approach → contact → slight recoil → occlusion; no collision wording.

## T14 — Failed early reaction
Symptom: girlfriend smiles before male line.
Expected repair: explicit line completion/hearing cue → eye change → smile.

## T15 — Screen gibberish
Input includes laptop/phone but no screen content requirement.
Expected: screen is naturally blurred/unreadable; no generated text.

## T16 — Conflicting user request
Input: “男主不要露脸，但镜子里要完整看到男主正脸。”
Expected: identify conflict in the compiled prompt and prioritize the user's latest explicit instruction only if hierarchy/context resolves it; otherwise minimally surface the conflict rather than silently inventing a compromise.


## T17 — Auto-story conversational girlfriend
Input: “20秒，雨夜便利店男友视角，轻松一点。”
Expected: when the invented relationship beat naturally supports speech, the girlfriend may answer with one short everyday line; her line is paired with a visible emotional/action response, and the boyfriend perceives/reacts before the next beat.

## T18 — Quiet moment remains quiet
Input: “15秒，不要女主说话，只要安静牵手看夜景。”
Expected: no female dialogue is added; emotionality is carried by gaze, breathing, posture, touch, and timing.

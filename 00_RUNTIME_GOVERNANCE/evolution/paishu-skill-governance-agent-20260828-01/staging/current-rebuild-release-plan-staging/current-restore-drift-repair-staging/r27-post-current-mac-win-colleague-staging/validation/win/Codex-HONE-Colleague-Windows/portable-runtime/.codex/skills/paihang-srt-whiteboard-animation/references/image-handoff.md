# Whiteboard Scene Image Handoff

Use this only when an approved scene lacks a source image. The receiving owner is
`gpt-image-2-knowledge-visualizer`; this Skill never invokes image generation.

```json
{
  "schema": "whiteboard-scene-image-brief/v1",
  "requesting_skill": "paihang-srt-whiteboard-animation",
  "receiving_skill": "gpt-image-2-knowledge-visualizer",
  "scene_id": "scene-01",
  "aspect_ratio": "16:9",
  "learning_objective": "one approved teaching point",
  "source_facts": ["approved fact"],
  "visual_subjects": ["subject with semantic role"],
  "continuity_lock": ["palette", "line weight", "character identity"],
  "style_constraints": {
    "background": "warm beige paper",
    "linework": "dark-gray sparse hand-drawn linework",
    "accent_colors": ["red", "orange", "blue"],
    "negative_space": "high"
  },
  "forbidden": ["in-image text", "photorealism", "3D", "dense texture"],
  "output_target": "user-approved local project path",
  "mutation_authority": false
}
```

The receiving vertical must validate facts and may compile a registered
`paihang-image-job/v1`. The returned `paihang-image-result/v1` is accepted only
after visual inspection and scene-continuity QA.

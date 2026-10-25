# Annotation Contract

Each scene image has one sibling `<stem>.annotation.json` file.

```json
{
  "sceneId": "scene-01",
  "canvas": {"width": 1920, "height": 1080},
  "storyBasis": "Approved scene summary",
  "sceneDurationMs": 9000,
  "elements": [
    {
      "id": "context",
      "label": "Scene context",
      "sequence": 1,
      "narrativeRole": "Establishes the approved context",
      "subtitle": "Exact source subtitle text",
      "type": "structure",
      "region": {"x": 40, "y": 80, "width": 800, "height": 850},
      "reveal": {
        "direction": "top_to_bottom",
        "startMs": 300,
        "durationMs": 2500,
        "maskPaddingPx": 20,
        "protectedRegions": []
      },
      "handPath": {"start": [440, 100], "end": [440, 900], "easing": "easeInOut"}
    }
  ]
}
```

The rectangle is a semantic reveal boundary, not permission to expose later
subjects. Earlier elements subtract later regions and their own protected regions
from the allowed mask. `direction` and `handPath` may guide a preview proxy; the
reviewed renderer owns the actual stroke path.

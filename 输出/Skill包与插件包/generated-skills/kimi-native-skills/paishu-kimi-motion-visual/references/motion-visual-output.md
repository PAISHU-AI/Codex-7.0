# Motion Visual Output

Return motion guidance in a contract-compatible shape:

```json
{
  "schema": "paishu-kimi-motion-handoff/v1",
  "motion_principles": {
    "tone": "bookish, calm, structured",
    "density": "low",
    "default_duration_ms": 420,
    "reduced_motion": "Replace movement with instant reveal or opacity change."
  },
  "scenes": [
    {
      "id": "scene-slug",
      "intent": "Meaningful reason for the movement",
      "html": {
        "effect": "fade-up",
        "trigger": "page-load or scroll",
        "duration_ms": 420
      },
      "pptx": {
        "tier": "progressive-reveal",
        "implementation_hint": "Duplicate editable slide state",
        "fallback": "Static slide"
      },
      "pdf": {
        "fallback": "Static final state"
      },
      "accessibility": {
        "reduced_motion": true,
        "reading_safe": true
      }
    }
  ],
  "qa_notes": [
    "Codex must validate final carriers.",
    "Do not promise native PPTX animation unless the prompt supplies the path."
  ]
}
```

Avoid decorative loops, fast parallax, attention-stealing movement, and motion
that hides text or controls.

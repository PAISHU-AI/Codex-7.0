# Motion Contract

Use `motion_design_contract.json` as the shared source for HTML and PPTX motion.
The contract is not a design mood board. It is a carrier handoff that keeps
motion intent, implementation, fallback, and validation together.

## Required Shape

```json
{
  "version": "motion-contract/v1",
  "asset_id": "knowledge-base-sharing-deck",
  "carriers": ["html", "pptx"],
  "principles": {
    "tone": "bookish, calm, structured",
    "duration_ms_default": 420,
    "density": "low",
    "reduced_motion": "replace movement with instant reveal and opacity change"
  },
  "scenes": [
    {
      "id": "cover-title-reveal",
      "intent": "introduce the sharing topic without distracting from the title",
      "html": {
        "effect": "fade-up",
        "implementation": "css-or-waapi",
        "trigger": "page-load",
        "duration_ms": 480
      },
      "pptx": {
        "tier": "progressive-reveal",
        "implementation": "duplicate slide with title state advanced",
        "fallback": "single static title slide"
      },
      "accessibility": {
        "reduced_motion": true,
        "reading_safe": true
      }
    }
  ],
  "qa": {
    "html_browser_check": true,
    "pptx_static_check": true,
    "reduced_motion_check": true,
    "fallback_check": true
  }
}
```

## Authoring Rules

- Keep scene IDs stable and slug-like.
- One scene describes one meaningful transition.
- Every scene needs an HTML mapping and a PPTX mapping when both carriers are
  requested.
- Every scene needs a static or reduced-motion fallback.
- Use low density for formal teaching, courseware, proposals, and bookish decks.
- Do not invent native PPTX animation support. Bind it to a verified build path
  or use progressive reveal.

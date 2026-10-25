# Carrier Source Package Output

Return one bounded first-pass carrier source package. Prefer JSON when the
prompt does not specify a different shape.

```json
{
  "schema": "paishu-kimi-carrier-source-package/v1",
  "carrier_targets": ["html", "pptx", "pdf"],
  "invocation_defaults": {
    "model": "K3-256k",
    "thinking": "high",
    "thinking_delivery": "prompt-envelope or cli-flag",
    "agent_inheritance": ["sub-agent", "agentswarm", "cluster-agent", "background-agent"]
  },
  "visual_plan_used": {
    "complete_visual_packet_available": true,
    "allowed_scope": [
      "layout",
      "typography",
      "font families",
      "font sizes",
      "color palette",
      "spacing grid",
      "PPTX layout specification",
      "document visual design contract",
      "motion/static fallback",
      "PAISHU-ppt visual rules"
    ],
    "direct_local_file_read_by_kimi": false
  },
  "visual_chain": {
    "actual_chain": [
      "PAISHU-ppt skill",
      "PAISHU visual plans",
      "Kimi K3 first-pass carrier generation",
      "Codex/PAISHU local materialization and QA"
    ],
    "semantic_equivalence": "guizang-ppt-equivalent visual capability",
    "guizang_ppt_skill_called": false
  },
  "source_used": [
    "Only facts from the approved source summary."
  ],
  "needs_source": [
    "Facts, examples, metrics, or claims that need local source confirmation."
  ],
  "outline": [
    {
      "id": "section-or-slide-slug",
      "title": "Short title",
      "purpose": "Why this page or slide exists",
      "draft_text": "Concise source-backed carrier text",
      "speaker_notes": "Optional notes for PPTX or sharing scripts",
      "html_hint": "Optional section or component hint, not a final file",
      "pptx_hint": "Optional editable layout hint, not a final slide file",
      "pdf_hint": "Optional reading-flow hint, not a final PDF file"
    }
  ],
  "motion_handoff": {
    "uses_motion_contract": true,
    "scene_ids": []
  },
  "qa_checklist": [
    "Source-backed facts only",
    "Unsupported claims isolated under needs_source",
    "Final file materialization and QA remain Codex/PAISHU"
  ]
}
```

Do not output fabricated citations, real private records, credentials, raw local
corpus excerpts, payment details, private contact details, or final file paths.

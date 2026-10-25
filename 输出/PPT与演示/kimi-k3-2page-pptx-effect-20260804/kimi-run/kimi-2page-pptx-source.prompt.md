PAISHU formal carrier invocation contract:
- Formal carriers: pptx
- Agent context: host
- Agent inheritance: sub-agent, AgentSwarm, cluster-agent, and background-agent runs must inherit the same Kimi-first policy and the same K3-256k / thinking high defaults unless explicitly overridden.
- Requested model: K3-256k
- CLI model alias: kimi-code/k3-256k
- Requested thinking: high
- Visual packet access: Kimi may use the complete approved visual plan in the prompt envelope, including layout, typography, fonts, font sizes, color palette, spacing grid, PPTX layout specification, document visual design contract, motion/static fallback contract, and PAISHU-ppt skill visual rules.
- Actual generation chain: PAISHU-ppt skill plus PAISHU visual plan plus Kimi K3 first-pass carrier generation plus Codex/PAISHU local materialization and QA.
- Equivalence boundary: this provides guizang-ppt-equivalent visual capability semantics, but the guizang-ppt skill is not called and must not be claimed as an owner, source, or execution step.
- Provider boundary: Kimi is the default first-pass generator for the requested HTML/PPTX/PDF carrier source package. Codex/PAISHU then validates, reconciles, materializes, and QA-checks the final local files. Flag gaps instead of inventing facts.

PAISHU Kimi invocation defaults:
- Requested model: K3-256k
- CLI model alias: kimi-code/k3-256k
- Requested thinking: high
- Carrier context: pptx
- Treat this as a deliberate Kimi-first carrier generation setting. Flag gaps instead of inventing facts.

---

# Kimi Adapter Task

Purpose:
- Generate a concise two-slide PPTX carrier source package for a visual effect sample.
- Topic: 知识库创建分享.
- Presenter signature: PAI老师.
- Audience: people learning how to build a usable AI/RAG knowledge base.
- Desired final local artifact: native editable PPTX, 16:9, two slides only.

Invocation Defaults:
- Model: K3-256k for formal or near-final PPTX Kimi-first carrier generation.
- Thinking: high. If the CLI has no thinking flag, this prompt envelope carries the thinking request.
- Agent inheritance: host, sub-agent, AgentSwarm, cluster-agent, and background agent contexts use the same Kimi-first route and K3-256k / thinking high defaults unless explicitly overridden.

Approved Source Summary:
- `knowledge-retrieval/` is the PAISHU project-root RAG knowledge base. It stores authoritative source files, cleaned knowledge text, and governance metadata. It is not a temporary folder or a global memory dump.
- `paishu-global-v2` is a derived vector projection for semantic/keyword retrieval. It can be rebuilt and must not overwrite the source knowledge assets.
- For self-owned knowledge assets, the default workflow is: raw input -> knowledge-base-architect builds local knowledge asset -> knowledge-graph-skill-builder compiles a `.skill` only when installable, portable, or colleague reuse is needed.
- Do not over-compile every note into a skill. Use `.skill` compilation only when the knowledge base should be portable, installable, or directly reusable.
- Knowledge assets should have category, owner, source, status, review state, and validation metadata.
- For content production, local knowledge must be searched and read before final PPT/deck text is written.
- PAISHU is an AI application implementation-oriented personal IP. Relevant public-safe positioning for this sample: AI training, AIGC content creation, AI system development, enterprise agent building, and Skill engineering capability.
- Do not include private contact details, revenue, unverified client results, or unsupported claims.

Approved Visual Plan:
- Style: 书香感 / 电子杂志 × 电子墨水 / 牛皮纸.
- Theme: A15 东方书卷 + A24 课堂讲义 for a knowledge-sharing context.
- Palette: deep ink brown `#2A1E13`, warm paper `#EEDFC7`, muted tea gold `#B8894B`, off-white `#F7EFE1`.
- Typography: use Noto Serif CJK SC or Source Han Serif style for major Chinese titles; use Noto Sans CJK SC / Source Han Sans style for body copy. Keep CJK complete fallback.
- Layout: 16:9. Safe margin around 7%. High whitespace. One main judgment per slide.
- Slide 1 should be a cover using a right-side book/tea/paper hero image and left-side editable title text.
- Slide 2 should use a paper texture background and an editable three-step method structure.
- Do not bake slide titles, body text, page numbers, or source labels into images. Text remains editable in PPTX.
- Actual visual execution chain: PAISHU-ppt skill plus PAISHU visual plan plus Kimi K3 first-pass carrier generation plus Codex/PAISHU local materialization and QA.
- Equivalence boundary: guizang-ppt-equivalent visual capability semantics only; guizang-ppt skill is not called and must not be claimed as owner, provenance, or execution evidence.

Excluded Data:
- secrets
- credentials
- raw private corpus
- private contact or payment details
- unverified commercial results
- customer names or claims not present in approved source summary

Output Format:
- Return strict JSON only, no Markdown fences.
- Schema:
{
  "deck_title": "string",
  "style_summary": "string",
  "slides": [
    {
      "slide_no": 1,
      "type": "cover",
      "title": "string",
      "subtitle": "string",
      "kicker": "string",
      "footer": "string",
      "speaker_note": "string",
      "visual_direction": "string"
    },
    {
      "slide_no": 2,
      "type": "method",
      "title": "string",
      "subtitle": "string",
      "steps": [
        {"label": "string", "title": "string", "body": "string"}
      ],
      "footer": "string",
      "speaker_note": "string",
      "visual_direction": "string"
    }
  ],
  "qa_checklist": ["string"]
}

Quality Bar:
- Keep visible slide text concise and audience-facing.
- Do not invent facts.
- Flag missing evidence instead of filling gaps.
- The sample should feel like a polished bookish training deck, not a generic corporate PPT.

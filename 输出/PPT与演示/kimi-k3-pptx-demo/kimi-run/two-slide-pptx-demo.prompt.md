PAISHU formal carrier invocation contract:
- Formal carriers: pptx
- Agent context: host
- Agent inheritance: sub-agent, AgentSwarm, cluster-agent, and background-agent runs must inherit the same Kimi-first policy and the same K3-256k / thinking high defaults unless explicitly overridden.
- Requested model: K3-256k
- Requested thinking: high
- Visual packet access: Kimi may use the complete approved visual plan in the prompt envelope, including layout, typography, fonts, font sizes, color palette, spacing grid, PPTX layout specification, document visual design contract, motion/static fallback contract, and PAISHU-ppt skill visual rules.
- Actual generation chain: PAISHU-ppt skill plus PAISHU visual plan plus Kimi K3 first-pass carrier generation plus Codex/PAISHU local materialization and QA.
- Equivalence boundary: this provides guizang-ppt-equivalent visual capability semantics, but the guizang-ppt skill is not called and must not be claimed as an owner, source, or execution step.
- Provider boundary: Kimi is the default first-pass generator for the requested HTML/PPTX/PDF carrier source package. Codex/PAISHU then validates, reconciles, materializes, and QA-checks the final local files. Flag gaps instead of inventing facts.

PAISHU Kimi invocation defaults:
- Requested model: K3-256k
- Requested thinking: high
- Carrier context: pptx
- Treat this as a deliberate Kimi-first carrier generation setting. Flag gaps instead of inventing facts.

---

# Kimi Adapter Task

Purpose:
- Generate a first-pass carrier source package for a 2-slide formal PPTX demo that proves the PAISHU rule: Kimi K3 is the first-level generation call, and Codex/PAISHU locally materializes, rebuilds, validates, and falls back when Kimi fails.

Invocation Defaults:
- Model: K3-256k.
- Thinking: high.
- If the installed Kimi CLI has no thinking flag, this envelope carries the thinking request and the run manifest records thinking_delivery.
- Agent inheritance: host, sub-agent, AgentSwarm, cluster-agent, and background-agent contexts use the same Kimi-first route and K3-256k / thinking high defaults unless explicitly overridden.

Approved Visual Plan:
- Carrier: PPTX, 16:9, two slides only.
- Theme: bookish / scholarly / electronic ink. Use warm paper, deep ink, muted brass, sage grey, serif title feeling, restrained editorial layout, and clear slide hierarchy.
- Font direction: CJK-complete title in Noto Serif CJK SC; body in Noto Sans CJK SC.
- Slide 1 should be a cover: "Kimi K3 首级调用" with the subtitle "Codex/PAISHU 本地重建与 QA" and small PAISHU attribution.
- Slide 2 should explain the closed loop: "首级生成，次级落盘" and show a clear flow from Kimi K3 first-pass carrier source to Codex/PAISHU local materialization, QA, and immediate fallback on clear provider failure.
- Actual visual execution chain: paishu-content-file-design plus paishu-ppt-skill plus PAISHU visual plan plus Kimi K3 first-pass carrier generation plus Codex/PAISHU local materialization and QA.
- Equivalence boundary: guizang-ppt-equivalent visual capability semantics only; guizang-ppt skill is not called and must not be claimed as owner, provenance, or execution evidence.

Approved Source Summary:
- The user clarified: Kimi K3 should be the first-level call for formal or near-final HTML/PPTX/PDF generation.
- Codex/PAISHU should be the local materialization, rebuild, QA, and fallback path.
- For PPTX, the local deck must remain editable and must not be a full-slide screenshot.
- Kimi direct provider failure should trigger immediate Codex/PAISHU local fallback; do not keep sending prompts just to reach three attempts.

Excluded Data:
- secrets
- credentials
- raw private corpus
- private contact or payment details
- local files or undisclosed knowledge base content

Allowed Claims:
- Kimi K3 is the first-level generation call.
- Codex/PAISHU owns local materialization, native PPTX rebuild, QA, and fallback.
- Clear Kimi provider failure causes immediate local fallback.
- K3-256k and thinking high are the default for formal/near-final PPTX carrier generation.

Forbidden Claims:
- Do not claim guizang-ppt was used.
- Do not claim Kimi directly read local files.
- Do not invent product, legal, financial, policy, token, or provider-status claims.
- Do not include private implementation traces in visible slide copy.

Output Format:
- Return concise JSON only, with:
  - deck_title
  - theme_tokens
  - slides: two slide objects, each with page_type, title, subtitle or body, visual_direction, speaker_notes
  - qa_checklist
  - fallback_note

Quality Bar:
- Flag missing evidence instead of filling gaps.
- Keep the deck copy short and audience-facing.
- Preserve editable PPTX intent.

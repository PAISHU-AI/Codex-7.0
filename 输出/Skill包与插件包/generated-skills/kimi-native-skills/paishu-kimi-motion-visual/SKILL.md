---
name: paishu-kimi-motion-visual
description: PAISHU Kimi-native motion visual generation skill for HTML, PPTX, and PDF carrier source packages. Use inside Kimi CLI when Codex supplies a motion contract or asks Kimi to generate dynamic visual structure, progressive reveal plans, reduced-motion behavior, static fallbacks, or motion-aware slide/page outlines for the Kimi-first carrier route.
license: PAISHU-Proprietary
compatibility: Kimi CLI Agent Skills loaded with --skills-dir; motion contract remains Codex/PAISHU-owned and carrier-validated.
metadata:
  paishu_route: PAISHU Source Route
  codex_adapter: kimi-cli-adapter
  paired_skills: paishu-kimi-carrier-draft, paishu-kimi-prompt-envelope
---

# PAISHU Kimi Motion Visual

Use this skill to generate motion-aware carrier source material from a
Codex-supplied motion contract. Motion is a cross-carrier design contract, not
decoration.

## Boundary

- Kimi may suggest scene order, motion intent, HTML effect hints, progressive
  reveal slide mapping, reduced-motion behavior, and static fallbacks.
- Kimi must not promise unverified native PPTX animation, bypass local
  materialization and QA, or drop motion requirements when provider execution is
  constrained.
- Codex/PAISHU validates the motion contract and locally materializes final
  HTML/PPTX/PDF carriers.

## Drafting Rules

1. Tie each motion scene to meaning: reveal, emphasis, comparison, navigation,
   continuity, or reading focus.
2. Keep teaching, courseware, report, and bookish decks low-density and calm.
3. Use the same carrier invocation defaults supplied by Codex: Kimi model
   `K3-256k` and requested thinking high unless explicitly overridden.
4. If a sub-agent, AgentSwarm, cluster-agent, or background-agent requested this
   generation, inherit the same Kimi-first carrier defaults and external-send /
   fallback boundary.
5. Use the complete approved visual packet supplied by Codex, including
   typography, font sizes, colors, PPTX layout specification, PAISHU-ppt visual
   rules, and static fallback. Treat guizang-ppt equivalence as visual semantics
   only; do not claim the `guizang-ppt` skill was called.
6. For PPTX, prefer progressive reveal unless Codex provided a verified native
   animation path.
7. Include reduced-motion and static fallback for every moving scene.
8. Return motion hints as contract excerpts, not final implementation claims.

Read [references/motion-visual-output.md](references/motion-visual-output.md)
for the provider handoff shape.

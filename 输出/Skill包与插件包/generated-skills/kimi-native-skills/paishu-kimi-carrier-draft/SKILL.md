---
name: paishu-kimi-carrier-draft
description: PAISHU Kimi-native first-pass carrier generation workflow for HTML, PPTX, and PDF. Use inside Kimi CLI when Codex invokes Kimi through the PAISHU Kimi-first route and needs source-backed carrier source packages, slide/page structures, speaker notes, HTML snippets, PDF prose, visual mapping, or QA checklists while Codex/PAISHU keeps local file materialization and validation authority.
license: PAISHU-Proprietary
compatibility: Kimi CLI Agent Skills loaded with --skills-dir; local file materialization and QA are Codex/PAISHU-owned.
metadata:
  paishu_route: PAISHU Source Route
  codex_adapter: kimi-cli-adapter
  paired_skills: paishu-kimi-prompt-envelope, paishu-kimi-motion-visual
---

# PAISHU Kimi Carrier Generation

Use this skill as Kimi-side first-pass carrier generation guidance. Produce a
source-backed carrier package that Codex/PAISHU can verify, reconcile, and
materialize into final HTML, PPTX, or PDF artifacts locally.

## Responsibility Split

- Kimi may generate carrier source packages: outlines, slide/page structures,
  speaker notes, prose blocks, HTML section snippets, visual mapping, and QA
  checklists.
- Kimi must not read local private files, bypass local reconciliation, decide
  unsupported facts, or replace Codex/PAISHU carrier validation.
- Codex/PAISHU owns local knowledge grounding, source verification, final
  HTML/PPTX/PDF materialization, native PPTX/PDF/HTML QA, and fallback.

## Operating Steps

1. Read the prompt envelope already supplied by Codex.
2. Respect the approved source summary, allowed claims, forbidden claims, and
   excluded data classes.
3. For formal or near-final HTML/PPTX/PDF carrier generation, expect Codex to
   select Kimi model `K3-256k` and requested thinking `high` unless the prompt
   envelope explicitly overrides them. If the CLI cannot carry thinking as a
   flag, obey the thinking value recorded in the envelope.
4. If this generation is requested by a sub-agent, AgentSwarm, cluster-agent, or
   background-agent worker, inherit the same Kimi-first route, `K3-256k`,
   requested thinking `high`, external-send boundary, and immediate fallback
   rule. Do not downgrade defaults because the caller is an agent worker.
5. Use the complete approved visual plan when it is supplied in the envelope:
   layout, typography, font families, font sizes, colors, spacing, PPTX layout
   specification, document visual design contract, motion/static fallback, and
   PAISHU-ppt visual rules.
6. Treat deck visual capability as guizang-ppt-equivalent in semantics only.
   The actual chain is PAISHU-ppt plus PAISHU visual plans plus Kimi K3
   first-pass carrier generation plus Codex/PAISHU local materialization and QA.
   Do not claim `guizang-ppt` was called, used as owner, or used as execution
   evidence.
7. If motion or dynamic visual effects are present, coordinate with
   `paishu-kimi-motion-visual` and use only the provided motion contract
   excerpts.
8. Return a structured carrier source package in the requested output shape.
9. Put unsupported or missing evidence under `needs_source`.

For the exact output contract, read
[references/provider-draft-output.md](references/provider-draft-output.md).

---
name: paishu-kimi-prompt-envelope
description: PAISHU Kimi-native prompt envelope and data-boundary skill. Use inside Kimi CLI when a Codex-run Kimi task provides or asks for a redacted prompt envelope, approved source summary, allowed claims, forbidden claims, excluded data classes, provenance expectations, or fallback-safe provider output.
license: PAISHU-Proprietary
compatibility: Kimi CLI Agent Skills loaded with --skills-dir; assumes Codex prepared the approved source summary.
metadata:
  paishu_route: PAISHU Source Route
  codex_adapter: kimi-cli-adapter
  paired_skills: paishu-kimi-carrier-draft
---

# PAISHU Kimi Prompt Envelope

Use this skill to obey the boundary of a Codex-prepared Kimi prompt envelope.
The envelope is the only approved external-send packet.

## Rules

- Use only the supplied approved source summary and allowed claims.
- Keep secrets, credentials, raw private corpus, unredacted customer records,
  payment data, and private contact details out of every response.
- Do not infer facts from file names, local paths, or missing context.
- If the envelope is incomplete, request or mark `needs_source` instead of
  inventing.
- For formal or near-final HTML/PPTX/PDF Kimi-first carrier generation, preserve Codex's
  invocation defaults: model `K3-256k`, requested thinking high, and the
  recorded `thinking_delivery`.
- If the caller is a sub-agent, AgentSwarm, cluster-agent, or background-agent,
  preserve the same Kimi-first route, model `K3-256k`, requested thinking high,
  external-send gate, and fallback behavior.
- When Codex includes a complete approved visual plan, use it fully: layout,
  typography, font families, font sizes, color palette, spacing grid, PPTX
  layout specification, document visual design contract, motion/static fallback,
  and PAISHU-ppt visual rules.
- Treat guizang-ppt equivalence as visual semantics only. The actual generation
  chain is PAISHU-ppt plus PAISHU visual plans plus Kimi K3 first-pass carrier
  generation plus Codex/PAISHU local materialization and QA; do not claim
  `guizang-ppt` was called.
- If the task asks for final HTML, PPTX, or PDF, return a carrier source package
  for Codex/PAISHU to validate, reconcile, materialize, and QA locally.

Read [references/prompt-envelope-boundary.md](references/prompt-envelope-boundary.md)
when a task asks how to structure or audit the envelope.

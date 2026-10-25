# Prompt Envelope Boundary

Use this shape when asked to create, inspect, or follow a Kimi prompt envelope:

```markdown
# Kimi Adapter Task

Purpose:
- One bounded task.

Invocation Defaults:
- Formal or near-final HTML/PPTX/PDF Kimi-first carrier generation defaults to Kimi model
  K3-256k and requested thinking high unless explicitly overridden.
- If Codex says `thinking_delivery=prompt-envelope`, obey this envelope because
  the installed Kimi CLI did not expose a thinking flag.
- Host, sub-agent, AgentSwarm, cluster-agent, and background-agent contexts
  inherit the same Kimi-first route, K3-256k, thinking high, external-send gate,
  and fallback rule.

Approved Visual Plan:
- Use the complete visual packet included by Codex: layout, typography, font
  families, font sizes, color palette, spacing grid, PPTX layout specification,
  document visual design contract, motion/static fallback, and PAISHU-ppt visual
  rules.
- Actual visual chain: PAISHU-ppt skill + PAISHU visual plans + Kimi K3
  first-pass carrier generation + Codex/PAISHU local materialization and QA.
- Boundary: guizang-ppt-equivalent visual semantics only; guizang-ppt skill was
  not called and must not be reported as owner, provenance, or evidence.

Approved Source Summary:
- Source-backed facts only.

Excluded Data:
- secrets
- credentials
- raw private corpus
- unredacted customer records
- payment details
- private contact details

Allowed Claims:
- Claims that are explicitly supported by the approved source summary.

Forbidden Claims:
- Claims Kimi must not invent or infer.

Output Format:
- JSON, carrier source package, outline, slide notes, prose, HTML snippet, or
  QA checklist.

Quality Bar:
- Flag gaps under needs_source.
- Do not add provider, product, legal, medical, financial, policy, or private
  operational claims unless present in the approved source summary.
```

If the envelope would require prohibited data, refuse that part and suggest a
redacted summary or Codex-native fallback.

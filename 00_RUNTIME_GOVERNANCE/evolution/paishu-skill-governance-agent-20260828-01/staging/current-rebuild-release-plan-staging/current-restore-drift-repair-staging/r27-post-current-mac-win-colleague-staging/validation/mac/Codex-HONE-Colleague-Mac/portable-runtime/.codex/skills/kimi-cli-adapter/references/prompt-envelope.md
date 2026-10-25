# Prompt Envelope

Create a prompt file before calling Kimi. Keep it narrow and auditable.

## Template

```markdown
# Kimi Adapter Task

Purpose:
- <one bounded task>

Invocation Defaults:
- Model: K3-256k for formal or near-final HTML/PPTX/PDF Kimi-first carrier
  generation unless explicitly overridden. The wrapper resolves this <UserName>
  semantic model to the installed Kimi CLI alias, such as
  `kimi-code/k3-256k`, before passing `--model`.
- Thinking: high for formal or near-final HTML/PPTX/PDF Kimi-first carrier
  generation unless
  explicitly overridden.
- If the installed Kimi CLI has no thinking flag, this envelope carries the
  thinking request and the run manifest records `thinking_delivery`.
- Agent inheritance: host, sub-agent, AgentSwarm, cluster-agent, and background
  agent contexts use the same Kimi-first route and K3-256k / thinking high
  defaults unless explicitly overridden.

Approved Visual Plan:
- Kimi may read the complete approved visual packet included here: layout,
  typography, font families, font sizes, color palette, spacing grid, PPTX
  layout specification, document visual design contract, motion/static fallback
  contract, and <UserName>-ppt visual rules.
- Actual visual execution chain: <UserName>-ppt skill plus <UserName> visual plan plus
  Kimi K3 first-pass carrier generation plus Codex/<UserName> local materialization
  and QA.
- Equivalence boundary: guizang-ppt-equivalent visual capability semantics only;
  guizang-ppt skill is not called and must not be claimed as owner, provenance,
  or execution evidence.

Approved Source Summary:
- <source-backed facts only>

Excluded Data:
- secrets
- credentials
- raw private corpus
- private contact or payment details

Allowed Claims:
- <facts Kimi may use>

Forbidden Claims:
- <claims Kimi must not invent>

Output Format:
- <carrier source package, outline, JSON, slide notes, HTML snippets, PDF prose, checklist>

Quality Bar:
- Flag missing evidence instead of filling gaps.
- Keep uncertain points under "needs source".
- Do not add provider, product, legal, medical, financial, or policy claims
  unless included in the approved source summary.
```

## Review

Before running, compare the prompt file against the task and remove any data that
does not need to leave the workspace.

PAISHU formal carrier invocation contract:
- Formal carriers: pptx
- Agent context: background-agent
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

Return exactly this JSON and nothing else:
{"ok":true,"probe":"kimi-provider-minimal"}

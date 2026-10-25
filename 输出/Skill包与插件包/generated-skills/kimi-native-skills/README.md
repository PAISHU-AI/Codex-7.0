# PAISHU Kimi Native Skills

This directory is a Kimi CLI native skills root. Load it with:

```bash
kimi --skills-dir "/absolute/path/to/kimi-native-skills"
```

Skills included:

- `paishu-kimi-carrier-draft`: first-pass carrier source generation guidance for HTML/PPTX/PDF.
- `paishu-kimi-prompt-envelope`: prompt envelope and data boundary.
- `paishu-kimi-motion-visual`: motion visual draft handoff.

Codex/PAISHU still owns local knowledge retrieval, source verification, final
HTML/PPTX/PDF materialization, QA, and fallback through `kimi-cli-adapter`.

Formal or near-final HTML/PPTX/PDF Kimi-first carrier generation defaults to Kimi model
`K3-256k` with requested thinking `high`. Codex passes `--model K3-256k` through
the adapter and records thinking in the prompt envelope/manifest when the
installed Kimi CLI exposes no thinking flag.

The same defaults apply when Codex invokes Kimi through a sub-agent, AgentSwarm,
cluster-agent, or background-agent worker. Worker agents must inherit the
Kimi-first route, model `K3-256k`, requested thinking `high`, external-send
gate, and immediate fallback rule.

Codex may include the complete approved visual plan in the Kimi prompt envelope:
layout, typography, font families, font sizes, color palette, spacing, PPTX
layout specification, document visual design contract, motion/static fallback,
and PAISHU-ppt visual rules. The visual capability is guizang-ppt-equivalent in
semantics only; the actual chain is PAISHU-ppt plus PAISHU visual plans plus
Kimi K3 first-pass carrier generation plus Codex/PAISHU local materialization
and QA, and `guizang-ppt` is not called.

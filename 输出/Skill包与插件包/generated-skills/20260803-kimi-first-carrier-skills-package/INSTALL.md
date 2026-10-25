# PAISHU Kimi-First Carrier Skills Install Notes

Package date: 2026-08-03

## Included Skills

- `kimi-cli-adapter`: explicit Kimi CLI provider adapter with health check, bounded timeout, prompt envelope, manifest, failure classification, and Codex-native fallback signal.
- `paishu-motion-visual-system`: shared motion contract and QA for dynamic HTML/PPTX/PDF/static fallback requirements.
- `paishu-content-file-design`: carrier-rule dependency and final output authority for HTML/PPTX/PDF/DOCX/XLSX packages.
- `paishu-ppt-skill-main`: actual PAISHU PPT/web deck visual production rules used for PPT/deck visual semantics.

## Install Into A Codex Skills Root

Copy each skill folder into the target skills root:

```bash
cp -R skills/kimi-cli-adapter "$HOME/.codex/skills/"
cp -R skills/paishu-motion-visual-system "$HOME/.codex/skills/"
cp -R skills/paishu-content-file-design "$HOME/.codex/skills/"
cp -R skills/paishu-ppt-skill-main "$HOME/.codex/skills/"
```

For this PAISHU workspace, the canonical source remains:

```text
portable-runtime/.codex/skills/
```

## Pair With Kimi Native Skills

This Codex-side bundle is paired with the independent Kimi-native skills root:

```text
output/generated-skills/kimi-native-skills/
```

Load it directly in Kimi CLI:

```bash
kimi --skills-dir "/Users/hinchamtsang/GPT Codex PAISHU HONE /output/generated-skills/kimi-native-skills"
```

Or pass it through the Codex adapter wrapper:

```bash
python3 portable-runtime/.codex/skills/kimi-cli-adapter/scripts/kimi_run.py \
  --skills-dir "/Users/hinchamtsang/GPT Codex PAISHU HONE /output/generated-skills/kimi-native-skills" \
  --formal-carrier pptx \
  --prompt-file /absolute/path/prompt.md \
  --out-dir /absolute/path/kimi-run \
  --label carrier-draft \
  --timeout-seconds 120 \
  --confirm-external-send
```

## Binding Behavior

HTML, PPTX, and PDF production uses `paishu-content-file-design` as the final output owner. Formal or near-final HTML/PPTX/PDF generation automatically triggers the Kimi-first route decision and adapter preflight. Codex first reads and redacts local sources, then `kimi-cli-adapter` calls Kimi K3 to generate the first-pass carrier source package only after current-task external-send confirmation, while `paishu-motion-visual-system` supplies motion-contract excerpts only when dynamic effects are requested. If Kimi lacks login/token/quota, times out, returns an empty/unsafe result, returns a clear provider error, or cannot reconcile with source material, Codex/PAISHU local generation continues with the same carrier and motion contracts. External-send denial or prohibited prompt data fails closed without attempting Kimi. Use `--retry-transient-failures --max-attempts 3` only for explicit transient retry; do not keep sending prompts merely to reach 3 attempts.

Formal or near-final HTML/PPTX/PDF Kimi-first carrier generation runs add one `--formal-carrier`
flag per requested carrier. Unless explicitly overridden, the adapter selects
Kimi model `K3-256k` and requested thinking `high`. Current Kimi CLI 0.31.1
does not expose a `--thinking` flag, so the wrapper records thinking in the
prompt envelope and manifest instead of passing an unsupported CLI argument.

If the Kimi carrier generation run is invoked from a sub-agent, AgentSwarm,
cluster-agent, or background-agent path, pass the corresponding
`--agent-context` flag and keep the same Kimi-first defaults. Worker agents
inherit model `K3-256k`, requested thinking `high`, external-send confirmation,
and immediate fallback on clear provider failure.

Kimi may receive the complete approved visual plan in the prompt envelope:
layout, typography, font families, font sizes, colors, spacing, PPTX layout
specification, document visual design contract, motion/static fallback, and
PAISHU-ppt visual rules. This gives guizang-ppt-equivalent visual capability
semantics only. The actual chain is `paishu-content-file-design` +
`paishu-ppt-skill` + PAISHU visual plans + Kimi K3 first-pass carrier generation
and Codex/PAISHU local materialization and QA; do not claim `guizang-ppt` was
called.

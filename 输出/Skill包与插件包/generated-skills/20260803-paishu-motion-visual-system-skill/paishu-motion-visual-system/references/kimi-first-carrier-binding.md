# Kimi-First Motion Binding

Use this note when `paishu-motion-visual-system` is paired with
`kimi-cli-adapter` for HTML, PPTX, or PDF generation.

## Responsibility Split

- `paishu-motion-visual-system`: motion contract, carrier mapping, reduced-motion
  and static fallback QA.
- `kimi-cli-adapter`: external provider prompt envelope, Kimi CLI execution,
  manifest, failure classification, and Codex-native fallback signal.
- `paishu-content-file-design`: final file output authority.
- Codex native workflow: local knowledge grounding, file creation, validation,
  and final reconciliation.

## What Kimi Receives

Send only a compact source summary, requested carrier list, style constraints,
and the motion scenes that affect the draft. Do not send raw private corpora,
secrets, credentials, customer records, or unredacted local files.

## Fallback

If Kimi is unavailable, unauthenticated, out of token/quota/credits, rate-limited,
not approved for external send, or returns unsafe output, keep the same
`motion_design_contract.json` and proceed with Codex-native HTML/PPTX/PDF
generation. Do not drop dynamic requirements just because Kimi failed.

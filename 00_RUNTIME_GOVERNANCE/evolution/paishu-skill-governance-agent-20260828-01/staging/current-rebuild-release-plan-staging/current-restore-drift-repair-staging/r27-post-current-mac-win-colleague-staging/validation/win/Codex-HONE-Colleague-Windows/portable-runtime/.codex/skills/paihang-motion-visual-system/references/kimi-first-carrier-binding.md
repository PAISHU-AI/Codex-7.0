# Kimi-First Motion Binding

Use this note when `paihang-motion-visual-system` is paired with
`kimi-cli-adapter` for HTML, PPTX, or PDF generation.

## Responsibility Split

- `paihang-motion-visual-system`: motion contract, carrier mapping, reduced-motion
  and static fallback QA.
- `kimi-cli-adapter`: external provider prompt envelope, Kimi CLI execution,
  Kimi K3 first-pass carrier generation, manifest, failure classification, and
  Codex/<UserName> local fallback signal.
- `paihang-content-file-design`: final file output authority.
- Codex/<UserName> local workflow: local knowledge grounding, file materialization,
  validation, and final reconciliation.

## What Kimi Receives

Send only a compact source summary, requested carrier list, style constraints,
and the motion scenes that affect the carrier source package. Do not send raw
private corpora, secrets, credentials, customer records, or unredacted local
files.

## Fallback

If Kimi is unavailable, unauthenticated, out of token/quota/credits, rate-limited,
not approved for external send, or returns unsafe output, keep the same
`motion_design_contract.json` and proceed with Codex/<UserName> local
HTML/PPTX/PDF generation. Do not drop dynamic requirements just because Kimi
failed.

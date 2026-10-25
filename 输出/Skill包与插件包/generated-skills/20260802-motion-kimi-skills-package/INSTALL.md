# PAISHU Motion + Kimi Skills Install Notes

Package date: 2026-08-02

## Included Skills

- `paishu-motion-visual-system`: cross-carrier motion contract and QA for HTML,
  PPTX, PDF, and static fallbacks.
- `kimi-cli-adapter`: explicit Kimi CLI provider adapter with health check,
  prompt-envelope, execution manifest, and export wrapper.

## Install Into A Codex Skills Root

Copy each skill folder into the target skills root:

```bash
cp -R skills/paishu-motion-visual-system "$HOME/.codex/skills/"
cp -R skills/kimi-cli-adapter "$HOME/.codex/skills/"
```

For this PAISHU workspace, the canonical source remains:

```text
portable-runtime/.codex/skills/
```

Live mirror and Current package rebuild are separate governed steps and are not
performed by this package.

## Invocation

Use explicit calls after installation:

```text
$paishu-motion-visual-system
$kimi-cli-adapter
```

The Kimi adapter will not run `kimi -p` unless its wrapper receives
`--confirm-external-send`.

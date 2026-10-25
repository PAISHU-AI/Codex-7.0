# Sources And Boundary

## Route

Active route: `PAISHU Source Route`

Compatibility groups are lookup metadata only:

- `kimi-cli-adapter`: Engineering
- `paishu-motion-visual-system`: Content / Creative

## Ownership

Both skills are PAISHU-owned original assets with `PAISHU-Proprietary` license
frontmatter and adjacent `references/source-attribution.md`.

## External Provider Boundary

This package does not include Kimi CLI, provider credentials, login state,
sessions, logs, browser profiles, API keys, or private knowledge-base content.

`kimi-cli-adapter` only wraps the local `kimi` command. Kimi prompt execution
sends prompt content outside the local workspace and requires an explicit
confirmation flag.

## Motion Boundary

`paishu-motion-visual-system` does not promise unverified native PPTX animation.
When a stable native animation path is not available, it uses progressive reveal
or embedded media with static fallback.

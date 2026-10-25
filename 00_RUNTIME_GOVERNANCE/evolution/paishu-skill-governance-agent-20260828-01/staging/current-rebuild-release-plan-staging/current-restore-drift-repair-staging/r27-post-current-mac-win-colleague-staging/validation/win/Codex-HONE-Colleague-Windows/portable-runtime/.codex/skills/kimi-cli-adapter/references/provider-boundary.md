# Provider Boundary

Kimi CLI is a provider adapter. It is not a <UserName> content owner, knowledge
source, runtime authority, package manager, authentication manager, or router.

## Allowed

- Health check the local `kimi` command.
- Run one bounded prompt with `kimi -p` after explicit confirmation.
- Capture response and manifest evidence.
- Export a specific or most recent session after explicit confirmation.
- Report provider availability without sending task data.

## Forbidden

- Silent prompt execution.
- Sending raw private corpora or secrets.
- Running `kimi login`, `kimi provider add`, `kimi provider remove`, `kimi web`,
  `kimi server`, `kimi upgrade`, or `kimi update` as part of adapter execution.
- Using `--auto` or `--yolo`.
- Treating Kimi output as verified local knowledge.
- Replacing the Office, content, deck, or knowledge owner.

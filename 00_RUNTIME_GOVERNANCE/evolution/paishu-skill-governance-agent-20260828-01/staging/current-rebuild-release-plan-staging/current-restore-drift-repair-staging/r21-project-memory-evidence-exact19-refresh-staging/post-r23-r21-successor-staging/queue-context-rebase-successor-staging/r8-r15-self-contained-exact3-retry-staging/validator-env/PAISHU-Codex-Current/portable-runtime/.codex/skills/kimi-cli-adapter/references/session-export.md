# Session Export

Kimi supports:

```bash
kimi export [sessionId] -o <path> -y --no-include-global-log
```

Use `scripts/kimi_export.py` so the command is explicit and leaves a manifest.

Rules:

- Export only after explicit user approval.
- Prefer an exact `--session-id` when available.
- Use `--no-include-global-log`.
- Treat the ZIP as sensitive if the session contains private prompt content.
- Do not package Kimi exports into a public deliverable unless separately
  reviewed.

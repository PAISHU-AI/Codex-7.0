# Health Checks

Run `scripts/kimi_health.py` before calling Kimi.

The health check verifies:

- executable path from `PATH`;
- `kimi --version`;
- `kimi --help`;
- `kimi export --help`;
- `kimi doctor --help`.

It does not run a prompt, login, mutate provider configuration, or open the web
UI. If health fails, report the exact status and stop before any provider call.

# 光核超级智体 Launcher Runtime Debug Report

## Read When

Before changing the 光核超级智体 `.app` launcher, local server lifecycle, settings/diagnostics UI, or when the app appears to open and immediately die.

## Owner

Debugger + desktop/API implementation.

## Update Trigger

`.app` executable, `launcher.sh`, `run.sh`, `server.py` startup behavior, port lifecycle, or local diagnostics behavior changes.

## Validation

Run `./doctor.sh`, launch `光核超级智体.app` through macOS `open`, verify `/api/health`, `/api/settings`, `/api/diagnostics`, `lsof -iTCP:8765`, and screenshots.

## Symptoms

- User reported the software was "dead" and could not really run.
- Previous `.app` wrapper used a fragile chain: `.app` -> Terminal -> `.command` -> `run.sh` -> Python server.
- A later background launcher variant started the server, served initial `/app` files, then the server disappeared.
- UI lacked real settings controls and visible dependency diagnostics, making startup failures opaque.
- A later DMG test opened only after manually copying the full `光核超级智体` folder from `/Volumes/光核超级智体/` to `/Applications/光核超级智体/`, proving the mounted DMG read-only volume blocked runtime writes such as `agent-runtime/server-state.json`.

## Reproduction

1. Stop any prior service on port `8765`.
2. Run the `.app` executable path directly and then check `/api/health`.
3. The fragile/background launcher showed initial log lines and served `/app`, but `lsof -nP -iTCP:8765 -sTCP:LISTEN` no longer found a Python listener after the launcher exited.

## Root Cause

The app was not packaged as a stable application process. It delegated execution to Terminal or a child background process. In the background variant, the Python server process did not survive the launcher lifecycle reliably, so the UI could open while the API died immediately afterward.

This was not caused by the OpenAI gateway. The API can run in local-diagnostic mode without `OPENAI_API_KEY`.

The DMG-specific startup failure is caused by running the folder directly from `/Volumes/*`. A mounted DMG is read-only, but this software writes runtime state, logs, memory, settings, and generated assets under `agent-runtime/`.

## Fix

- Replaced the `.app` executable behavior so it calls `launcher.sh` directly.
- Changed `launcher.sh` to perform Python discovery and preflight, then `exec` the Python server as the foreground app process.
- Added unbuffered startup logs and `agent-runtime/logs/launcher.log`.
- Added `agent-runtime/server-state.json` with PID, port, app URL, API URL, Python executable, and startup time.
- Added `/api/settings` and `/api/diagnostics`.
- Added a Settings UI with gateway settings, function switches, model status, and dependency diagnostics.
- Added `doctor.sh` for local package self-check.
- Added scroll-safe layout rules for main content, sidebar, and right runtime panel.
- Added `/Volumes/*` detection to `launcher.sh`: when launched from a mounted DMG, it copies the full folder to `/Applications/光核超级智体` if needed, then relaunches from that writable copy.
- Changed `run.sh` and `启动光核超级智体.command` to delegate to `launcher.sh` so every startup path shares the same read-only-volume detection and lifecycle behavior.

## Verification

- `python3 -m py_compile server.py`
- `node --check app/app.js`
- `sh -n launcher.sh`
- `sh -n run.sh`
- `zsh -n 启动光核超级智体.command`
- `sh -n doctor.sh`
- `plutil -lint 光核超级智体.app/Contents/Info.plist`
- `./doctor.sh`
- `open 光核超级智体.app`
- `curl http://127.0.0.1:8765/api/health`
- `curl http://127.0.0.1:8765/api/settings`
- `curl http://127.0.0.1:8765/api/diagnostics`
- `lsof -nP -iTCP:8765 -sTCP:LISTEN`
- Desktop screenshot: `输出/开发原型/guanghe-super-agent-desktop-20260706/screenshot-settings.png`
- Mobile screenshot: `输出/开发原型/guanghe-super-agent-desktop-20260706/screenshot-settings-mobile.png`

### 2026-07-07 UI/API Follow-up

- Confirmed `/api/health`, `/api/bootstrap`, `/api/settings`, `/api/model/status`, `/api/diagnostics`, `/api/models`, `/api/skills`, `/api/knowledge/documents`, `/api/memory`, `/api/media`, and `/api/openapi.json` all return HTTP 200 from the running local service.
- Confirmed a fake local API key can round-trip through `/api/settings`; the follow-up settings read reports `hasApiKey=true`, `apiKeyPreview=已保存`, and no plaintext API key field.
- Confirmed diagnostics checks are all OK for app/runtime/config/default prompt/knowledge index/skill folder/font folder/memory/links/media.
- Confirmed the Settings gateway block now has a visible `保存网关设置` button, and the Chat page screenshot has no visible overlap after the compact composer/right-sidebar pass.

## Regression Risk

- If a future `.app` wrapper returns immediately after spawning the server, the same "dead app" symptom can return.
- If users launch an old DMG build directly from `/Volumes` without the relocation guard, runtime writes can fail again.
- If Python is not available in common macOS paths, the app still cannot run until a bundled runtime is added.
- A future Tauri/Electron build should preserve `/api/settings`, `/api/diagnostics`, and server-state logging.

## Prevention

- Keep `.app` launcher process tied to the server lifecycle until a real desktop runtime is built.
- Treat DMG as transport only. The runtime location must be writable, normally `/Applications/光核超级智体`.
- Run `./doctor.sh` before handoff.
- Do not call the app shippable if `/api/health`, `/api/diagnostics`, and `lsof` do not confirm a live process after launch.

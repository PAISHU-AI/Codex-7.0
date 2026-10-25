# 光核超级智体 Desktop Prototype

## Read When

Before running, packaging, replacing, or extending the 光核超级智体 local Agent software prototype.

## Owner

Product + desktop/API implementation.

## Update Trigger

Desktop wrapper, local server startup, model gateway, local vector knowledge base, local Skill runtime, UI route, API base URL, or packaging path changes.

## Validation

Run `./doctor.sh`, open the `.app`, verify `/api/health`, `/api/settings`, `/api/models`, `/api/media`, `/api/diagnostics`, local knowledge ingestion/upload/link/search, local Skill creation/upload/link/translation, font install/list, API-key save/clear, system prompt settings, appearance settings, app icons, AI dialogue mode filtering, image generation Skill filtering, media library, video placeholder, screenshots, and app-wrapper executable permission.

## Deliverable

The software prototype lives at:

```text
输出/开发原型/guanghe-super-agent-desktop-20260706/
```

Main entry points:

- `光核超级智体.app`: macOS wrapper. It runs `launcher.sh`, which becomes the foreground Python service process and opens the UI.
- `launcher.sh`: `.app` entry launcher with DMG read-only volume detection, `/Applications` relocation, Python discovery, preflight check, log writing, and foreground server execution.
- `启动光核超级智体.command`: double-clickable startup script that delegates to `launcher.sh`.
- `run.sh`: shell launcher that delegates to `launcher.sh`.
- `doctor.sh`: local dependency and package self-check.
- `package-dmg.sh`: creates a clean DMG containing the full `光核超级智体/` folder and excludes `.env`, logs, pid/server-state, screenshots, `.DS_Store`, and Python caches.
- `server.py`: local HTTP API, vector retrieval, Skill runtime, model gateway, image/media gateway, and static app server.
- `app/`: desktop UI that calls `/api/*`.
- `design/AgentTaskComposer.tsx`: React + Tailwind single-file reference component for the compact AI task composer.
- `app/assets/icons/`: user-supplied in-app PNG icon, user-supplied desktop-icon source copy, and legacy PNG fallbacks; in-app navigation uses a matching inline SVG icon system.
- `agent-runtime/default-system-prompt.md`: bundled default 光核超级智体 system prompt supplied by the user.
- `README.md`: local run and configuration instructions.

## GitHub Source Repository

Read When: Before syncing, cloning, auditing, or replacing the GitHub copy of the 光核超级智体 source.
Owner: Desktop/API implementation + release packaging.
Update Trigger: Remote URL, visibility, default branch, package exclusions, or source handoff workflow changes.
Validation: Verify `git status`, `git ls-remote --heads origin main`, `gh repo view`, and ignored secret/runtime paths before claiming the remote is current.

- Remote: `https://github.com/PAISHU-AI/guanghechaojizhiti`
- Visibility: private.
- Default branch: `main`.
- Uploaded source root: `输出/开发原型/guanghe-super-agent-desktop-20260706/`.
- Initial source commit: `3b9a2d91e8c22000decaba95bdba8b761891f1d1`.
- Excluded from git: `.env`, `.env.*`, `dist/`, `.DS_Store`, Python caches, generated screenshots, `agent-runtime/server-state.json`, `agent-runtime/agent.pid`, and runtime log files.

## Product Surface

This version is a simplified Codex-style Agent, not a public web page and not an OpenAI “install center”.

1. `AI对话`: user enters a task from the bottom sticky compact composer, selects knowledge, generation model, language model, local Skill, optional image attachment, and reference count through a refined pill toolbar; the UI splits developer mode and office mode with segmented controls. Developer mode filters development-route Skills. Office mode filters office-route Skills and supports automatic Skill selection or manual selection. The middle area is a fixed central chat canvas without the visible `Conversation View / 会话视图` title; the large canvas is dedicated to the prompt bubble, processing status, and dynamic generation stream. The right runtime sidebar uses compact local-memory and output/source cards at the top, then keeps the queue and clickable task detail below. The left navigation rail can collapse into an icon rail, the Settings entry sits beside the local API status in the lower-left footer, and the right runtime sidebar can be shown or hidden from the top bar. The server retrieves or uses selected local knowledge, assembles prompt context, adds enabled long/temporary memory, and calls the model gateway.
2. `图片生成`: user creates text-to-image or image-to-image tasks. The UI only shows image-generation Skills. Text-to-image disables upload boxes; image-to-image enables separate reference-image and product-image upload boxes. Outputs are saved into the media library.
3. `视频生成`: reserved product surface for future video model integration.
4. `素材库`: user sees uploaded reference/product images and generated image 输出/PPT与演示/outputs as thumbnails with download links.
5. `本地知识库`: user pastes source material, uploads supported text files, or imports a local file/folder path; the server chunks it and writes every generated knowledge record into the single local vector index under `agent-runtime/knowledge/`.
6. `本地Skill`: user creates local `SKILL.md` files, uploads `.md/.skill/.txt` Skill files, imports local `SKILL.md` paths/folders by copying them into `agent-runtime/skills/`, translates Skills through the configured model gateway, and can call the installed colleague-pack skills.
7. `设置`: user sees and edits OpenAI/domestic gateway presets, saves or clears the local API key from the gateway block itself, refreshes available models, edits/saves/restores the system prompt, sees model status, toggles knowledge/Skill/long-memory/temporary-memory functions, checks local diagnostics, changes 10 UI themes, day/night mode, language, font family, font scale, density, and installs runtime fonts. The lower-left sidebar also exposes compact quick controls for theme, mode, font, and font scale; quick-control option labels stay two characters or shorter where practical. Theme metadata and visual tokens are extracted into `app/theme-presets.js` and `app/theme-presets.css`, while `app/styles.css` owns layout and component rules.

The previous image/video material library and local install center are intentionally removed from the core software loop until the local Agent foundation is stable.

## 2026-07-07 UI/API Stability Pass

Read When: Before changing the gateway settings form, lower-left appearance controls, chat composer toolbar, or right runtime sidebar.
Owner: Product + frontend/API implementation.
Update Trigger: Gateway save UX, API-key persistence, quick appearance controls, composer configuration layout, right runtime panel density, or local API diagnostics change.
Validation: Run `node --check app/app.js`, `node --check app/theme-presets.js`, `python3 -m py_compile server.py`, shell syntax checks, `./doctor.sh`, localhost API/static-resource smoke tests, and desktop screenshots for `#chat` and `#settings`.

- Added a visible `保存网关设置` submit button inside the gateway/API-key block so users do not need to find the global save button at the bottom of the Settings page.
- Kept API-key persistence server-side: `/api/settings` can save a local `.env` key, but public settings responses do not return the plaintext key.
- Shortened lower-left quick appearance option labels through compact theme/font labels, for example `星云黑场` renders as `星云`.
- Reworked the chat task composer toolbar from fixed-width single-line chips into an adaptive grid with smaller responsive type and truncation controls.
- Tightened the right runtime sidebar with denser context cards, shorter queue items, and truncation for long model/path metadata.
- Current diagnostics report all local runtime checks OK: app directory, runtime directory, config file, default prompt, knowledge index, skill folder, font folder, memory file, links registry, and media folder.

## Desktop Strategy

This version uses a dependency-light local software shell:

- Python standard-library HTTP server;
- vanilla HTML/CSS/JavaScript frontend;
- localhost API;
- local JSON persistence;
- zero-dependency hashing vector index;
- local `agent-runtime/` for knowledge, vector index, Skills, and model config;
- local `agent-runtime/memory/` for long memory and temporary memory;
- local `agent-runtime/media/` for uploaded references and generated assets;
- local `.env` for API-key persistence;
- 10 bundled UI fonts plus uploaded font files and linked-resource registry under `agent-runtime/`;
- local settings and diagnostics endpoints;
- app launcher logs under `agent-runtime/logs/`;
- user-supplied PNG icon for the UI and `Contents/Resources/Guanghe.icns` generated from the user-supplied desktop icon for the macOS wrapper;
- Chrome App Mode or normal browser fallback for the UI.

Rust and TypeScript are not part of the current implementation. A future Tauri/Rust shell plus TypeScript frontend can improve packaging, native lifecycle control, typed UI refactors, and long-term maintainability, but should preserve the local API contract in `docs/api/guanghe-super-agent-api-20260706.md`.

The current `.app` is a folder-scoped wrapper, not a standalone self-contained app bundle. It must be distributed with its sibling files in the same `光核超级智体/` folder.

The DMG is only a transport container. A mounted DMG path under `/Volumes/` is read-only and cannot be used as the runtime location because the local Agent writes `agent-runtime/server-state.json`, logs, settings, memory, and generated assets. The launcher detects `/Volumes/*`, copies the complete folder to `/Applications/光核超级智体` when needed, and relaunches the app from the writable copy. Manual fallback:

```bash
cp -R "/Volumes/光核超级智体/光核超级智体" "/Applications/光核超级智体"
cd "/Applications/光核超级智体"
./启动光核超级智体.command
```

## API Boundary

The API is local-only by default:

```text
http://127.0.0.1:8765/api
```

The server auto-selects the next available port if `8765` is busy.

## Local Runtime Boundary

Local runtime features write only inside:

```text
输出/开发原型/guanghe-super-agent-desktop-20260706/agent-runtime/
```

Runtime structure:

```text
agent-runtime/
  config.json
  default-system-prompt.md
  knowledge/documents.json
  knowledge/vector-index.json
  fonts/
  memory/memory.json
  media/uploads/
  media/outputs/
  media/manifest.json
  models-cache.json
  links.json
  logs/launcher.log
  server-state.json
  skills/{skill}/SKILL.md
```

No files are written to `$HOME/.codex/skills` or project `knowledge-retrieval/` in this prototype.

User-installed assets are single-rooted:

- Runnable Skills are always read from `agent-runtime/skills/{skill}/SKILL.md`.
- Uploaded or path-imported Skills are copied into `agent-runtime/skills/`; external paths are trace metadata only.
- Generated/imported knowledge is always written into `agent-runtime/knowledge/documents.json` and `agent-runtime/knowledge/vector-index.json`.
- Path-imported knowledge reads external files once, then uses the local runtime copy for retrieval.

## Model Gateway

The server can call OpenAI or domestic OpenAI-compatible endpoints:

```text
POST {baseUrl}/responses
POST {baseUrl}/chat/completions
GET  {baseUrl}/models
```

Configuration:

- `.env` for local secrets and model overrides. The Settings screen can write or clear the API key in this file.
- `agent-runtime/config.json` for provider/base URL/default model.
- default text model is `gpt-5.5`; availability is verified by the configured gateway model list.
- image model defaults to `gpt-image-2`.
- domestic presets include DeepSeek, Qwen/DashScope, Moonshot/Kimi, Zhipu GLM, SiliconFlow, and custom OpenAI-compatible gateways.
- bundled default system prompt in `agent-runtime/default-system-prompt.md`, with custom edits stored in `agent-runtime/config.json`.
- Settings UI and `/api/settings` for gateway, API-key status, feature switches, appearance, and prompt controls.
- `OPENAI_API_KEY` remains server-side only; settings responses never return the real key.

When no API key is present, the UI remains runnable and AI dialogue returns a local diagnostic message.

## Current Limitations

- Local vector retrieval is lightweight hashing-vector retrieval, not production embeddings.
- Records are JSON files, not SQLite.
- No streaming response UI yet.
- Text/Markdown/JSON/CSV/HTML/YAML upload and local path import/indexing are supported; PDF/Word parsing is not implemented yet.
- Runtime font upload is supported for `.ttf`, `.otf`, `.ttc`, `.woff`, and `.woff2`; fonts are not installed into the OS.
- Image generation is implemented for text-to-image and image-to-image; video generation is a reserved page without model calls yet.
- The `.app` wrapper is not signed or notarized.
- The `.app` wrapper depends on sibling files in the distributed folder; moving only the `.app` out of the folder will break startup.
- Python is discovered from local/common macOS paths; a fully bundled Python runtime is still future packaging work.

## Next Implementation Path

1. Add SQLite persistence.
2. Add PDF/Word parsing and safer customer-file scanning.
3. Add embedding-based vector search.
4. Add streaming model responses.
5. Add image/video generation gateway.
6. Package with Tauri/Electron or a signed installer.

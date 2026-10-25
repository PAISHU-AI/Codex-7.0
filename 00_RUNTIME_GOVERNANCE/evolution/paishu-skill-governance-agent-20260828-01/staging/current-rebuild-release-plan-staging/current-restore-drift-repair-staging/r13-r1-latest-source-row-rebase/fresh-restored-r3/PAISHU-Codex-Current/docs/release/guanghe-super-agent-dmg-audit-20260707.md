# 光核超级智体 DMG Audit 2026-07-07

## Read When

Before rebuilding, sharing, or diagnosing the `光核超级智体` desktop DMG.

## Owner

Desktop/API implementation + release packaging.

## Update Trigger

Runtime files, bundled skills, app icons, package exclusions, launcher lifecycle, or DMG script changes.

## Validation

Run `./doctor.sh`, API smoke tests, residue scans, `./package-dmg.sh`, `hdiutil verify`, and mounted-DMG source checks.

## Scope

Package source:

```text
输出/开发原型/guanghe-super-agent-desktop-20260706/
```

The `.app` wrapper is not self-contained. It expects sibling files such as `launcher.sh`, `server.py`, `app/`, and `agent-runtime/`. The DMG therefore ships a complete `光核超级智体/` folder, not a standalone drag-only app bundle.

## Audit Result

- Built DMG: `输出/开发原型/guanghe-super-agent-desktop-20260706/dist/光核超级智体-20260707.dmg`.
- DMG size: 66 MB.
- SHA256: `45b5764f41d55cf826aeaa753e6a043145f2825c7eb7504f7ae04171a9615c9a`.
- V5.3 source skills installed: 93 / 93.
- Runtime valid `SKILL.md` folders: 104.
- Extra runtime skills: 11 product-owned defaults or image/content helpers: `wechat-html`, `rewrite`, `moments`, `spoken-script`, `strategy`, `ppt`, `brand-visual-asset-system`, `ecommerce-content-factory`, `gpt-image-2-content-factory`, `paishu-social-card-skill`, `poster-prompt-designer`.
- In-app icon source is stored at `app/assets/icons/app-icon.png`.
- Desktop icon source is stored at `app/assets/icons/desktop-icon.png`.
- macOS icon is stored at `光核超级智体.app/Contents/Resources/Guanghe.icns`.
- Bundled runtime fonts: 10 files under `agent-runtime/fonts/`.
- Local runtime data files are empty initialization files: knowledge, memory, media manifest.
- AI dialogue layout merges `运行过程` and `生成结果 · 动态过程` into one Codex-style `任务生成流`, with prompt bubble, processing status, dynamic stages, final output, output/source sidecar, and a separate local-memory side panel.
- Settings includes an in-block `保存网关设置` button for API-key persistence. Public settings status hides the plaintext key and only reports saved state.
- The lower-left appearance controls use compact theme/font labels, and the AI task composer/right runtime sidebar use the 2026-07-07 compact adaptive layout.
- User-installed Skills are forced into `agent-runtime/skills/`; path install copies Skill folders/files into the runtime directory.
- Imported/generated knowledge is forced into `agent-runtime/knowledge/`; external paths are read once and kept only as trace metadata.

## Package Exclusions

`package-dmg.sh` excludes:

- `.env`
- `.DS_Store`
- `__pycache__/`
- `*.pyc`
- `*.pyo`
- `screenshot-*.png`
- `agent-runtime/agent.pid`
- `agent-runtime/server-state.json`
- `agent-runtime/logs/*.log`
- `dist/`

## Verification Notes

- `./doctor.sh` passed.
- `python3 -m py_compile server.py` passed.
- `node --check app/app.js` passed.
- `plutil -lint 光核超级智体.app/Contents/Info.plist` passed.
- Browser screenshot validation passed for the AI dialogue empty state and a submitted local-diagnostic task. The task view shows a single `任务生成流` with prompt bubble, processing status, final output first, process stages below, output/source sidecar, and non-overlapping bottom dock.
- API smoke test passed for `/api/health`, `/api/bootstrap`, `/api/openapi.json`, `/api/agent/chat`, `/api/memory`, and `/api/images/generate`.
- The image-generation smoke test used local-diagnostic mode because no API key is packaged.
- `hdiutil verify` passed for the DMG.
- Mounted-DMG check found the full `光核超级智体/` folder, `.app`, launcher, server, runtime, 104 skills, 10 fonts, app icon, desktop icon, `.icns`, the latest gateway-save UI, compact appearance labels, adaptive task composer/right-sidebar code, and the single-root storage policy.
- Mounted-DMG strict forbidden scan found no `.env`, logs, pid/server-state, `.DS_Store`, Python caches, or generated screenshot files.

## Known Limitations

- The app is not signed or notarized.
- A local Python 3 runtime must exist on the target Mac until a bundled runtime or Tauri build is produced.
- API keys are intentionally not packaged. Users configure them in Settings or local `.env` after first launch.

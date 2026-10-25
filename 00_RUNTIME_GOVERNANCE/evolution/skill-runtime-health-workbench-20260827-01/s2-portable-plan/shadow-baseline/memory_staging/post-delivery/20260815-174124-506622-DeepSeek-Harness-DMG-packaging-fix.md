# Post-Delivery Memory Proposal: DeepSeek Harness DMG packaging fix

Schema: `paishu/post-delivery-memory-proposal-v1`
Mutation Authority: `false`
Portable Promotion: pending separately compiled, exact-target, plan-bound A3
Live Mirror: pending later exact-target A4 from verified Portable

Read When: Before continuing or auditing this delivered work.
Owner: Project assistant.
Update Trigger: The deliverable changes, is superseded, moved, or invalidated.
Validation: Re-run or re-check the validation items below.

## Timestamp

20260815-174124-506622

## Summary

修复 Electron DMG runtime staging：在 vendor/loader/node_modules 保留 workspace 包解析入口，重建并替换 /Applications 旧 app。

## Deliverables

- /Users/hinchamtsang/GPT Codex PAISHU HONE /DeepSeek Harness convergence version/apps/electron/dist/DeepSeek Harness-0.1.0-rc.5-arm64.dmg

## Validation

- hdiutil verify 通过；SHA-256=655744831bbf2e11ec7087924940883917b43e61325e88941611698bd1fe2855；DMG 挂载后 codesign --verify 通过、broken_symlinks=0、loader 可解析 dsh-session-projection/session-telemetry-otel/subprocess-local/knowledge/knowledge-local；/Applications 新 app 同样通过签名和 loader 解析验证。

## Durable Memory

Electron extraResources 未保留根 harness/node_modules；DeepSeek Harness packaged runtime 必须从 vendor/loader/node_modules 提供 loader 可见的 workspace 包链接，并在 verify-packaged-runtime 中用 createRequire 覆盖动态 loader imports。

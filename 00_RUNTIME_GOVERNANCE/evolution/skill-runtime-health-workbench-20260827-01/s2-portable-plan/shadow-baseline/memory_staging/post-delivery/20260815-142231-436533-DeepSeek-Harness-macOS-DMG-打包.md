# Post-Delivery Memory Proposal: DeepSeek Harness macOS DMG 打包

Schema: `paishu/post-delivery-memory-proposal-v1`
Mutation Authority: `false`
Portable Promotion: pending separately compiled, exact-target, plan-bound A3
Live Mirror: pending later exact-target A4 from verified Portable

Read When: Before continuing or auditing this delivered work.
Owner: Project assistant.
Update Trigger: The deliverable changes, is superseded, moved, or invalidated.
Validation: Re-run or re-check the validation items below.

## Timestamp

20260815-142231-436533

## Summary

为 DeepSeek Harness convergence version 安装依赖，修复测试 stub 类型缺口，生成 macOS arm64 DMG，并完成 hdiutil 校验、SHA-256、只读挂载检查和 packaged-runtime 校验。

## Deliverables

- /Users/hinchamtsang/GPT Codex PAISHU HONE /DeepSeek Harness convergence version/apps/electron/dist/DeepSeek Harness-0.1.0-rc.5-arm64.dmg

## Validation

- pnpm exec tsc -b tsconfig.client.json；pnpm run desktop:dist；packaged runtime contains no user credentials or user state；hdiutil verify VALID；只读挂载含 DeepSeek Harness.app 和 Applications 链接；SHA-256 4ac254ddc55a4487a4fda320dea40646b53b6985a4b0b69d891fa3dcf2f19878。

## Durable Memory

DMG 打包需要先补齐 client 测试 fake 的 workspace file RPC、preview callbacks 和 attachment callbacks；electron-builder 当前无有效 Developer ID，会生成未签名 DMG。

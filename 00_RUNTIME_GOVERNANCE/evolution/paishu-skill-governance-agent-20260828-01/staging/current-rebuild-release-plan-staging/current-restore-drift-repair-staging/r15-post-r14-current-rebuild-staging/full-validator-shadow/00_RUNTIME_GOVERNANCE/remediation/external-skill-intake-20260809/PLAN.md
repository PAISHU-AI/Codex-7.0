# 2026-08-09 站酷skills包清创融合计划

## Scope

88 个原始 ZIP 已固定为来源快照。用户已明确确认这 88 个包均可安装、融合；本计划因此改为**全量能力吸收**：每个来源包都必须映射到一个或多个 PAISHU Portable 目标。最终运行时不直接启用 88 个原包入口，而是按去重后的意图、责任边界和依赖关系融合或新建 PAISHU-owned skills，避免重复路由和同类提示词冲突。

## Source Preservation

- 保留 `source-zips/` 的全部 88 个原始 ZIP 和 `expanded/` 的逐包解包树；它们不得被融合结果覆盖、移动或清理。
- `SOURCE-MANIFEST.tsv`、`SKILL-INVENTORY.tsv` 与 `STATIC-RISK-INDEX.tsv` 是本次审查的可追溯证据。
- 来源快照保留原包源码、提示词、模板及目录结构；已按用户确认的再授权与署名替换权，将作者与许可证材料改为 PAISHU。它是本次融合的完整可复核来源，绝不因安装或融合删除。
- 最终激活 Skill 统一使用 `author: paishu` 元数据；按照授权需要可重组、改写或吸收来源方法、提示词与模板，但不将原包目录作为第二套运行时入口。

## Evidence

- Source ZIP inventory SHA-256: `35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88`
- 初轮 11 项融合加 1 项新建只是一轮去重试装，不是最终收口数量。后续以逐包能力映射为准，确保 88 个包都有明确归宿。

## Frozen Portable Targets

融合目标为 `gpt-image-2-ecommerce-visual-studio`, `gpt-image-2-knowledge-visualizer`, `paishu-social-card-skill`, `ai-video-generation`, `paishu-motion-visual-system`, `design-contract-workbench`, `content-strategy-master`, `search-content-optimizer`, `business-strategy-commander`, `user-insight-commander`, `group-daily-newspaper`，以及归宿矩阵列明的既有 owner Skills。新建 PAISHU Skills 为：`paishu-ant-design-workbench`, `paishu-app-store-listing-workbench`, `paishu-chart-visualization-workbench`, `paishu-evidence-driven-recovery`, `paishu-feishu-workbench`, `paishu-figma-handoff-adapter`, `paishu-mobile-design-provider-adapter`, `paishu-product-page-prd-workbench`, `paishu-short-video-content-workbench`, `paishu-video-postproduction-workbench`, `paishu-web-media-acquisition-adapter`, `paishu-website-audit-workbench`, `paishu-wechat-draft-publishing-adapter`。

## Boundaries and Validation

- Final PAISHU-authored asset metadata uses `author: paishu` where metadata exists.
- Still-image handoffs remain within the existing GPT-Image-2 vertical plus engine path.
- Live mirroring、Current rebuild、source-snapshot deletion 与 provider actions 需要在 Portable 逐包映射、结构验证与精确目标清单完成后另行执行；来源快照删除永远不在本计划内。公众号适配器的首登/草稿/下载权限见 `WECHAT-AUTH-BOUNDARY.md`，首次扫码仍须用户现场完成。
- Validate target pre-hashes, unique frontmatter names, route integrity, prohibited-path exclusion, GPT-Image-2 contracts, and target post-hashes.
- 同时验证 Portable 的 `paishu-source-capability-registry.json`：88/88 来源哈希、50 个 canonical Skill、`source:` 精确别名、证据路径和 9 个 explicit-only adapter 边界必须一致。

<!-- PAISHU_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=project source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->

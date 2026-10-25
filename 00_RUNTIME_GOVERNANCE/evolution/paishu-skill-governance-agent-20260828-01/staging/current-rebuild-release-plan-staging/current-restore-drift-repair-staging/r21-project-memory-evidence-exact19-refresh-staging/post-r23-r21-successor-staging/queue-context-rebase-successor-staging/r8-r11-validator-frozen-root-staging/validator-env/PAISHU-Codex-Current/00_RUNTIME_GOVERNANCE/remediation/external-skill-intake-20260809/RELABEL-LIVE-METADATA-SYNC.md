# PAISHU 来源哈希重标后的精确 Live 同步

日期：2026-08-09  
范围：仅同步 `LIVE-SYNC-PLAN.md` 中的 24 个已融合或新建的 `SKILL.md`；不处理其他 Portable/Live 漂移、Agent、memory、Current 或外部平台。

## 计划绑定

- 已完成的首次来源清单替换：`1988f18845e7eec9f4c9f022b144c20f8c4b0f8af48cf0967f8c292265cc9ba4` -> `20467a24c19ee530dc48fe45430656c1776e84b62645e831644606e850d6d26b`
- 当前最终来源清单替换：`20467a24c19ee530dc48fe45430656c1776e84b62645e831644606e850d6d26b` -> `35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88`
- Live 精确预哈希：`LIVE-SYNC-PLAN.md` 表内当前的「Portable 后哈希」。
- Portable 精确后哈希：执行前重新计算；每个目标只能在其 Live 预哈希仍匹配时覆盖。

## 目标

`ai-video-generation`、`business-strategy-commander`、`content-strategy-master`、`design-contract-workbench`、`gpt-image-2-ecommerce-visual-studio`、`gpt-image-2-knowledge-visualizer`、`group-daily-newspaper`、`paishu-motion-visual-system`、`paishu-social-card-skill`、`search-content-optimizer`、`user-insight-commander`、`paishu-ant-design-workbench`、`paishu-app-store-listing-workbench`、`paishu-chart-visualization-workbench`、`paishu-evidence-driven-recovery`、`paishu-feishu-workbench`、`paishu-figma-handoff-adapter`、`paishu-mobile-design-provider-adapter`、`paishu-product-page-prd-workbench`、`paishu-short-video-content-workbench`、`paishu-video-postproduction-workbench`、`paishu-web-media-acquisition-adapter`、`paishu-website-audit-workbench`、`paishu-wechat-draft-publishing-adapter`。

## 执行结果

首次 24/24 目标的 Live 预哈希均匹配；逐文件比较确认 Live 文件仅将 `1988…` 替换为 `20467…` 后就与 Portable 完全相同，随后已精确镜像。最终 `20467… -> 35f1…` 同样通过逐文件预检并已镜像；最终 24/24 后哈希均等于 Portable。

最终镜像后运行 `python3 scripts/audit_portable_runtime.py`：328 个 Portable Skill 与 328 个 Live Skill 均可发现；本批 24 个目标没有 content drift，Skill frontmatter/重复名称/路由验证均无失败。审计仍报告先前存在的 `seedance-prompt` 内容差异、Custom Agent 差异与 memory 差异；它们不在本同步范围内，未被覆盖或修改。

<!-- PAISHU_META created_at=2026-08-09T00:00+08:00 updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=project source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=LIVE-SYNC-PLAN.md -->

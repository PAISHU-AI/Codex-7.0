---
title: "站酷 Skills 外部来源治理包"
source_asset: "10_GOVERNANCE/zk-skills-intake-20260809"
source_id: "zk-skills-intake-20260809"
source_status: "review"
source_owner: "PAISHU CDO + Knowledge Base Architect + Rule Governor"
vector_publish_status: "staged"
retrieval_policy: "non-retrievable-until-review"
last_reviewed_at: "2026-08-09T02:14+08:00"
access_tier: "internal"
language: "zh-CN"
---

# 站酷 Skills 外部来源治理包

来源资产：`knowledge-retrieval/10_GOVERNANCE/zk-skills-intake-20260809`

## dedup-and-relationships

# 去重与关系账本

## Read When

当要更新来源、避免方法卡重复、或判断新来源应 merge / delta / hold 时读取。

## Owner

PAISHU CDO + Knowledge Base Architect。

## Update Trigger

来源哈希、文本相似/重复关系或现有 PAISHU 知识资产覆盖改变。

## Validation

字节级重复组由同一次 ZIP 扫描得出；方法层合并保持所有来源 ID 可追溯。

## 字节级跨归档重复

- D01 · `sha256:08eba9e83e405e0c…`：`ai-storyboard.zip` → `ai-storyboard/references/visual-language.md`；`storyboard-creation.zip` → `ai-storyboard/references/visual-language.md`
- D02 · `sha256:21e8d445b6a8025d…`：`ai-storyboard.zip` → `ai-storyboard/references/directing-sharp-edges.md`；`storyboard-creation.zip` → `ai-storyboard/references/directing-sharp-edges.md`
- D03 · `sha256:2f165bc340b5e374…`：`ai-storyboard.zip` → `ai-storyboard/references/image-to-storyboard.md`；`storyboard-creation.zip` → `ai-storyboard/references/image-to-storyboard.md`
- D04 · `sha256:75ee72648b1191f5…`：`ai-storyboard.zip` → `ai-storyboard/references/composite-image-guide.md`；`storyboard-creation.zip` → `ai-storyboard/references/composite-image-guide.md`
- D05 · `sha256:7653f0a2f60f6d04…`：`critique.zip` → `critique/reference/cognitive-load.md`；`impeccable.zip` → `impeccable/reference/cognitive-load.md`
- D06 · `sha256:76f6672ab80e3208…`：`ai-storyboard.zip` → `ai-storyboard/references/directing-patterns.md`；`storyboard-creation.zip` → `ai-storyboard/references/directing-patterns.md`
- D07 · `sha256:ad5807301cae2846…`：`ai-storyboard.zip` → `ai-storyboard/references/video-prompt-guide.md`；`storyboard-creation.zip` → `ai-storyboard/references/video-prompt-guide.md`
- D08 · `sha256:bc0993d3a7b6f619…`：`ai-storyboard.zip` → `ai-storyboard/references/character-scene-design.md`；`storyboard-creation.zip` → `ai-storyboard/references/character-scene-design.md`
- D09 · `sha256:c047724521f6f73e…`：`critique.zip` → `critique/reference/heuristics-scoring.md`；`impeccable.zip` → `impeccable/reference/heuristics-scoring.md`
- D10 · `sha256:c06060f5fbe7463e…`：`ai-storyboard.zip` → `ai-storyboard/references/cinematography-techniques.md`；`storyboard-creation.zip` → `ai-storyboard/references/cinematography-techniques.md`
- D11 · `sha256:c493df4615a167b0…`：`ai-storyboard.zip` → `ai-storyboard/references/scene-templates.md`；`storyboard-creation.zip` → `ai-storyboard/references/scene-templates.md`
- D12 · `sha256:cac02b735eee6941…`：`critique.zip` → `critique/reference/personas.md`；`impeccable.zip` → `impeccable/reference/personas.md`
- D13 · `sha256:dda0752731e204ae…`：`ai-storyboard.zip` → `ai-storyboard/references/storyboard-methodology.md`；`storyboard-creation.zip` → `ai-storyboard/references/storyboard-methodology.md`
- D14 · `sha256:fe283def177a721e…`：`ai-storyboard.zip` → `ai-storyboard/references/directing-validations.md`；`storyboard-creation.zip` → `ai-storyboard/references/directing-validations.md`

## 方法层合并规则

- `ai-storyboard.zip` 与 `storyboard-creation.zip`：保留为同一分镜方法核的两个来源，避免重复正文。
- 电商渲染族（`ecom-amazon-baby-care-pdp-renderer.zip`, `ecom-jd-consumer-electronics-selling-point-renderer.zip`, `ecom-taobao-tmall-haircare-hero-renderer.zip`, `ecom-taobao-tmall-skincare-hero-renderer.zip`, `ecom-xiaohongshu-shop-cosmetics-hero-renderer.zip`, `ecom-xiaohongshu-shop-pet-care-campaign-renderer.zip`）：归入同一“商品事实 → 图组规划 → 渠道/品类参数”方法核，保留渠道×品类差异为参数卡。
- `humanizer*`、`copy-editing`、`copywriting`、`polish`：只形成“语言质量检查”方法核，排除风格模仿和规避检测主张。
- PM 四件套：作为“拆解 → 比较 → 设计审查 → 分析报告”的评审矩阵，而不是四份独立结论。
- 高风险来源：仅保留边界卡，不与任何执行型方法合并。

## 与现有 PAISHU 资产的关系

- 分镜/视频：补充 `knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/` 与 `knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 视觉与电商图组：补充 `knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/` 和长图/视觉 SOP；不能覆盖 GPT-Image-2 生成治理。
- 写作/内容：补充既有 `writing-skills` 等资产，不覆盖 PAISHU 内容风格与事实边界。
- Agent/Skill 元方法：补充现有治理审查资产，不构成 runtime Skill 或安装决定。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## license-and-rights-matrix

# 许可证与权利矩阵

## Read When

当要引用、重写、分享、安装、出售或分发本批来源的任何内容时读取。

## Owner

PAISHU CDO + Rule Governor。

## Update Trigger

发现新的许可证、授权或来源权利信息。

## Validation

许可证字段仅描述归档中检测到的文本家族和指纹；它不授予任何复制、分发、安装或商业使用权。

| ID | 归档 | 检测到的许可证 | 状态 | 允许结论 |
|---|---|---|---|---|
| ZK-001 | `agent-browser.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-002 | `ai-storyboard.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-003 | `ant-design.zip` | `ant-design/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-004 | `app-store-screenshots.zip` | `app-store-screenshots/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-005 | `architecture-diagram-generator.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-006 | `audit-and-fix.zip` | `audit-and-fix/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-007 | `audit-website.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-008 | `baoyu-article-illustrator.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-009 | `baoyu-cover-image.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-010 | `baoyu-image-cards.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-011 | `baoyu-infographic.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-012 | `baoyu-post-to-wechat.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-013 | `brainstorming.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-014 | `brand-guidelines.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-015 | `brutalist-skill.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-016 | `chart-visualization.zip` | `chart-visualization/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-017 | `clone-website.zip` | `clone-website/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-018 | `colleague-skill.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-019 | `content-strategy.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-020 | `copy-editing.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-021 | `copywriting.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-022 | `critique.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-023 | `daily-ai-news.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-024 | `douyin-creator.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-025 | `drama-analyzer.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-026 | `ecom-amazon-baby-care-pdp-renderer.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-027 | `ecom-jd-consumer-electronics-selling-point-renderer.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-028 | `ecom-taobao-tmall-haircare-hero-renderer.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-029 | `ecom-taobao-tmall-skincare-hero-renderer.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-030 | `ecom-xiaohongshu-shop-cosmetics-hero-renderer.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-031 | `ecom-xiaohongshu-shop-pet-care-campaign-renderer.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-032 | `executing-plans.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-033 | `extract-design-system.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-034 | `feishu-cli-toolkit.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-035 | `ffmpeg.zip` | `ffmpeg/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-036 | `find-skills.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-037 | `frontend-design.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-038 | `good-mp-post.zip` | `good-mp-post/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-039 | `gstack.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-040 | `humanizer-zh.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-041 | `humanizer.zip` | `humanizer/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-042 | `image2-ecommerce-detail-pages.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-043 | `impeccable.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-044 | `interaction-design.zip` | `interaction-design/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-045 | `jackyshen-gen-short-video-script.zip` | `jackyshen-gen-short-video-script/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-046 | `jianying-editor.zip` | `jianying-editor/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-047 | `landing-page-design.zip` | `landing-page-design/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-048 | `make-interfaces-feel-better.zip` | `make-interfaces-feel-better/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-049 | `marketing-ideas.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-050 | `marketing-psychology.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-051 | `mcp-builder.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-052 | `minimalist-skill.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-053 | `motion-designer.zip` | `motion-designer/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-054 | `output-skill.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-055 | `page-prd-writer.zip` | `page-prd-writer/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-056 | `pm-competitive-compare.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-057 | `pm-design-review.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-058 | `pm-feature-teardown.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-059 | `pm-product-analysis-report.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-060 | `polish.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-061 | `pricing-strategy.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-062 | `product-marketing-context.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-063 | `product-strategy.zip` | `product-strategy/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-064 | `programmatic-seo.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-065 | `pua.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-066 | `redesign-skill.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-067 | `reflection.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-068 | `send-to-figma.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-069 | `seo-audit.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-070 | `skill-creator.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-071 | `skill-vetter.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-072 | `slack-gif-creator.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-073 | `sleek-design-mobile-apps.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-074 | `social-content.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-075 | `soft-skill.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-076 | `stitch-design.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-077 | `storyboard-creation.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-078 | `taste-skill.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-079 | `theme-factory.zip` | `theme-factory/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-080 | `ui-ux-pro-max.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-081 | `ux-designer.zip` | `ux-designer/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-082 | `vectcut.zip` | `vectcut/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-083 | `video-directing.zip` | `video-directing/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-084 | `video-editing.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-085 | `video-expert-analyzer.zip` | `video-expert-analyzer/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-086 | `video-processing-editing.zip` | `video-processing-editing/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-087 | `web-design-guidelines.zip` | `LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |
| ZK-088 | `yt-dlp-downloader.zip` | `yt-dlp-downloader/LICENSE` | PAISHU-Proprietary-v1.0 | 仅限内部学习与安全重述；不得复制、分发、安装、公开或商业使用，除非另有经核验授权 |

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## risk-and-disposition-matrix

# 风险与处置矩阵

## Read When

当决定某个来源可否继续提炼、能否进入默认检索或是否需要另开权限/安全审查时读取。

## Owner

PAISHU CDO + Rule Governor。

## Update Trigger

来源内容、风险信号、当前平台规则或外部操作边界改变。

## Validation

每条来源都具备风险标记、脚本信号、处置和方法卡路径；`hold` 来源不得被当作执行指令。

| ID | 归档 | 处置 | 脚本 | 风险标记 | 方法卡 |
|---|---|---|---:|---|---|
| ZK-001 | `agent-browser.zip` | hold-boundary-only | 0 | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/06-tools-integration-boundaries.md` |
| ZK-002 | `ai-storyboard.zip` | keep-method-delta | 0 | external-source, license-review-required, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/05-video-narrative-editing.md` |
| ZK-003 | `ant-design.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-004 | `app-store-screenshots.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-005 | `architecture-diagram-generator.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-006 | `audit-and-fix.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-007 | `audit-website.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-008 | `baoyu-article-illustrator.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-009 | `baoyu-cover-image.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-010 | `baoyu-image-cards.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-011 | `baoyu-infographic.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-012 | `baoyu-post-to-wechat.zip` | hold-boundary-only | 14 | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-013 | `brainstorming.zip` | keep-method-delta | 5 | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/07-agent-workflow-meta.md` |
| ZK-014 | `brand-guidelines.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-015 | `brutalist-skill.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-016 | `chart-visualization.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-017 | `clone-website.zip` | hold-boundary-only | 0 | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-018 | `colleague-skill.zip` | hold-boundary-only | 0 | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, identity-persona-privacy, license-review-required, never-adopt-verbatim | `../../06_RESEARCH/zk-skills-methods-20260809/kb/07-agent-workflow-meta.md` |
| ZK-019 | `content-strategy.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-020 | `copy-editing.zip` | merge-into-language-quality-core | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-021 | `copywriting.zip` | merge-into-language-quality-core | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-022 | `critique.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-023 | `daily-ai-news.zip` | hold-boundary-only | 1 | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-024 | `douyin-creator.zip` | hold-boundary-only | 0 | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-025 | `drama-analyzer.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/05-video-narrative-editing.md` |
| ZK-026 | `ecom-amazon-baby-care-pdp-renderer.zip` | merge-into-method-core | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/04-commerce-visual-delivery.md` |
| ZK-027 | `ecom-jd-consumer-electronics-selling-point-renderer.zip` | merge-into-method-core | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/04-commerce-visual-delivery.md` |
| ZK-028 | `ecom-taobao-tmall-haircare-hero-renderer.zip` | merge-into-method-core | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/04-commerce-visual-delivery.md` |
| ZK-029 | `ecom-taobao-tmall-skincare-hero-renderer.zip` | merge-into-method-core | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/04-commerce-visual-delivery.md` |
| ZK-030 | `ecom-xiaohongshu-shop-cosmetics-hero-renderer.zip` | merge-into-method-core | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/04-commerce-visual-delivery.md` |
| ZK-031 | `ecom-xiaohongshu-shop-pet-care-campaign-renderer.zip` | merge-into-method-core | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/04-commerce-visual-delivery.md` |
| ZK-032 | `executing-plans.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/07-agent-workflow-meta.md` |
| ZK-033 | `extract-design-system.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-034 | `feishu-cli-toolkit.zip` | hold-boundary-only | 0 | credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/06-tools-integration-boundaries.md` |
| ZK-035 | `ffmpeg.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/05-video-narrative-editing.md` |
| ZK-036 | `find-skills.zip` | hold-boundary-only | 0 | external-action-or-sensitive-pattern, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/06-tools-integration-boundaries.md` |
| ZK-037 | `frontend-design.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-038 | `good-mp-post.zip` | hold-boundary-only | 7 | bundled-script-not-reviewed-or-executed, external-action-or-sensitive-pattern, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-039 | `gstack.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/07-agent-workflow-meta.md` |
| ZK-040 | `humanizer-zh.zip` | merge-into-language-quality-core | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-041 | `humanizer.zip` | merge-into-language-quality-core | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-042 | `image2-ecommerce-detail-pages.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/04-commerce-visual-delivery.md` |
| ZK-043 | `impeccable.zip` | keep-method-delta | 15 | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-044 | `interaction-design.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-045 | `jackyshen-gen-short-video-script.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-046 | `jianying-editor.zip` | hold-boundary-only | 66 | bundled-script-not-reviewed-or-executed, external-action-or-sensitive-pattern, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/05-video-narrative-editing.md` |
| ZK-047 | `landing-page-design.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-048 | `make-interfaces-feel-better.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-049 | `marketing-ideas.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-050 | `marketing-psychology.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-051 | `mcp-builder.zip` | hold-boundary-only | 4 | bundled-script-not-reviewed-or-executed, external-action-or-sensitive-pattern, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/06-tools-integration-boundaries.md` |
| ZK-052 | `minimalist-skill.zip` | keep-method-delta | 0 | external-source, license-review-required, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-053 | `motion-designer.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/05-video-narrative-editing.md` |
| ZK-054 | `output-skill.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/07-agent-workflow-meta.md` |
| ZK-055 | `page-prd-writer.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/03-product-strategy-analysis.md` |
| ZK-056 | `pm-competitive-compare.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/03-product-strategy-analysis.md` |
| ZK-057 | `pm-design-review.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/03-product-strategy-analysis.md` |
| ZK-058 | `pm-feature-teardown.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/03-product-strategy-analysis.md` |
| ZK-059 | `pm-product-analysis-report.zip` | keep-method-delta | 1 | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/03-product-strategy-analysis.md` |
| ZK-060 | `polish.zip` | merge-into-language-quality-core | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-061 | `pricing-strategy.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-062 | `product-marketing-context.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-063 | `product-strategy.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/03-product-strategy-analysis.md` |
| ZK-064 | `programmatic-seo.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-065 | `pua.zip` | hold-boundary-only | 1 | bundled-script-not-reviewed-or-executed, coercive-prompting, external-action-or-sensitive-pattern, external-source, license-review-required, never-adopt-verbatim, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/07-agent-workflow-meta.md` |
| ZK-066 | `redesign-skill.zip` | keep-method-delta | 0 | external-source, license-review-required, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-067 | `reflection.zip` | keep-method-delta | 0 | external-source, license-review-required, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/07-agent-workflow-meta.md` |
| ZK-068 | `send-to-figma.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-069 | `seo-audit.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-070 | `skill-creator.zip` | hold-boundary-only | 9 | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/07-agent-workflow-meta.md` |
| ZK-071 | `skill-vetter.zip` | hold-boundary-only | 3 | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/07-agent-workflow-meta.md` |
| ZK-072 | `slack-gif-creator.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/05-video-narrative-editing.md` |
| ZK-073 | `sleek-design-mobile-apps.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-074 | `social-content.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/02-content-growth-seo.md` |
| ZK-075 | `soft-skill.zip` | keep-method-delta | 0 | external-source, license-review-required, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/07-agent-workflow-meta.md` |
| ZK-076 | `stitch-design.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-077 | `storyboard-creation.zip` | merge-into-method-core | 0 | external-source, license-review-required, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/05-video-narrative-editing.md` |
| ZK-078 | `taste-skill.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-079 | `theme-factory.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-080 | `ui-ux-pro-max.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-081 | `ux-designer.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-082 | `vectcut.zip` | hold-boundary-only | 0 | external-action-or-sensitive-pattern, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/05-video-narrative-editing.md` |
| ZK-083 | `video-directing.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/05-video-narrative-editing.md` |
| ZK-084 | `video-editing.zip` | keep-method-delta | 0 | credential-or-auth-mentions-redacted-from-methods, external-source, license-review-required, nonstandard-structure-review | `../../06_RESEARCH/zk-skills-methods-20260809/kb/05-video-narrative-editing.md` |
| ZK-085 | `video-expert-analyzer.zip` | hold-boundary-only | 8 | bundled-script-not-reviewed-or-executed, credential-or-auth-mentions-redacted-from-methods, external-action-or-sensitive-pattern, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/05-video-narrative-editing.md` |
| ZK-086 | `video-processing-editing.zip` | keep-method-delta | 9 | bundled-script-not-reviewed-or-executed, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/05-video-narrative-editing.md` |
| ZK-087 | `web-design-guidelines.zip` | keep-method-delta | 0 | external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/01-visual-ui-design.md` |
| ZK-088 | `yt-dlp-downloader.zip` | hold-boundary-only | 1 | bundled-script-not-reviewed-or-executed, external-action-or-sensitive-pattern, external-source, license-review-required | `../../06_RESEARCH/zk-skills-methods-20260809/kb/05-video-narrative-editing.md` |

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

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

# <UserName> 88-source Capability Catalog

Read When: The user explicitly names `source:<source_slug>` from the reviewed 88-source intake.
Owner: Rule Governor.
Update Trigger: The source manifest, capability matrix, or canonical target changes.
Validation: `python3 scripts/validate_source_capability_registry.py`.

This is a lookup-only compatibility catalog. It does not create a second route, a duplicate source Skill, or automatic provider execution.

| Source alias | ZIP | Canonical Skill | State | Capability digest | Adapter policy |
|---|---|---|---|---|---|
| `source:agent-browser` | `agent-browser.zip` | `browser-testing-with-devtools` | `covered_by_existing_canonical_skill` | 浏览器 QA、状态验证、证据截图 | `canonical_skill_only` |
| `source:ai-storyboard` | `ai-storyboard.zip` | `ai-video-generation` | `fused_into_canonical_skill` | 分镜、镜头意图、视频提示词 | `canonical_skill_only` |
| `source:ant-design` | `ant-design.zip` | `paihang-ant-design-workbench` | `fused_into_canonical_skill` | Ant Design 组件、token、迁移与可访问性 | `canonical_skill_only` |
| `source:app-store-screenshots` | `app-store-screenshots.zip` | `paihang-app-store-listing-workbench` | `fused_into_canonical_skill` | iOS/Android 商店截图规格与叙事排序 | `canonical_skill_only` |
| `source:architecture-diagram-generator` | `architecture-diagram-generator.zip` | `design-contract-workbench` | `fused_into_canonical_skill` | 架构图阅读者、边界、图例与交付约束 | `canonical_skill_only` |
| `source:audit-and-fix` | `audit-and-fix.zip` | `paihang-website-audit-workbench` | `fused_into_canonical_skill` | 审计、修复计划、复核闭环 | `canonical_skill_only` |
| `source:audit-website` | `audit-website.zip` | `paihang-website-audit-workbench` | `fused_into_canonical_skill` | SEO、性能、安全与内容审计分层 | `canonical_skill_only` |
| `source:baoyu-article-illustrator` | `baoyu-article-illustrator.zip` | `gpt-image-2-knowledge-visualizer` | `fused_into_canonical_skill` | 文章插图位置与视觉语法 | `canonical_skill_only` |
| `source:baoyu-cover-image` | `baoyu-cover-image.zip` | `paihang-social-card-skill` | `fused_into_canonical_skill` | 封面五维决策 | `canonical_skill_only` |
| `source:baoyu-image-cards` | `baoyu-image-cards.zip` | `paihang-social-card-skill` | `fused_into_canonical_skill` | 社交信息卡拆分与版式 | `canonical_skill_only` |
| `source:baoyu-infographic` | `baoyu-infographic.zip` | `gpt-image-2-knowledge-visualizer` | `fused_into_canonical_skill` | 信息图与图表选择 | `canonical_skill_only` |
| `source:baoyu-post-to-wechat` | `baoyu-post-to-wechat.zip` | `paihang-wechat-draft-publishing-adapter` | `explicit_only_adapter` | 公众号文章/图文转草稿 | `explicit_only_no_login_upload_download_publish` |
| `source:brainstorming` | `brainstorming.zip` | `idea-refine` | `covered_by_existing_canonical_skill` | 目标、约束、备选方案先行 | `canonical_skill_only` |
| `source:brand-guidelines` | `brand-guidelines.zip` | `brand-visual-asset-system` | `covered_by_existing_canonical_skill` | 品牌 token 与成品检查 | `canonical_skill_only` |
| `source:brutalist-skill` | `brutalist-skill.zip` | `industrial-brutalist-ui` | `covered_by_existing_canonical_skill` | 工业粗野视觉语言 | `canonical_skill_only` |
| `source:chart-visualization` | `chart-visualization.zip` | `paihang-chart-visualization-workbench` | `fused_into_canonical_skill` | 图表语法、数据检查、可编辑交付 | `canonical_skill_only` |
| `source:clone-website` | `clone-website.zip` | `frontend-pixel-replication` | `covered_by_existing_canonical_skill` | 合法页面复刻、结构拆解与原创边界 | `canonical_skill_only` |
| `source:colleague-skill` | `colleague-skill.zip` | `paihang-knowledge-pipeline` | `covered_by_existing_canonical_skill` | 经同意的人物/协作知识蒸馏 | `canonical_skill_only` |
| `source:content-strategy` | `content-strategy.zip` | `content-strategy-master` | `fused_into_canonical_skill` | 内容支柱、选题与日历 | `canonical_skill_only` |
| `source:copy-editing` | `copy-editing.zip` | `ad-copywriter` | `covered_by_existing_canonical_skill` | 既有文案诊断与精修 | `canonical_skill_only` |
| `source:copywriting` | `copywriting.zip` | `ad-copywriter` | `covered_by_existing_canonical_skill` | 营销页面文案与转化结构 | `canonical_skill_only` |
| `source:critique` | `critique.zip` | `design-review-pro` | `covered_by_existing_canonical_skill` | UX 评审、反模式与可执行建议 | `canonical_skill_only` |
| `source:daily-ai-news` | `daily-ai-news.zip` | `group-daily-newspaper` | `fused_into_canonical_skill` | 可核验 AI 新闻选题与编排 | `canonical_skill_only` |
| `source:douyin-creator` | `douyin-creator.zip` | `paihang-short-video-content-workbench` | `fused_into_canonical_skill` | 抖音选题、竞品、脚本与封面 brief | `canonical_skill_only` |
| `source:drama-analyzer` | `drama-analyzer.zip` | `ai-video-generation` | `fused_into_canonical_skill` | 情节点、戏剧功能与镜头节奏 | `canonical_skill_only` |
| `source:ecom-amazon-baby-care-pdp-renderer` | `ecom-amazon-baby-care-pdp-renderer.zip` | `gpt-image-2-ecommerce-visual-studio` | `fused_into_canonical_skill` | Amazon 母婴商品图组 | `canonical_skill_only` |
| `source:ecom-jd-consumer-electronics-selling-point-renderer` | `ecom-jd-consumer-electronics-selling-point-renderer.zip` | `gpt-image-2-ecommerce-visual-studio` | `fused_into_canonical_skill` | 京东消费电子卖点图组 | `canonical_skill_only` |
| `source:ecom-taobao-tmall-haircare-hero-renderer` | `ecom-taobao-tmall-haircare-hero-renderer.zip` | `gpt-image-2-ecommerce-visual-studio` | `fused_into_canonical_skill` | 淘宝天猫护发主图 | `canonical_skill_only` |
| `source:ecom-taobao-tmall-skincare-hero-renderer` | `ecom-taobao-tmall-skincare-hero-renderer.zip` | `gpt-image-2-ecommerce-visual-studio` | `fused_into_canonical_skill` | 淘宝天猫护肤主图 | `canonical_skill_only` |
| `source:ecom-xiaohongshu-shop-cosmetics-hero-renderer` | `ecom-xiaohongshu-shop-cosmetics-hero-renderer.zip` | `gpt-image-2-ecommerce-visual-studio` | `fused_into_canonical_skill` | 小红书彩妆店铺图组 | `canonical_skill_only` |
| `source:ecom-xiaohongshu-shop-pet-care-campaign-renderer` | `ecom-xiaohongshu-shop-pet-care-campaign-renderer.zip` | `gpt-image-2-ecommerce-visual-studio` | `fused_into_canonical_skill` | 小红书宠物护理活动图组 | `canonical_skill_only` |
| `source:executing-plans` | `executing-plans.zip` | `superpowers-executing-plans` | `covered_by_existing_canonical_skill` | 有检查点的计划执行 | `canonical_skill_only` |
| `source:extract-design-system` | `extract-design-system.zip` | `design-contract-workbench` | `fused_into_canonical_skill` | 公共页面设计 token 提取 | `canonical_skill_only` |
| `source:feishu-cli-toolkit` | `feishu-cli-toolkit.zip` | `paihang-feishu-workbench` | `explicit_only_adapter` | 飞书文档/消息/协作的最小权限调用 | `explicit_only_no_login_upload_download_publish` |
| `source:ffmpeg` | `ffmpeg.zip` | `paihang-video-postproduction-workbench` | `fused_into_canonical_skill` | 本地转码、切分、压缩与技术检查 | `canonical_skill_only` |
| `source:find-skills` | `find-skills.zip` | `agent-skill-catalog-intake` | `covered_by_existing_canonical_skill` | 能力发现、审查与采纳建议 | `canonical_skill_only` |
| `source:frontend-design` | `frontend-design.zip` | `frontend-design-pro` | `covered_by_existing_canonical_skill` | 前端界面设计与实现 | `canonical_skill_only` |
| `source:good-mp-post` | `good-mp-post.zip` | `paihang-wechat-draft-publishing-adapter` | `explicit_only_adapter` | 公众号内容整理、排版与草稿 | `explicit_only_no_login_upload_download_publish` |
| `source:gstack` | `gstack.zip` | `browser-testing-with-devtools` | `covered_by_existing_canonical_skill` | 部署后验证、截图证据与问题复现 | `canonical_skill_only` |
| `source:humanizer` | `humanizer.zip` | `human-voice-polisher` | `covered_by_existing_canonical_skill` | 英文自然表达与可读性修订 | `canonical_skill_only` |
| `source:humanizer-zh` | `humanizer-zh.zip` | `human-voice-polisher` | `covered_by_existing_canonical_skill` | 中文自然表达与可读性修订 | `canonical_skill_only` |
| `source:image2-ecommerce-detail-pages` | `image2-ecommerce-detail-pages.zip` | `gpt-image-2-ecommerce-visual-studio` | `fused_into_canonical_skill` | GPT-Image-2 电商详情页叙事 | `canonical_skill_only` |
| `source:impeccable` | `impeccable.zip` | `frontend-design-pro` | `covered_by_existing_canonical_skill` | 视觉层级、状态与响应式质量 | `canonical_skill_only` |
| `source:interaction-design` | `interaction-design.zip` | `paihang-motion-visual-system` | `fused_into_canonical_skill` | 微交互、反馈与加载状态 | `canonical_skill_only` |
| `source:jackyshen-gen-short-video-script` | `jackyshen-gen-short-video-script.zip` | `paihang-short-video-content-workbench` | `fused_into_canonical_skill` | 多平台短视频脚本 | `canonical_skill_only` |
| `source:jianying-editor` | `jianying-editor.zip` | `paihang-video-postproduction-workbench` | `explicit_only_adapter` | 本地剪映项目工作流 | `explicit_only_no_login_upload_download_publish` |
| `source:landing-page-design` | `landing-page-design.zip` | `frontend-design-pro` | `covered_by_existing_canonical_skill` | 落地页信息层级与 CTA | `canonical_skill_only` |
| `source:make-interfaces-feel-better` | `make-interfaces-feel-better.zip` | `frontend-ui-engineering` | `covered_by_existing_canonical_skill` | 细节、动效、排版与光学对齐 | `canonical_skill_only` |
| `source:marketing-ideas` | `marketing-ideas.zip` | `operations-growth-commander` | `covered_by_existing_canonical_skill` | 增长假设与渠道创意 | `canonical_skill_only` |
| `source:marketing-psychology` | `marketing-psychology.zip` | `content-strategy-master` | `fused_into_canonical_skill` | 合规的行为洞察与说服框架 | `canonical_skill_only` |
| `source:mcp-builder` | `mcp-builder.zip` | `mcp-server-builder` | `covered_by_existing_canonical_skill` | MCP 服务边界与工具设计 | `canonical_skill_only` |
| `source:minimalist-skill` | `minimalist-skill.zip` | `minimalist-ui` | `covered_by_existing_canonical_skill` | 编辑型极简 UI 规范 | `canonical_skill_only` |
| `source:motion-designer` | `motion-designer.zip` | `paihang-motion-visual-system` | `fused_into_canonical_skill` | 动效原则、节奏与交接 | `canonical_skill_only` |
| `source:output-skill` | `output-skill.zip` | `paihang-engineering-delivery-system` | `covered_by_existing_canonical_skill` | 完整交付检查与中断续交 | `canonical_skill_only` |
| `source:page-prd-writer` | `page-prd-writer.zip` | `paihang-product-page-prd-workbench` | `fused_into_canonical_skill` | 基于真实页面的精简 PRD | `canonical_skill_only` |
| `source:pm-competitive-compare` | `pm-competitive-compare.zip` | `user-insight-commander` | `fused_into_canonical_skill` | 竞品对比与策略取舍 | `canonical_skill_only` |
| `source:pm-design-review` | `pm-design-review.zip` | `design-review-pro` | `covered_by_existing_canonical_skill` | 产品视角的流程/状态评审 | `canonical_skill_only` |
| `source:pm-feature-teardown` | `pm-feature-teardown.zip` | `user-insight-commander` | `fused_into_canonical_skill` | 单功能、路径与模块拆解 | `canonical_skill_only` |
| `source:pm-product-analysis-report` | `pm-product-analysis-report.zip` | `user-insight-commander` | `fused_into_canonical_skill` | 全产品分析报告 | `canonical_skill_only` |
| `source:polish` | `polish.zip` | `human-voice-polisher` | `covered_by_existing_canonical_skill` | 文本润色与语气一致性 | `canonical_skill_only` |
| `source:pricing-strategy` | `pricing-strategy.zip` | `business-strategy-commander` | `fused_into_canonical_skill` | 定价、包装与假设边界 | `canonical_skill_only` |
| `source:product-marketing-context` | `product-marketing-context.zip` | `content-strategy-master` | `fused_into_canonical_skill` | 产品营销上下文与受众洞察 | `canonical_skill_only` |
| `source:product-strategy` | `product-strategy.zip` | `business-strategy-commander` | `fused_into_canonical_skill` | 产品战略与取舍 | `canonical_skill_only` |
| `source:programmatic-seo` | `programmatic-seo.zip` | `search-content-optimizer` | `fused_into_canonical_skill` | 规模化页面可行性与反门页门禁 | `canonical_skill_only` |
| `source:pua` | `pua.zip` | `paihang-evidence-driven-recovery` | `fused_into_canonical_skill` | 多语言高投入排障、复盘与停止条件 | `canonical_skill_only` |
| `source:redesign-skill` | `redesign-skill.zip` | `redesign-existing-projects` | `covered_by_existing_canonical_skill` | 存量项目设计诊断与增量升级 | `canonical_skill_only` |
| `source:reflection` | `reflection.zip` | `skill-optimizer-loop` | `covered_by_existing_canonical_skill` | 用户纠正/失败后的单项改进提案 | `canonical_skill_only` |
| `source:send-to-figma` | `send-to-figma.zip` | `paihang-figma-handoff-adapter` | `explicit_only_adapter` | 将获授权页面交给 Figma | `explicit_only_no_login_upload_download_publish` |
| `source:seo-audit` | `seo-audit.zip` | `search-content-optimizer` | `fused_into_canonical_skill` | 技术 SEO 与可执行改进 | `canonical_skill_only` |
| `source:skill-creator` | `skill-creator.zip` | `skill-forge` | `covered_by_existing_canonical_skill` | Skill 创建、优化与评测 | `canonical_skill_only` |
| `source:skill-vetter` | `skill-vetter.zip` | `skill-governance` | `covered_by_existing_canonical_skill` | 导入前安全/质量检查 | `canonical_skill_only` |
| `source:slack-gif-creator` | `slack-gif-creator.zip` | `paihang-video-postproduction-workbench` | `fused_into_canonical_skill` | GIF 规格、时长和清晰度 QA | `canonical_skill_only` |
| `source:sleek-design-mobile-apps` | `sleek-design-mobile-apps.zip` | `paihang-mobile-design-provider-adapter` | `explicit_only_adapter` | 移动端设计服务的最小权限接入 | `explicit_only_no_login_upload_download_publish` |
| `source:social-content` | `social-content.zip` | `content-strategy-master` | `fused_into_canonical_skill` | 社媒内容、复用与节奏 | `canonical_skill_only` |
| `source:soft-skill` | `soft-skill.zip` | `high-end-visual-design` | `covered_by_existing_canonical_skill` | 高端视觉系统与性能边界 | `canonical_skill_only` |
| `source:stitch-design` | `stitch-design.zip` | `stitch-design-taste` | `explicit_only_adapter` | Stitch 设计工作流与设计系统 | `explicit_only_no_login_upload_download_publish` |
| `source:storyboard-creation` | `storyboard-creation.zip` | `ai-video-generation` | `fused_into_canonical_skill` | 场景、角色、分镜与镜头校验 | `canonical_skill_only` |
| `source:taste-skill` | `taste-skill.zip` | `taste-design-frontend` | `covered_by_existing_canonical_skill` | 前端设计品味与工程约束 | `canonical_skill_only` |
| `source:theme-factory` | `theme-factory.zip` | `brand-visual-asset-system` | `covered_by_existing_canonical_skill` | 跨载体主题与视觉 token | `canonical_skill_only` |
| `source:ui-ux-pro-max` | `ui-ux-pro-max.zip` | `ui-ux-pro-max` | `covered_by_existing_canonical_skill` | Web/移动端 UI/UX 参考矩阵 | `canonical_skill_only` |
| `source:ux-designer` | `ux-designer.zip` | `ui-ux-pro-max` | `covered_by_existing_canonical_skill` | 用户路径、可用性与交互设计 | `canonical_skill_only` |
| `source:vectcut` | `vectcut.zip` | `paihang-video-postproduction-workbench` | `explicit_only_adapter` | CapCut/VectCut 本地草稿工作流 | `explicit_only_no_login_upload_download_publish` |
| `source:video-directing` | `video-directing.zip` | `ai-video-generation` | `fused_into_canonical_skill` | 导演意图、调度、镜头语言 | `canonical_skill_only` |
| `source:video-editing` | `video-editing.zip` | `paihang-video-postproduction-workbench` | `fused_into_canonical_skill` | 真实素材剪辑、EDL 与交付 | `canonical_skill_only` |
| `source:video-expert-analyzer` | `video-expert-analyzer.zip` | `paihang-video-postproduction-workbench` | `fused_into_canonical_skill` | 视频质检、片段筛选和评分 | `canonical_skill_only` |
| `source:video-processing-editing` | `video-processing-editing.zip` | `paihang-video-postproduction-workbench` | `fused_into_canonical_skill` | 技术处理、字幕、转场与导出 | `canonical_skill_only` |
| `source:web-design-guidelines` | `web-design-guidelines.zip` | `web-design-guidelines` | `covered_by_existing_canonical_skill` | Web 界面规范检查 | `canonical_skill_only` |
| `source:yt-dlp-downloader` | `yt-dlp-downloader.zip` | `paihang-web-media-acquisition-adapter` | `explicit_only_adapter` | 已获权 URL 的本地媒体获取 | `explicit_only_no_login_upload_download_publish` |

Use an alias only when it is deliberately named, for example `source:copywriting`. Resolve it to the canonical Skill and then apply that Skill's ordinary owner, intent, and safety gates. Direct names without `source:` retain their normal meaning.

<!-- <UserName>_META created_at=2026-08-09T00:00+08:00 updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=canonical-portable source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->

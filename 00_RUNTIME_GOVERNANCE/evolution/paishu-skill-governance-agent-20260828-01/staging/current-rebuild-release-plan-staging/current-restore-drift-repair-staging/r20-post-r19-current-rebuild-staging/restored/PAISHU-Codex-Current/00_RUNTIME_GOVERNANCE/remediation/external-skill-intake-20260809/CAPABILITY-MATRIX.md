# 2026-08-09 来源包全量能力归宿矩阵

范围：全部 88 个来源 ZIP。`融合` 表示以目标 Skill 的既有职责承接并补入该来源的独特方法；`新建` 表示建立一个独立、可触发的 PAISHU Skill；`显式适配器` 表示能力已安装，但任何登录、网络、发布、下载、上传或本地工具执行仍须由用户明确请求触发。

来源快照：`SOURCE-MANIFEST.tsv` SHA-256 `35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88`。所有来源原文、模板、脚本和附件继续保留在 `source-zips/` 与 `expanded/`，本表只定义运行时能力的 PAISHU 归宿。

| # | 来源 ZIP | 运行时归宿 | 形态 | 吸收范围 |
|---:|---|---|---|---|
| 1 | agent-browser | browser-testing-with-devtools | 融合 | 浏览器 QA、状态验证、证据截图 |
| 2 | ai-storyboard | ai-video-generation | 融合 | 分镜、镜头意图、视频提示词 |
| 3 | ant-design | paishu-ant-design-workbench | 新建 | Ant Design 组件、token、迁移与可访问性 |
| 4 | app-store-screenshots | paishu-app-store-listing-workbench | 新建 | iOS/Android 商店截图规格与叙事排序 |
| 5 | architecture-diagram-generator | design-contract-workbench | 融合 | 架构图阅读者、边界、图例与交付约束 |
| 6 | audit-and-fix | paishu-website-audit-workbench | 新建 | 审计、修复计划、复核闭环 |
| 7 | audit-website | paishu-website-audit-workbench | 新建 | SEO、性能、安全与内容审计分层 |
| 8 | baoyu-article-illustrator | gpt-image-2-knowledge-visualizer | 融合 | 文章插图位置与视觉语法 |
| 9 | baoyu-cover-image | paishu-social-card-skill | 融合 | 封面五维决策 |
| 10 | baoyu-image-cards | paishu-social-card-skill | 融合 | 社交信息卡拆分与版式 |
| 11 | baoyu-infographic | gpt-image-2-knowledge-visualizer | 融合 | 信息图与图表选择 |
| 12 | baoyu-post-to-wechat | paishu-wechat-draft-publishing-adapter | 显式适配器 | 公众号文章/图文转草稿 |
| 13 | brainstorming | idea-refine | 融合 | 目标、约束、备选方案先行 |
| 14 | brand-guidelines | brand-visual-asset-system | 融合 | 品牌 token 与成品检查 |
| 15 | brutalist-skill | industrial-brutalist-ui | 融合 | 工业粗野视觉语言 |
| 16 | chart-visualization | paishu-chart-visualization-workbench | 新建 | 图表语法、数据检查、可编辑交付 |
| 17 | clone-website | frontend-pixel-replication | 融合 | 合法页面复刻、结构拆解与原创边界 |
| 18 | colleague-skill | paishu-knowledge-pipeline | 融合 | 经同意的人物/协作知识蒸馏 |
| 19 | content-strategy | content-strategy-master | 融合 | 内容支柱、选题与日历 |
| 20 | copy-editing | ad-copywriter | 融合 | 既有文案诊断与精修 |
| 21 | copywriting | ad-copywriter | 融合 | 营销页面文案与转化结构 |
| 22 | critique | design-review-pro | 融合 | UX 评审、反模式与可执行建议 |
| 23 | daily-ai-news | group-daily-newspaper | 融合 | 可核验 AI 新闻选题与编排 |
| 24 | douyin-creator | paishu-short-video-content-workbench | 新建 | 抖音选题、竞品、脚本与封面 brief |
| 25 | drama-analyzer | ai-video-generation | 融合 | 情节点、戏剧功能与镜头节奏 |
| 26 | ecom-amazon-baby-care-pdp-renderer | gpt-image-2-ecommerce-visual-studio | 融合 | Amazon 母婴商品图组 |
| 27 | ecom-jd-consumer-electronics-selling-point-renderer | gpt-image-2-ecommerce-visual-studio | 融合 | 京东消费电子卖点图组 |
| 28 | ecom-taobao-tmall-haircare-hero-renderer | gpt-image-2-ecommerce-visual-studio | 融合 | 淘宝天猫护发主图 |
| 29 | ecom-taobao-tmall-skincare-hero-renderer | gpt-image-2-ecommerce-visual-studio | 融合 | 淘宝天猫护肤主图 |
| 30 | ecom-xiaohongshu-shop-cosmetics-hero-renderer | gpt-image-2-ecommerce-visual-studio | 融合 | 小红书彩妆店铺图组 |
| 31 | ecom-xiaohongshu-shop-pet-care-campaign-renderer | gpt-image-2-ecommerce-visual-studio | 融合 | 小红书宠物护理活动图组 |
| 32 | executing-plans | superpowers-executing-plans | 融合 | 有检查点的计划执行 |
| 33 | extract-design-system | design-contract-workbench | 融合 | 公共页面设计 token 提取 |
| 34 | feishu-cli-toolkit | paishu-feishu-workbench | 显式适配器 | 飞书文档/消息/协作的最小权限调用 |
| 35 | ffmpeg | paishu-video-postproduction-workbench | 融合 | 本地转码、切分、压缩与技术检查 |
| 36 | find-skills | agent-skill-catalog-intake | 融合 | 能力发现、审查与采纳建议 |
| 37 | frontend-design | frontend-design-pro | 融合 | 前端界面设计与实现 |
| 38 | good-mp-post | paishu-wechat-draft-publishing-adapter | 显式适配器 | 公众号内容整理、排版与草稿 |
| 39 | gstack | browser-testing-with-devtools | 融合 | 部署后验证、截图证据与问题复现 |
| 40 | humanizer | human-voice-polisher | 融合 | 英文自然表达与可读性修订 |
| 41 | humanizer-zh | human-voice-polisher | 融合 | 中文自然表达与可读性修订 |
| 42 | image2-ecommerce-detail-pages | gpt-image-2-ecommerce-visual-studio | 融合 | GPT-Image-2 电商详情页叙事 |
| 43 | impeccable | frontend-design-pro | 融合 | 视觉层级、状态与响应式质量 |
| 44 | interaction-design | paishu-motion-visual-system | 融合 | 微交互、反馈与加载状态 |
| 45 | jackyshen-gen-short-video-script | paishu-short-video-content-workbench | 新建 | 多平台短视频脚本 |
| 46 | jianying-editor | paishu-video-postproduction-workbench | 显式适配器 | 本地剪映项目工作流 |
| 47 | landing-page-design | frontend-design-pro | 融合 | 落地页信息层级与 CTA |
| 48 | make-interfaces-feel-better | frontend-ui-engineering | 融合 | 细节、动效、排版与光学对齐 |
| 49 | marketing-ideas | operations-growth-commander | 融合 | 增长假设与渠道创意 |
| 50 | marketing-psychology | content-strategy-master | 融合 | 合规的行为洞察与说服框架 |
| 51 | mcp-builder | mcp-server-builder | 融合 | MCP 服务边界与工具设计 |
| 52 | minimalist-skill | minimalist-ui | 融合 | 编辑型极简 UI 规范 |
| 53 | motion-designer | paishu-motion-visual-system | 融合 | 动效原则、节奏与交接 |
| 54 | output-skill | paishu-engineering-delivery-system | 融合 | 完整交付检查与中断续交 |
| 55 | page-prd-writer | paishu-product-page-prd-workbench | 新建 | 基于真实页面的精简 PRD |
| 56 | pm-competitive-compare | user-insight-commander | 融合 | 竞品对比与策略取舍 |
| 57 | pm-design-review | design-review-pro | 融合 | 产品视角的流程/状态评审 |
| 58 | pm-feature-teardown | user-insight-commander | 融合 | 单功能、路径与模块拆解 |
| 59 | pm-product-analysis-report | user-insight-commander | 融合 | 全产品分析报告 |
| 60 | polish | human-voice-polisher | 融合 | 文本润色与语气一致性 |
| 61 | pricing-strategy | business-strategy-commander | 融合 | 定价、包装与假设边界 |
| 62 | product-marketing-context | content-strategy-master | 融合 | 产品营销上下文与受众洞察 |
| 63 | product-strategy | business-strategy-commander | 融合 | 产品战略与取舍 |
| 64 | programmatic-seo | search-content-optimizer | 融合 | 规模化页面可行性与反门页门禁 |
| 65 | pua | paishu-evidence-driven-recovery | 新建 | 多语言高投入排障、复盘与停止条件 |
| 66 | redesign-skill | redesign-existing-projects | 融合 | 存量项目设计诊断与增量升级 |
| 67 | reflection | skill-optimizer-loop | 融合 | 用户纠正/失败后的单项改进提案 |
| 68 | send-to-figma | paishu-figma-handoff-adapter | 显式适配器 | 将获授权页面交给 Figma |
| 69 | seo-audit | search-content-optimizer | 融合 | 技术 SEO 与可执行改进 |
| 70 | skill-creator | skill-forge | 融合 | Skill 创建、优化与评测 |
| 71 | skill-vetter | skill-governance | 融合 | 导入前安全/质量检查 |
| 72 | slack-gif-creator | paishu-video-postproduction-workbench | 融合 | GIF 规格、时长和清晰度 QA |
| 73 | sleek-design-mobile-apps | paishu-mobile-design-provider-adapter | 显式适配器 | 移动端设计服务的最小权限接入 |
| 74 | social-content | content-strategy-master | 融合 | 社媒内容、复用与节奏 |
| 75 | soft-skill | high-end-visual-design | 融合 | 高端视觉系统与性能边界 |
| 76 | stitch-design | stitch-design-taste | 显式适配器 | Stitch 设计工作流与设计系统 |
| 77 | storyboard-creation | ai-video-generation | 融合 | 场景、角色、分镜与镜头校验 |
| 78 | taste-skill | taste-design-frontend | 融合 | 前端设计品味与工程约束 |
| 79 | theme-factory | brand-visual-asset-system | 融合 | 跨载体主题与视觉 token |
| 80 | ui-ux-pro-max | ui-ux-pro-max | 融合 | Web/移动端 UI/UX 参考矩阵 |
| 81 | ux-designer | ui-ux-pro-max | 融合 | 用户路径、可用性与交互设计 |
| 82 | vectcut | paishu-video-postproduction-workbench | 显式适配器 | CapCut/VectCut 本地草稿工作流 |
| 83 | video-directing | ai-video-generation | 融合 | 导演意图、调度、镜头语言 |
| 84 | video-editing | paishu-video-postproduction-workbench | 融合 | 真实素材剪辑、EDL 与交付 |
| 85 | video-expert-analyzer | paishu-video-postproduction-workbench | 融合 | 视频质检、片段筛选和评分 |
| 86 | video-processing-editing | paishu-video-postproduction-workbench | 融合 | 技术处理、字幕、转场与导出 |
| 87 | web-design-guidelines | web-design-guidelines | 融合 | Web 界面规范检查 |
| 88 | yt-dlp-downloader | paishu-web-media-acquisition-adapter | 显式适配器 | 已获权 URL 的本地媒体获取 |

## 验收规则

1. 每个 ZIP 只能以本表所列的一个或多个目标进入运行时；来源目录本身不成为活动路由。
2. 新建与适配器目标都使用 `author: paishu`，并只声明 `PAISHU Source Route`。
3. 适配器只能由明确请求触发；它们不得自动登录、上传、发布、下载、安装 CLI，或保存任何凭据到 Portable。
4. `pua` 的 40 余份变体归并为一个安全的、证据优先的恢复工作台；不得保留施压、无限循环、越权或规避用户决定的行为。
5. 全部 88 个来源名以 `source:<source_slug>` 的精确前缀写入 Portable 的 lookup-only 注册表；它们只解析到本表的 canonical Skill，不能形成第二活动路由或新的重复 Skill 目录。
6. `explicit_only_adapter` 条目仍需要另行授权其 provider 动作；注册表或来源别名不登录、不上传、不下载、不发布，也不安装外部工具。

<!-- PAISHU_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=project source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->

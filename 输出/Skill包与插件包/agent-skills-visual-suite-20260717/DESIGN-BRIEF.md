# PAISHU Agent Skills A/B/C 可视化套件设计说明

## 已批准范围

用户已经明确选择 A、B、C 三种方案全部交付：

- A：单屏能力总图，点击卡片展开完整能力、场景、依赖、风险和禁止自动动作。
- B：A3 横向静态海报，适合截图、打印和会议展示，一页覆盖全部 11 个适配器。
- C：交互仪表盘，支持全文搜索以及按厂商、能力域、PAISHU owner 筛选，信息密度最高。
- 统一入口：在一个首页中解释三个版本的使用方式并提供直接入口。

## 事实与治理边界

- 唯一能力事实源：`portable-runtime/.agents/skills/`。
- 机器可读治理源：`00_RUNTIME_GOVERNANCE/manifests/agent-skills-policy.json`。
- 当前态证据：`00_RUNTIME_GOVERNANCE/audits/CURRENT_CHINA_VENDOR_AGENT_SKILLS_REVIEW.md`。
- 展示 11 个顶层厂商适配器，不把厂商平台当成 PAISHU 能力 owner。
- 所有适配器统一标明：`explicit-or-paishu-selected`、`report-only-unless-authorized`、禁止隐式调用。
- 不宣称 CLI、账号、凭证、服务开通或远程能力已经可用。

## 共享视觉系统

- 风格：PAISHU 01 经典咨询。
- 配色：米白纸底、酒红主色、墨金点睛、近黑正文。
- 字体：思源宋体/思源黑体优先，并提供系统中文字体回退。
- 组件：判断型标题、PAISHU owner 层、能力域色签、厂商适配器卡、风险与授权状态。
- 技术：纯 HTML、CSS、原生 JavaScript；每个版本单文件、自包含、离线可用、无外部请求。

## 响应式与可访问性

- 桌面：1440px 及以上展示完整信息结构。
- 平板：900–1200px 自动缩减列数并保持详情可读。
- 手机：390px 单列；筛选控件与详情面板可键盘操作。
- 所有按钮具备可访问名称、明显焦点、最小 44px 触控尺寸。
- 尊重 `prefers-reduced-motion`，不依赖颜色表达唯一含义。
- B 版使用 `@page { size: A3 landscape; }`，打印时隐藏浏览器型辅助元素并保留背景色。

## 验收标准

- 三个版本和统一入口均能直接打开。
- A、B、C 均覆盖 11 个 Agent adapters；名称、owner、能力域和约束一致。
- A 的 11 张卡片均可打开详情并通过 Escape/关闭按钮退出。
- C 的搜索和三类筛选可组合，重置后恢复 11 项，空结果有明确状态。
- B 在 A3 横向打印预览中保持单页、无溢出和无裁切。
- 页面控制台无错误，所有链接和交互在本地 `file://` 或 localhost 环境可用。
- 页脚包含 `PAISHU DESIGN` 与版权声明，无 TODO、占位符、内部批注或远程依赖。


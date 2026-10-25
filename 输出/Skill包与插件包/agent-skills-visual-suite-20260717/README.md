# PAISHU Agent Skills A/B/C 可视化套件

## 打开方式

从 `index.html` 开始，或直接打开任一版本：

- `01-agent-skills-overview.html`：A，单屏能力总图与点击详情。
- `02-agent-skills-poster.html`：B，A3 横向静态海报。
- `03-agent-skills-dashboard.html`：C，搜索与组合筛选仪表盘。

四个 HTML 均为自包含离线文件，不需要安装依赖，也不会主动访问网络。

## 推荐使用

| 场景 | 文件 |
|---|---|
| 第一次介绍整个体系 | A 总图 |
| 会议展示、截图、A3 打印 | B 海报 |
| 日常查能力、依赖、风险和禁止动作 | C 仪表盘 |

打印 B 版时，请在浏览器打印设置中选择：

- 纸张：A3；
- 方向：横向；
- 边距：无；
- 背景图形：开启；
- 缩放：默认或适合页面。

## 事实来源

- `portable-runtime/.agents/skills/`
- `00_RUNTIME_GOVERNANCE/manifests/agent-skills-policy.json`
- `00_RUNTIME_GOVERNANCE/audits/CURRENT_CHINA_VENDOR_AGENT_SKILLS_REVIEW.md`

当前口径：11 个顶层厂商适配器由 PAISHU capability owner 管理；它们只在用户明确指定或 PAISHU 完成能力与权限检查后被选择。安装、登录、授权、费用、上传、远程写入、发布和删除不会由普通业务意图自动触发。

PAISHU DESIGN  
Copyright © 2026 by PAISHU. All rights reserved.


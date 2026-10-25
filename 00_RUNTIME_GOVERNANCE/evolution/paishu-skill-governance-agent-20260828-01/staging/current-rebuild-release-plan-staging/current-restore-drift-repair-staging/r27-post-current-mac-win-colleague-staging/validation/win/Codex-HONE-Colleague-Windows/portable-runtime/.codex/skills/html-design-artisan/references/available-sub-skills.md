# Reference - 🎨 可用子技能清单

> 某些托管平台(如 Claude Artifacts 环境)内置了一组"设计子技能",当用户请求匹配时可以加载对应的详细指令。

---

## 一、子技能全量清单

| # | 子技能名 | 触发时机 | 主引擎映射 |
|---|---------|---------|----------|
| 1 | **Animated video** | 用户要 motion design / 产品动画 / 视频 | E03 |
| 2 | **Interactive prototype** | 用户要可点击产品原型 / 有交互的 app | E02 |
| 3 | **Make a deck** | 用户要 slides / 演讲稿 / 路演 | E01 |
| 4 | **Make tweakable** | 用户要设计可调参数,用户 toggle 切换 | E05 |
| 5 | **Wireframe** | 用户要低保真多方案探索 / storyboard | E04 |
| 6 | **Frontend design** | 用户无品牌约束,要强设计方向 | E07 |
| 7 | **Create design system** | 用户要做 UI kit / 设计系统 / tokens | E08 |
| 8 | **Export as PPTX (editable)** | 导出可编辑 PowerPoint | E06 |
| 9 | **Export as PPTX (screenshots)** | 导出截图版 PowerPoint(像素对齐) | E06 |
| 10 | **Save as PDF** | 打印 / PDF 导出 | E06 |
| 11 | **Save as standalone HTML** | 内联成单 HTML 文件,离线可用 | E06 |
| 12 | **Send to Canva** | 导出为 Canva 设计 | E06 |
| 13 | **Handoff to Claude Code** | 开发者交付包 | E06 |

---

## 二、调用协议

### 2.1 当命中触发词时
如果平台提供子技能加载机制:
1. 确认匹配哪个子技能
2. 调用加载(各平台语法不同,典型是 `invoke_skill` 之类)
3. 读取返回的详细指令
4. 结合本 Skill 的对应引擎 + shared 约束执行

### 2.2 当平台不支持子技能机制
本 Skill 的 engines/ 和 shared/ 已经覆盖了所有子技能的核心方法论。直接按对应引擎执行即可,无需外部加载。

---

## 三、与本 Skill 引擎的映射关系

```
子技能 (外部)             本 Skill 引擎 (内部)
───────────────────────────────────────────
Make a deck          ←→   E01 deck-maker
Interactive prototype ←→   E02 interactive-prototype
Animated video       ←→   E03 animated-video
Wireframe            ←→   E04 wireframe-explorer
Make tweakable       ←→   E05 tweakable-design
(各种导出子技能)      ←→   E06 export-pipeline
Frontend design      ←→   E07 frontend-design
Create design system ←→   E08 design-system-creation
```

**完备性**:本 Skill 的 8 引擎覆盖所有子技能场景。即使平台子技能不可用,方法论不缺失。

---

## 四、组合使用

多个子技能能力常组合出现。映射到引擎组合:

| 组合请求 | 对应引擎链 |
|---------|-----------|
| "做一个可调试的 landing" | E07 → E05 |
| "做 deck 并导出 PPTX" | E01 → E06 |
| "设计系统 + 示例页面" | E08 → E02(或 E07) |
| "动画 hero + 导出 standalone HTML" | E07 → E03 → E06 |
| "原型 + 可调试变体 + 给开发" | E02 → E05 → E06(handoff) |

---

**版本**:v1.0 | **作者**:<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.

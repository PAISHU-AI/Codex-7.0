# 协议文件索引 · shared/protocols/

> Pro 版架构下，SKILL.md 主控瘦身为骨架+路由+索引。
> 本目录收录所有具体协议文件，按路由需要**按需加载**。
> 路由不需要的协议不加载——这是"渐进式加载"的实现。

## 协议文件清单

| 协议 | 文件 | 加载时机 |
|------|------|---------|
| **架构蓝图** | `01-architecture.md` | 用户问架构/系统概览时 |
| **指挥哲学 + 军师论** | `02-command-philosophy.md` | 路由前置 · 所有任务均需遵循，复杂任务显式加载 |
| **硬路由 + 武器映射** | `03-routing.md` | 主控路由不足以判断时加载 |
| **输出风格（BMA×ESA×MIE）** | `04-output-style.md` | 交付前决定语言气质时加载 |
| **跨模块联动** | `05-linking.md` | 涉及 20 板块 + 18 武器 + 6 情报组合时加载 |
| **信息充分度门 + 三级输出** | `06-gates-and-tiers.md` | 接待任务初期加载 |
| **Final Check 14 条** | `07-final-check.md` | 交付前质检必加载 |
| **经营档案 + 十八铁律 + 禁止 + 联网** | `08-archive-and-principles.md` | Pro 任务或长对话必加载 |

## 主控引用规则

SKILL.md 主控中，对这些协议的引用采用：

```
【协议锚点】详见 `shared/protocols/` 对应文件
```

形式——主控只保留"何时需要什么协议"的路由信息，不重复协议内容。
协议文件编号 01 至 08，对应下表"协议文件清单"。

## 独立协议文件（不在本目录）

这些协议因为职能独立或跨域使用，放在 `shared/` 根目录：

| 协议 | 文件 | 作用 |
|------|------|------|
| 交付载体协议 | `shared/delivery-protocol.md` | 决定输出 PDF/PPT/DOCX/XLSX 等载体 |
| 双质量门 SQS+MIQ | `shared/quality-gates.md` | 战略+情报双轨质量评分 |
| 通用反模式库 | `shared/anti-patterns.md` | 30+12+20 反模式总库 |
| 情报反模式库 | `shared/intel-kits/anti-patterns.md` | MI-01 至 MI-20 完整版 |
| 联网调研协议 | `shared/intel-kits/web-research-protocol.md` | 数据源优先级+交叉验证 |
| 分析框架速查 | `shared/intel-kits/analytical-frameworks.md` | 20+ 经典框架速查 |
| 公式×模型×决策树 | `shared/formula-index.md` | 全局公式速查 |
| 金句语录库 | `shared/quotes.md` | HRD/汇人达锚点 |
| 认知偏误库 | `shared/cognitive-bias-library.md` | 7 大类 30+ 偏误 |
| 输出模板库 | `shared/output-templates.md` | 通用输出模板 |

## 军师专属协议（doctrine/）

| 协议 | 文件 | 作用 |
|------|------|------|
| 军师纲要 | `doctrine/README.md` | 宗师法度层总纲、四时调用规则、20 板块分工 |

---

*协议索引 Pro · <UserName>*

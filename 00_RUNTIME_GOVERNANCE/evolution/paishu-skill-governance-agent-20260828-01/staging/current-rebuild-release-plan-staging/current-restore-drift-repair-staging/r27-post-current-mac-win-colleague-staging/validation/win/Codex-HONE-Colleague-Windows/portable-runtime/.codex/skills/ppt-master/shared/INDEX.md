# shared/ 模块索引

> **三层架构哲学**:9 个文件不是工具堆,是**三层职责递进**——
> **基础层**管"做什么(逻辑+交付)"
> **美学层**管"怎么看(色字版范)"
> **召唤层**管"哪个气质(主题精修)"
>
> 调用顺序:基础层 → 美学层 → 召唤层。逆向调用必出问题。

---

## L1 · 基础层(逻辑骨架)

> 任何场景必加载,不可绕过

| 文件 | 阶段 | 职责 |
|------|------|------|
| `storytelling-framework.md` | S2 构思 | 金字塔/SCQA/Sparkline 弧线/MECE 法则 |
| `delivery-checklist.md` | S5 交付 | 内容自检 + 设计自检 + 演讲备注 + 兼容性 |

---

## L2 · 美学层(感官语言)

> 范式锁定后按需加载,四件套联动

| 文件 | 维度 | 职责 |
|------|------|------|
| `color-library.md` | 颜色 | 60+ 套配色,按行业×情绪×趋势分类 |
| `typography-system.md` | 字体 | 中英文 10 大调性,Variable Fonts,字号节奏 |
| `slide-design-system.md` | 版式 | 18 版式 + 8pt 网格 + Bento Grid + Hero Type |
| `template-gallery.md` | 范式 | 18 套全球范式(T01-T18),完整设计语言 |

**加载契约**:范式锁定 → 配色绑定 → 字体绑定 → 版式绑定 → 落地。

---

## L3 · 召唤层(气质精修)

> 范式给版式骨架,主题给色板 DNA。两者正交,可单召也可双绑定

| 文件 | 角色 | 职责 |
|------|------|------|
| `theme-library.md` | 主题档案库 | 102 主题人类可读索引,按 mode/tone/调性分类 |
| `theme-library.json` | 单一数据源 | 102 主题机器可读,5 语义 token + gammaThemeId |
| `theme-engine-matrix.md` | 决策树 | 14 引擎 × 102 主题黄金组合矩阵,正反向倒推 |

**加载契约**:用户指定主题 → 锁定 JSON 中对应条目 → 查 matrix 倒推场景引擎 → 联动 L2 美学层落地。

---

## 跨层调用模式

```
模式 G(范式直召):L2(template-gallery) → L2(color/typo/slide) → L1(交付)
模式 I(主题直召):L3(theme-library) → L3(matrix 倒推引擎) → L2 联动 → L1(交付)
默认五阶段:L1(storytelling) → 引擎层(engines/) → L2(美学四件套) → L1(交付)
```

**铁律**:不要跨层逆向。L1 不依赖 L2,L2 不依赖 L3。倒过来则全 skill 路由崩塌。

---

## scripts/ 工程基础设施

> 不在 shared/ 中,但与之共生。质量保障层

| 脚本 | 用途 |
|------|------|
| `audit_skill.py` | 三级防御链自审(结构/内容/集成),交付前必跑 |
| `validate_theme.py` | 主题数据专用验证器,增删主题后必跑 |
| `package_skill.py` | 自动打包 .skill,内置自审 + 版本提取 |

---

**版本**:v1.0 · 三层分层声明首发 | **作者**:<UserName>
**Copyright © 2026 by <UserName>. All rights reserved.**

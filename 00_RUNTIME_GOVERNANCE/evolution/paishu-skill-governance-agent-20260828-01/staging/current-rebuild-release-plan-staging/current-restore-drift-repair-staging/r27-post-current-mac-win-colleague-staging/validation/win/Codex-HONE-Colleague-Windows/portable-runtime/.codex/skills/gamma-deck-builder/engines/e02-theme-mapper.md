# E02 · Theme Mapper · 102 主题映射器

> **本引擎定位**:把 ppt-master 的 102 主题(私有命名体系)+ 18 套范式(T01-T18),映射到 Gamma 的官方 `themeId` 体系。映射失败时,优雅降级为文字风格描述。
> **加载时机**:E01 输出 BriefManifest 后,如果 `theme_ref` 字段有值,载入 E02。

---

## 一、引擎使命

ppt-master 与 Gamma 是两个**独立的视觉宇宙**:
- ppt-master 用 102 个气质化主题名(Aurora / Aurum / Editoria / 麦肯锡风 / 红杉风...)
- Gamma 用自己的 themeId 池(从 `get_themes` 拉取,如 Chisel / Linear / Sequoia / Modern Professional...)

**E02 做三件事**:
1. **查表**:从 `shared/theme-mapping-table.md` 找直接对应
2. **联网兜底**:查不到 → 调 `Gamma:get_themes` 列出工作区主题,语义最近邻匹配
3. **文字降级**:仍无对应 → 把主题"DNA"(色板/气质/版式偏好)翻译为 `additionalInstructions` 文字描述

> **核心信念**:主题映射不是数据库查询,是文化翻译。映射失败不是 bug,是契机——文字描述能把"红杉风"翻译给 Gamma 听懂。

---

## 二、映射决策树

```text
BriefManifest.theme_ref.ppt_master_theme = "X"

├─ 查 shared/theme-mapping-table.md
│   ├─ 命中 直接映射 → ThemeBinding.themeId = <Gamma_id>
│   │                  ThemeBinding.confidence = "exact"
│   │
│   └─ 未命中 → 进联网兜底
│
├─ 联网兜底: 调 Gamma:get_themes
│   ├─ 用户工作区有自定义主题 + 语义匹配 → ThemeBinding.themeId = <自定义_id>
│   │                                     ThemeBinding.confidence = "semantic-match"
│   │
│   ├─ Gamma 标准库有近邻 → ThemeBinding.themeId = <标准_id>
│   │                       ThemeBinding.confidence = "near-neighbor"
│   │
│   └─ 都没有 → 进文字降级
│
└─ 文字降级:
    ThemeBinding.themeId = null
    ThemeBinding.additionalInstructions = "<翻译 ppt-master 主题 DNA 为风格描述>"
    ThemeBinding.confidence = "text-only"
```

---

## 三、ppt-master 主题 DNA 解构表

把每个 ppt-master 主题翻译为 Gamma 能理解的语言,需提取**四要素**:

| DNA 维度 | 提取内容 | Gamma 对应字段 |
|---------|---------|----------------|
| **色板** | 主色 + 辅色 + 强调色(HEX) | `additionalInstructions` 中的颜色描述 |
| **气质标签** | 商务 / 极简 / 暗黑 / 活泼 / 学术 / 庄重 | `textOptions.tone` 与 themeId 选择 |
| **版式偏好** | Bento Grid / Hero Type / Dashboard / Editorial | `additionalInstructions` 中的版式描述 |
| **字体特征** | 衬线 / 无衬线 / 等宽 / 中英搭配 | `additionalInstructions` 中的字体描述 |

> ppt-master 的 `theme-library.json` 应已含 `gammaThemeId` 字段(若版本支持),优先读取。
> 不支持时,本 Skill 用本 mapping-table 做兜底。

---

## 四、范式(T01-T18)与主题的协同

ppt-master 范式 = 版式骨架,主题 = 色板 DNA。两者**正交**,均可独立映射:

| 范式 | 推荐 Gamma 主题语言 | additionalInstructions 关键词 |
|------|-------------------|------------------------------|
| T01 麦肯锡风 | "consulting clean" | "blue + white, structured grid, dense charts" |
| T02 Apple 发布会风 | "minimalist hero" | "huge hero text, ample whitespace, single product image" |
| T03 Linear 风 | "modern dark" | "dark gradient, glass morphism, mono accent" |
| T04 Stripe 风 | "purple gradient minimal" | "violet to indigo gradient, isometric illustration" |
| T05 红杉风 | "Sequoia" | "serif headline, conservative, data-forward" |
| T06 NYT 风 | "editorial serif" | "editorial typography, grid layout, b/w + accent red" |
| T07 飞书风 | "lark productive" | "blue + green tokens, card-based, friendly" |
| T08 阿里政务风 | "government formal" | "red + gold, formal serif, ceremonial framing" |
| T09 TED 风 | "speech focus" | "single bold idea per slide, large type, dark background" |
| T10 小红书风 | "lifestyle pastel" | "pastel + handwritten + emoji-friendly" |
| T11 Bento Grid | "modular grid" | "bento boxes, varied size cells, color-coded modules" |
| T12 玻璃质感 | "glass morphism" | "frosted glass, translucent layers, soft shadow" |
| T13 暗色模式 | "dark mode" | "near-black background, neon accent, high contrast" |
| T14 Hero Type | "typography hero" | "oversize display type, minimal supporting elements" |
| T15 Editoria | "magazine spread" | "two-column editorial, drop cap, pull quote" |
| T16 Aurora | "aurora gradient" | "purple-blue-pink aurora gradient, ethereal mood" |
| T17 Aurum | "luxury gold" | "matte black + gold, premium minimalist" |
| T18 Brutalism | "brutalist raw" | "high contrast, raw type, asymmetric, no frills" |

> 完整 102 主题映射详见 [`../shared/theme-mapping-table.md`](../shared/theme-mapping-table.md)。

---

## 五、调用 Gamma:get_themes 的策略

### 5.1 何时调

仅在以下情况调:
- mapping-table 无命中
- 用户明确说"用我工作区的某个主题"
- 用户给了 ppt-master 主题名但要求"挑最像的 Gamma 内置主题"

### 5.2 怎么调

```python
# 伪代码 (实际通过 MCP 调用)
themes = Gamma.get_themes()  # 返回 [{id, name, type, colorKeywords, toneKeywords}, ...]

# 语义最近邻匹配(基于 colorKeywords + toneKeywords)
best_match = max(themes, key=lambda t: similarity(
    ppt_master_theme.dna,  # {color, tone, layout, font}
    {color: t.colorKeywords, tone: t.toneKeywords}
))
```

### 5.3 缓存策略

`get_themes` 在同一会话内**只调一次**,结果缓存到上下文,后续 E02 调用直接复用。

---

## 六、文字降级模板

主题映射全失败时,把 ppt-master 主题翻译为 Gamma 能听懂的文字。模板:

```
"Style: <ppt-master 主题名> aesthetic.
 Color palette: <主色 HEX>, <辅色 HEX>, <强调色 HEX>.
 Typography: <字体特征,如 'serif headline + sans-serif body, English Inter + Chinese 思源'>.
 Layout vibe: <版式特征,如 'bento grid' / 'editorial spread' / 'minimal hero'>.
 Mood: <气质,如 'corporate yet warm' / 'cyberpunk neon' / 'editorial calm'>.
 Avoid: <反向描述,如 'no clip art, no decorative emojis, no rainbow gradients'>."
```

**字符限制**:`additionalInstructions` 1-5000 字符。降级文字控制在 800 字符内,留余量给其他指令。

---

## 七、输出契约(ThemeBinding)

```yaml
themeId: <Gamma_theme_id> | null
confidence: "exact" | "semantic-match" | "near-neighbor" | "text-only"
fallback_instructions: <文字降级内容> | null
source_paradigm: <T01-T18> | null
audit_note: <"映射来源:mapping-table 直查" | "联网 get_themes 匹配" | "文字降级">
```

---

## 八、Final Check (E02 出口)

- [ ] `themeId` 与 `fallback_instructions` 至少有一个非空
- [ ] `confidence` 字段已写明,不允许空
- [ ] 若调了 `get_themes`,结果已缓存
- [ ] 文字降级未超 800 字符
- [ ] `audit_note` 已写明映射路径

---

## 九、反模式

| AP | 触发 | 处置 |
|----|-----|------|
| **AP-03** | themeId 未映射成功也无文字降级 | 阻断,补 fallback_instructions |
| AP-04 | 编造不存在的 Gamma themeId | **AP-TWR-01 P0 阻断**,改走 get_themes 验证 |

---
**版本**:v1.0.1 · 2026-05 修订 | **作者**:<UserName> | **版权**:Copyright © 2026 by <UserName>. All rights reserved.

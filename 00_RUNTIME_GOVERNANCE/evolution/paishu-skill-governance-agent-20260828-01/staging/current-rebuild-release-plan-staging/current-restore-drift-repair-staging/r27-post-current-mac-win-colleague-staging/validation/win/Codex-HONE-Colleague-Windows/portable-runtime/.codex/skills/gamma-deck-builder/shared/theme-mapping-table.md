# Theme Mapping Table · 102 主题 ↔ Gamma themeId 映射表

> **本文件定位**:把 ppt-master 102 主题 + 18 套范式映射到 Gamma 工作区 / 标准库的 themeId。
> **设计哲学**:本表是**契约副本**,真正权威的映射应位于 ppt-master/shared/theme-library.json 的 `gammaThemeId` 字段(若版本支持)。本表是兜底与文字降级模板。

---

## 一、使用规则

```text
查询流程:
1. 先读 ppt-master 同名主题的 theme-library.json,看是否有 gammaThemeId 字段
   ├─ 有 → 直接用
   └─ 无 → 查本表
2. 本表命中 → 用对应 Gamma themeId
3. 本表未命中 → 调 Gamma:get_themes 联网查找
4. 仍无 → 用本表的"文字降级模板"翻译为 additionalInstructions
```

> **重要**:Gamma 标准主题名会随平台更新增减。本表给出的是 2026-05 验证时的对应关系。
> 调用前若不确定,优先 `Gamma:get_themes` 拉取实时主题列表做语义匹配。

---

## 二、18 范式 ↔ Gamma 主题(优先级:Gamma 标准库 > 文字降级)

| ppt-master 范式 | Gamma themeId 候选(语义最近邻) | 文字降级模板 |
|----------------|--------------------------------|------------|
| T01 麦肯锡风 | `Chisel` / `Modern Professional` | "Consulting style: navy + white, structured grid, dense data charts, minimal decoration, executive summary aesthetic" |
| T02 Apple 发布会风 | `Oasis` / `Minimal` | "Apple keynote style: massive hero typography, ample whitespace, single product image per slide, clean white or deep black background" |
| T03 Linear 风 | `Night Sky` / `Modern Dark` | "Linear / dark productivity tool aesthetic: deep gray-black gradient, glass morphism, mono accent colors, subtle grid patterns" |
| T04 Stripe 风 | `Aurora` / `Vibrant` | "Stripe style: violet to indigo gradient, isometric 3D illustration, generous whitespace, modern sans-serif typography" |
| T05 红杉风 | `Sequoia` / `Atlas` | "Sequoia Capital style: serif headline, conservative color palette (deep red + cream + black), data-forward, charts dominant" |
| T06 NYT 风 | `Editorial` / `Manuscript` | "New York Times editorial style: serif typography, two-column grid, drop caps, b/w base + single accent red, magazine spread feel" |
| T07 飞书风 | `Lark` / `Cool` | "Lark / productivity SaaS style: blue + green tokens, card-based layouts, friendly rounded corners, illustrative icons" |
| T08 阿里政务风 | `Government` / `Formal` | "Chinese government formal style: red + gold accents, formal serif Chinese typography, ceremonial framing, symmetric layouts" |
| T09 TED 风 | `Speech` / `Bold` | "TED talk style: single bold idea per slide, oversized typography, dark background, minimal supporting elements" |
| T10 小红书风 | `Pastel` / `Lifestyle` | "Xiaohongshu / lifestyle style: pastel color palette, handwritten accents, emoji-friendly, photo-driven, casual warmth" |
| T11 Bento Grid | `Bento` / `Modular` | "Bento box layout: modular grid with varied cell sizes, color-coded modules, distinct visual zones per concept" |
| T12 玻璃质感 | `Glass` / `Frosted` | "Glass morphism style: frosted glass cards, translucent layers, soft drop shadows, gradient backgrounds" |
| T13 暗色模式 | `Night Sky` / `Midnight` | "Dark mode style: near-black background (#0a0a0a), neon accent colors, high contrast typography, low-light reading optimized" |
| T14 Hero Type | `Hero` / `Display` | "Typography hero style: oversized display type as the main visual, minimal supporting elements, type-driven hierarchy" |
| T15 Editoria | `Editorial` / `Magazine` | "Editorial magazine style: two-column layout, drop caps, pull quotes, generous margins, mixed serif + sans-serif" |
| T16 Aurora | `Aurora` / `Gradient` | "Aurora gradient style: purple-blue-pink ethereal gradient, soft glow effects, dreamy atmosphere" |
| T17 Aurum | `Luxury` / `Premium` | "Luxury gold style: matte black background + gold accents (#D4AF37), premium minimalist typography, generous spacing" |
| T18 Brutalism | `Brutalist` / `Raw` | "Brutalist design: high contrast, raw typography, asymmetric layouts, no decorative elements, bold borders" |

> Gamma themeId 候选的具体名称建议在调用前用 `Gamma:get_themes` 验证。本表给出的是常见命名,实际工作区主题命名可能不同。

---

## 三、102 主题速查(分组示例)

ppt-master 102 主题按气质分组,每组给出代表条目与 Gamma 候选。完整 102 主题列表应同步自 ppt-master/shared/theme-library.md。

### 3.1 商务气质组(~15)

| 主题名 | Gamma 候选 |
|-------|-----------|
| Corporate Navy | `Modern Professional` |
| Boardroom | `Atlas` |
| Wall Street | `Sequoia` |
| Consulting Gray | `Chisel` |
| McKinsey Blue | `Chisel` |
| BCG Green | `Modern Professional` |

### 3.2 科技气质组(~20)

| 主题名 | Gamma 候选 |
|-------|-----------|
| Linear Dark | `Night Sky` |
| Stripe Purple | `Aurora` |
| GitHub Mono | `Modern Dark` |
| Vercel Black | `Midnight` |
| Notion Pastel | `Cool` |
| Figma Multicolor | `Vibrant` |

### 3.3 极简气质组(~15)

| 主题名 | Gamma 候选 |
|-------|-----------|
| Apple White | `Minimal` |
| Muji Cream | `Oasis` |
| Swiss Modern | `Manuscript` |
| Pure Type | `Hero` |

### 3.4 编辑/学术气质组(~12)

| 主题名 | Gamma 候选 |
|-------|-----------|
| NYT Editorial | `Editorial` |
| Academic Beige | `Manuscript` |
| Magazine Spread | `Editorial` |
| Journal Serif | `Atlas` |

### 3.5 庆典/品牌气质组(~10)

| 主题名 | Gamma 候选 |
|-------|-----------|
| Annual Gala | `Luxury` |
| Brand Manifesto | `Hero` |
| Award Ceremony | `Premium` |

### 3.6 政企/正式气质组(~10)

| 主题名 | Gamma 候选 |
|-------|-----------|
| Alibaba Government | `Formal` |
| Ceremonial Red | `Government` |
| Party Building | `Formal` |

### 3.7 文艺/生活气质组(~10)

| 主题名 | Gamma 候选 |
|-------|-----------|
| Xiaohongshu Pastel | `Pastel` |
| Lifestyle Pink | `Lifestyle` |
| Cozy Cream | `Oasis` |

### 3.8 概念/实验气质组(~10)

| 主题名 | Gamma 候选 |
|-------|-----------|
| Cyberpunk Neon | `Night Sky` |
| Brutalism Raw | `Brutalist` |
| Glass Morphism | `Glass` |

> 完整 102 主题映射应由 ppt-master 项目维护。本表为兜底用,仅列出代表条目。

---

## 四、文字降级最佳实践

主题映射全失败时,生成 `additionalInstructions` 文字描述。模板:

```
[Style] <ppt-master 主题名> aesthetic.

[Color palette]
- Primary: <主色 HEX>
- Secondary: <辅色 HEX>
- Accent: <强调色 HEX>
- Background: <背景 HEX>

[Typography]
- Headline: <字体偏好,如 'serif display' or 'geometric sans'>
- Body: <字体偏好>
- Special: <如 'monospace for code/data'>

[Layout vibe]
<版式特征,如 'bento grid with varied cells' / 'editorial two-column' / 'minimal hero with single focal point'>

[Mood]
<气质,如 'corporate yet warm' / 'cyberpunk neon' / 'editorial calm'>

[Avoid]
<反向描述,如 'no clip art, no decorative emojis, no rainbow gradients, no comic-style illustration'>
```

字符控制:整段 ≤ 800 字符,留余量给其他指令。

---

## 五、维护协议

| 触发 | 动作 |
|------|------|
| ppt-master 新增主题 | 同步在本表对应分组追加 |
| Gamma 标准库主题改名 | 用 `Gamma:get_themes` 重新拉取,更新 candidate 列 |
| 用户工作区有自定义主题 | 优先级高于本表标准候选 |
| 映射置信度持续低 | 升级该主题为"必须文字降级"标记 |

---

## 六、反模式

| AP | 触发 | 处置 |
|----|-----|------|
| AP-22 | 编造不存在的 Gamma themeId | **AP-TWR-01 P0**,改走 get_themes 验证 |
| AP-23 | 文字降级超 800 字符,挤占其他 instructions 预算 | 压缩到 800 内 |

---
**版本**:v1.0.1 · 2026-05 修订 | **作者**:<UserName> | **版权**:Copyright © 2026 by <UserName>. All rights reserved.

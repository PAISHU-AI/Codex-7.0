# S01 设计主题库

> 预设主题 = 快捷方式，不是天花板。
> 当内容气质匹配预设时直接用，不匹配时按E05方法论自主构建。
> 本文件提供三套经过实战验证的预设主题CSS + 一套自主构建的配色推导参考。

---

## 🏮 预设一：文人书房

**气质向量**：温度4 / 密度4 / 时间感2 / 权威感3 / 动感2
**适用**：商学院/管理学/哲学/国学/历史/教育/心理/文化

### Google Fonts
```html
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600;700;900&family=Noto+Sans+SC:wght@300;400;500;700&family=Playfair+Display:ital,wght@0,400;0,700;0,900;1,400&family=LXGW+WenKai+TC:wght@400;700&display=swap" rel="stylesheet">
```

### CSS 变量
```css
:root {
  --bg: #f5f0e4;  --bg2: #ede7d9;  --ink: #1c1917;  --body: #44403c;
  --muted: #93876f;  --border: #ddd5c8;
  --accent: #b85c38;  --accent-lt: #e87b4a;
  --secondary: #c9912b;  --secondary-lt: #d4a843;
  --card: #fffdf8;  --navy: #1e3a4f;  --navy-lt: #2d5a7b;
}
```

### 字体
```
标题/金句：'LXGW WenKai TC', 'Noto Serif SC', serif
正文：'Noto Sans SC', sans-serif
标签：'Playfair Display', serif
```

### 暗底亮字
```
Hero: 标题#fff / 副标题rgba白.78 / meta rgba白.52 / 标签#e8c84a / 高亮#f0ce4e
金句: 正文#fff / 标签#e8c84a / 来源rgba白.55
读后感: 正文rgba白.92 / strong#f0d060 / em#f2a265 / 标签#e8c84a
案例头: 标题#fff / 标签#e8c84a
表头: #fff
页脚: 正文rgba白.6 / 品牌#e8c84a
```

### 特有元素
- body::before 纸纹噪声 opacity .035
- Hero::after 大字水印 rgba白.025
- 拆字卡 `.wc` 左侧大字 navy 40px

---

## ⚡ 预设二：科技极简

**气质向量**：温度1 / 密度3 / 时间感5 / 权威感4 / 动感3
**适用**：科技/AI/编程/工程/数据/产品技术

### Google Fonts
```html
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Noto+Sans+SC:wght@300;400;500;700&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
```

### CSS 变量
```css
:root {
  --bg: #0d1117;  --bg2: #161b22;  --ink: #e6edf3;  --body: #c9d1d9;
  --muted: #8b949e;  --border: #30363d;
  --accent: #58a6ff;  --accent-lt: #79c0ff;
  --secondary: #3fb950;  --secondary-lt: #56d364;
  --card: #161b22;  --navy: #0d1117;  --navy-lt: #161b22;
}
```

### 字体
```
标题/代码：'JetBrains Mono', monospace
正文：'Noto Sans SC', sans-serif
标签：'Space Mono', monospace
```

### 暗底亮字（全局暗色，所有文字都需亮色处理）
```
全局: 正文var(--body)#c9d1d9 / 标题var(--ink)#e6edf3
标签: var(--accent)#58a6ff / strong: var(--ink) / em: var(--secondary)#3fb950
金句: 正文#fff / 标签#58a6ff
读后感: 正文rgba白.9 / strong#56d364 / em#79c0ff
```

### 特有元素
- 点阵网格纹理 opacity .03
- 代码块风格的公式框（等宽字体+深底+语法高亮色）
- 无Hero水印字，用`>`引导符代替

---

## 📰 预设三：商务杂志

**气质向量**：温度3 / 密度3 / 时间感4 / 权威感3-4 / 动感4
**适用**：金融/咨询/营销/品牌/商业/投资/经济

### Google Fonts
```html
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;0,900;1,400&family=Noto+Sans+SC:wght@300;400;500;700&family=EB+Garamond:ital,wght@0,400;0,700;1,400&display=swap" rel="stylesheet">
```

### CSS 变量
```css
:root {
  --bg: #ffffff;  --bg2: #f5f5f5;  --ink: #111111;  --body: #333333;
  --muted: #999999;  --border: #e0e0e0;
  --accent: #d32f2f;  --accent-lt: #ef5350;
  --secondary: #c49a2a;  --secondary-lt: #dbb24e;
  --card: #ffffff;  --navy: #1a1a2e;  --navy-lt: #2d2d4e;
}
```

### 字体
```
标题：'Playfair Display', serif
正文：'Noto Sans SC', sans-serif
引用：'EB Garamond', serif
```

### 暗底亮字
```
Hero(深黑): 标题#fff / 副标题rgba白.7 / 标签var(--accent)#d32f2f
金句: 正文#fff / 标签#d32f2f
读后感(深藏青): 正文rgba白.9 / strong#dbb24e / em#ef5350
```

### 特有元素
- 无纹理，纯净高对比
- Hero左对齐，杂志封面排版
- 红色细线分隔符代替 `· · ·`

---

## 🎨 自主构建配色推导参考

当需要自主构建新主题时，以下是经过验证的配色推导规则：

### 背景色推导
```
暖色系浅底 → 饱和度10-15%, 亮度90-95%（如#f5f0e4, #faf6ed, #f8f4ec）
冷色系浅底 → 饱和度5-10%, 亮度92-97%（如#f0f4f8, #eef2f6, #f5f7fa）
暖色系深底 → 饱和度15-25%, 亮度8-15%（如#1a1612, #201812, #2c2520）
冷色系深底 → 饱和度10-20%, 亮度5-12%（如#0d1117, #111827, #1a1a2e）
```

### 强调色推导
```
暖底 → 暖强调色：赤铜(#b85c38) / 琥珀(#c9912b) / 朱砂(#c4443a) / 赭石(#8b6914)
冷底 → 冷强调色：电蓝(#58a6ff) / 荧绿(#3fb950) / 紫光(#bc8cff) / 青(#2dd4bf)
中性底 → 任意单色强调：朱红(#d32f2f) / 金(#c49a2a) / 深蓝(#1976d2)
```

### 对比度检查
```
正文vs背景 → 对比度 ≥ 7:1（WCAG AA标准）
标题vs背景 → 对比度 ≥ 4.5:1
辅助文字vs背景 → 对比度 ≥ 3:1
```

---
**版权**：Copyright © 2026 by <UserName>. All rights reserved.

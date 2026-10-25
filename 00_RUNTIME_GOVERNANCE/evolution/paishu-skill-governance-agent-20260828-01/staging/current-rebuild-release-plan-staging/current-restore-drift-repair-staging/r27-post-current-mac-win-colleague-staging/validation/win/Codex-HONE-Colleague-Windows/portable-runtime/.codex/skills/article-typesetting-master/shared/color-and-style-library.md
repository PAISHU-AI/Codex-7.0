# 配色方案库 + 强调样式系统

> 一篇文章的"衣服" | 颜色决定气质 | 样式决定节奏
> **加载时机**：E03视觉样式引擎需要具体配色代码时按需加载。
> **v3.0新增**：每套配色方案同时提供亮色(light)和暗色(dark)变体 + 品牌色接入协议 + CTA按钮样式

---

## 配色方案库

### 方案1：科技蓝（专业/理性/干货）

```json
{
  "id": "tech-blue",
  "name": "科技蓝",
  "mood": "专业、理性、值得信赖",
  "适用": "科技文、干货教程、行业分析、商业报告",
  "light": {
    "primary": "#1a6baf",
    "primary_light": "#e8f4fd",
    "secondary": "#2c3e50",
    "accent": "#e74c3c",
    "text_main": "#333333",
    "text_secondary": "#666666",
    "background": "#ffffff",
    "quote_bg": "#f0f7ff",
    "quote_border": "#1a6baf",
    "divider": "#e0e0e0"
  },
  "dark": {
    "primary": "#4a9ede",
    "primary_light": "#1a2a3e",
    "secondary": "#8faec0",
    "accent": "#ff6b6b",
    "text_main": "#e0e0e0",
    "text_secondary": "#a0a0a0",
    "background": "#1a1a2e",
    "quote_bg": "#1a2a3e",
    "quote_border": "#4a9ede",
    "divider": "#3a3a4a"
  },
  "html_styles_light": {
    "h2": "color:#1a6baf; font-size:20px; font-weight:bold; border-left:4px solid #1a6baf; padding-left:12px; margin:30px 0 15px;",
    "h3": "color:#2c3e50; font-size:17px; font-weight:bold; margin:25px 0 10px;",
    "bold_accent": "color:#1a6baf; font-weight:bold;",
    "quote_block": "background:#f0f7ff; border-left:4px solid #1a6baf; padding:15px 20px; margin:20px 0; color:#333; font-size:15px; line-height:1.8;",
    "highlight_box": "background:#fff3cd; padding:12px 16px; border-radius:6px; margin:15px 0; font-size:14px;",
    "divider": "border:none; border-top:1px solid #e0e0e0; margin:30px 0;"
  },
  "html_styles_dark": {
    "h2": "color:#4a9ede; font-size:20px; font-weight:bold; border-left:4px solid #4a9ede; padding-left:12px; margin:30px 0 15px;",
    "h3": "color:#8faec0; font-size:17px; font-weight:bold; margin:25px 0 10px;",
    "bold_accent": "color:#4a9ede; font-weight:bold;",
    "quote_block": "background:#1a2a3e; border-left:4px solid #4a9ede; padding:15px 20px; margin:20px 0; color:#e0e0e0; font-size:15px; line-height:1.8;",
    "divider": "border:none; border-top:1px solid #3a3a4a; margin:30px 0;"
  }
}
```

### 方案2：暖橙（温暖/亲切/生活方式）

```json
{
  "id": "warm-orange",
  "name": "暖橙",
  "mood": "温暖、亲切、有人情味",
  "适用": "生活方式、美食、育儿、情感、个人成长",
  "light": {
    "primary": "#e67e22", "primary_light": "#fef5e7", "secondary": "#8b6914",
    "accent": "#e74c3c", "text_main": "#333333", "text_secondary": "#666666",
    "background": "#fffbf5", "quote_bg": "#fef9f0", "quote_border": "#e67e22", "divider": "#f0e0c8"
  },
  "dark": {
    "primary": "#f0a050", "primary_light": "#2e2216", "secondary": "#c0a060",
    "accent": "#ff6b6b", "text_main": "#e0e0e0", "text_secondary": "#a0a0a0",
    "background": "#1e1a16", "quote_bg": "#2e2216", "quote_border": "#f0a050", "divider": "#3a3228"
  }
}
```

### 方案3：极简黑（高端/极简/文艺）

```json
{
  "id": "minimal-black",
  "name": "极简黑",
  "mood": "高端、克制、有品位",
  "适用": "设计、文学、艺术、品牌、高端商业",
  "light": {
    "primary": "#1a1a1a", "primary_light": "#f5f5f5", "secondary": "#666666",
    "accent": "#c0a46b", "text_main": "#1a1a1a", "text_secondary": "#888888",
    "background": "#ffffff", "quote_bg": "#f8f8f8", "quote_border": "#1a1a1a", "divider": "#e8e8e8"
  },
  "dark": {
    "primary": "#e8e8e8", "primary_light": "#2a2a2a", "secondary": "#a0a0a0",
    "accent": "#d4b87a", "text_main": "#e0e0e0", "text_secondary": "#909090",
    "background": "#1a1a1a", "quote_bg": "#2a2a2a", "quote_border": "#e8e8e8", "divider": "#3a3a3a"
  }
}
```

### 方案4：清新绿（自然/健康/环保）

```json
{
  "id": "fresh-green",
  "name": "清新绿",
  "mood": "自然、清新、健康向上",
  "适用": "养生、运动、环保、教育、园艺",
  "light": {
    "primary": "#27ae60", "primary_light": "#eaf7f0", "secondary": "#1a6b3f",
    "accent": "#e67e22", "text_main": "#333333", "text_secondary": "#666666",
    "background": "#fbfff8", "quote_bg": "#f0faf5", "quote_border": "#27ae60", "divider": "#d0e8d0"
  },
  "dark": {
    "primary": "#50d080", "primary_light": "#162e20", "secondary": "#70b090",
    "accent": "#f0a050", "text_main": "#e0e0e0", "text_secondary": "#a0a0a0",
    "background": "#161e1a", "quote_bg": "#162e20", "quote_border": "#50d080", "divider": "#2a3a2e"
  }
}
```

### 方案5：活力紫（创意/年轻/潮流）

```json
{
  "id": "vibrant-purple",
  "name": "活力紫",
  "mood": "创意、前卫、有个性",
  "适用": "设计趋势、潮流文化、创业故事、Z世代内容",
  "light": {
    "primary": "#8e44ad", "primary_light": "#f3e5f9", "secondary": "#6c3483",
    "accent": "#e74c3c", "text_main": "#333333", "text_secondary": "#666666",
    "background": "#fdfaff", "quote_bg": "#f5eef8", "quote_border": "#8e44ad", "divider": "#e0d0e8"
  },
  "dark": {
    "primary": "#b070d0", "primary_light": "#2a1a3e", "secondary": "#9080b0",
    "accent": "#ff6b6b", "text_main": "#e0e0e0", "text_secondary": "#a0a0a0",
    "background": "#1a162e", "quote_bg": "#2a1a3e", "quote_border": "#b070d0", "divider": "#3a2a4a"
  }
}
```

### 方案6：中国红（传统/文化/节庆）

```json
{
  "id": "china-red",
  "name": "中国红",
  "mood": "传统、庄重、喜庆",
  "适用": "传统文化、节日特辑、国潮、茶道、书法",
  "light": {
    "primary": "#c0392b", "primary_light": "#fef5f3", "secondary": "#8b4513",
    "accent": "#d4a017", "text_main": "#333333", "text_secondary": "#666666",
    "background": "#fffaf8", "quote_bg": "#fef5f3", "quote_border": "#c0392b", "divider": "#f0d0c8"
  },
  "dark": {
    "primary": "#e06050", "primary_light": "#2e1a18", "secondary": "#c08060",
    "accent": "#e0c040", "text_main": "#e0e0e0", "text_secondary": "#a0a0a0",
    "background": "#1e1616", "quote_bg": "#2e1a18", "quote_border": "#e06050", "divider": "#3a2828"
  }
}
```

---

## 品牌色接入协议

```text
当用户提供品牌色HEX值时：

输入：用户品牌主色 = #XXXXXX

自动衍生：
├── primary = 用户品牌色
├── primary_light = primary + 白色混合92%（亮色模式引用框背景）
├── secondary = primary饱和度-20% + 明度-15%
├── accent = primary色轮互补色 + 饱和度-30%
├── quote_bg = primary + 白色混合95%
├── quote_border = primary
└── divider = #e0e0e0（亮色）/ #3a3a4a（暗色）

暗色模式衍生：
├── primary_dark = primary亮度+20%
├── background = #1a1a2e
├── text_main = #e0e0e0
└── quote_bg_dark = primary + 黑色混合85%

对比度校验：
├── text_main vs background ≥ 4.5:1（WCAG AA）
├── primary vs background ≥ 3:1（用于标题，大文字）
└── 不达标时自动调整文字色明度
```

---

## 强调样式系统

### HTML版强调元素模板（亮色版）

**金句引用框**：
```html
<section style="background:#f0f7ff; border-left:4px solid #1a6baf; padding:15px 20px; margin:20px 0; line-height:1.8; font-size:15px; color:#333;">
金句内容放这里
</section>
```

**重点高亮框**：
```html
<section style="background:#fff3cd; padding:12px 16px; border-radius:6px; margin:15px 0; font-size:14px; line-height:1.8; color:#856404;">
⚠️ 重点提示内容
</section>
```

**数据卡片框**：
```html
<section style="background:#f8f9fa; border:1px solid #e9ecef; border-radius:8px; padding:20px; margin:20px 0; text-align:center;">
<span style="font-size:36px; font-weight:bold; color:#1a6baf;">86%</span>
<br/>
<span style="font-size:14px; color:#666;">的用户在手机上阅读文章</span>
</section>
```

**步骤序号样式**：
```html
<section style="display:flex; align-items:flex-start; margin:15px 0;">
<span style="background:#1a6baf; color:white; width:28px; height:28px; border-radius:50%; display:inline-flex; align-items:center; justify-content:center; font-size:14px; font-weight:bold; margin-right:12px; flex-shrink:0;">1</span>
<span style="font-size:15px; line-height:1.8; color:#333;">步骤描述内容</span>
</section>
```

**CTA按钮样式（Newsletter专用）**：
```html
<table cellpadding="0" cellspacing="0" style="margin:20px auto;">
<tr><td style="background:#1a6baf; border-radius:6px; padding:12px 28px;">
<a href="URL" style="color:#ffffff; font-size:16px; font-weight:bold; text-decoration:none; display:inline-block;">阅读全文 →</a>
</td></tr>
</table>
```

**分隔线样式**：
```html
<!-- 细线型 -->
<hr style="border:none; border-top:1px solid #e0e0e0; margin:30px 0;"/>
<!-- 渐变消失型 -->
<hr style="border:none; height:1px; background:linear-gradient(to right, transparent, #ccc, transparent); margin:35px 0;"/>
<!-- 符号型 -->
<p style="text-align:center; color:#ccc; margin:30px 0; letter-spacing:8px;">· · ·</p>
<!-- emoji型 -->
<p style="text-align:center; margin:25px 0; font-size:12px;">✦ ✦ ✦</p>
```

---

## 配色选择决策树

```text
文章调性是什么？
│
├─ 专业/理性/干货/商务 → 科技蓝 (tech-blue)
├─ 温暖/亲切/生活 → 暖橙 (warm-orange)
├─ 高端/极简/文艺/学术 → 极简黑 (minimal-black)
├─ 自然/健康/环保 → 清新绿 (fresh-green)
├─ 创意/年轻/潮流 → 活力紫 (vibrant-purple)
├─ 传统/文化/节日 → 中国红 (china-red)
├─ 用户提供了品牌色 → 品牌色接入协议
│
└─ 不确定？→ 默认科技蓝

需要暗色模式？
├─ 是 → 使用同方案的 dark 变体
└─ 否 → 使用 light 变体（默认）
```

---

## 调性×配色×标题风格 速配表

```text
调性          │ 配色方案    │ 标题前缀风格    │ 分隔线风格
──────────────┼────────────┼────────────────┼──────────
专业干货      │ 科技蓝     │ 数字序号型(A)   │ 细线型
商务正式      │ 科技蓝     │ 数字序号型(A)   │ 细线型
温暖生活      │ 暖橙       │ Emoji标记型(B)  │ 符号型
高端文艺      │ 极简黑     │ 纯净型(D)       │ 渐变消失型
学术深度      │ 极简黑     │ 数字序号型(A)   │ 细线型
健康自然      │ 清新绿     │ Emoji标记型(B)  │ 符号型
年轻潮流      │ 活力紫     │ Emoji标记型(B)  │ emoji型
传统文化      │ 中国红     │ 括号标注型(E)   │ 符号型
Newsletter    │ 科技蓝/品牌│ 纯净型(D)       │ 细线型
```

---
**版本**：v3.0 | **作者**：<UserName>

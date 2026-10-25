# AI PULSE 设计系统完整规范

> 本文件是E06视觉设计引擎的详细参考。E06中定义了设计规则，本文件提供完整的CSS变量和实现细节。

---

## CSS变量定义（HTML/React课件用）

```css
:root {
  /* AI PULSE 核心色彩 */
  --pulse-deep-space: #0A1628;
  --pulse-nebula: #1B2838;
  --pulse-orange: #FF6B35;
  --pulse-cyan: #00C9A7;
  --pulse-white: #F0F4F8;
  --pulse-gray: #8899AA;
  --pulse-red: #FF3366;
  --pulse-purple: #7C5CFC;

  /* 渐变 */
  --pulse-gradient: linear-gradient(135deg, #FF6B35, #FF3366);
  --data-gradient: linear-gradient(135deg, #00C9A7, #7C5CFC);
  --space-gradient: linear-gradient(180deg, #0A1628, #1B2838);

  /* 字体 */
  --font-display: 'Noto Sans SC', sans-serif;
  --font-body: 'Noto Sans SC', sans-serif;
  --font-english: 'Outfit', sans-serif;
  --font-code: 'JetBrains Mono', monospace;
  --font-quote: 'LXGW WenKai TC', cursive;

  /* 字号阶梯 */
  --size-hero: 3.2rem;
  --size-h1: 2.4rem;
  --size-h2: 1.8rem;
  --size-h3: 1.3rem;
  --size-body: 1rem;
  --size-small: 0.85rem;
  --size-caption: 0.75rem;

  /* 间距 */
  --space-xs: 4px;
  --space-sm: 8px;
  --space-md: 16px;
  --space-lg: 32px;
  --space-xl: 64px;

  /* 圆角 */
  --radius-sm: 4px;
  --radius-md: 8px;
  --radius-lg: 16px;

  /* 阴影 */
  --shadow-card: 0 4px 24px rgba(10, 22, 40, 0.3);
  --shadow-glow: 0 0 20px rgba(255, 107, 53, 0.15);
}
```

## PPT配色对照表（PowerPoint RGB值）

```text
深空基底    RGB(10, 22, 40)     HEX #0A1628
星云灰      RGB(27, 40, 56)     HEX #1B2838
脉冲橙      RGB(255, 107, 53)   HEX #FF6B35
数据青      RGB(0, 201, 167)    HEX #00C9A7
信号白      RGB(240, 244, 248)  HEX #F0F4F8
微光灰      RGB(136, 153, 170)  HEX #8899AA
警示红      RGB(255, 51, 102)   HEX #FF3366
能量紫      RGB(124, 92, 252)   HEX #7C5CFC
```

## Google Fonts 加载链接

```html
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;700;900&family=Outfit:wght@400;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
```

LXGW WenKai TC（金句用）：
```html
<link href="https://cdn.jsdelivr.net/npm/lxgw-wenkai-tc-webfont@1.0.0/style.css" rel="stylesheet">
```

---
**版权**：Copyright © 2026 by <UserName>. All rights reserved.

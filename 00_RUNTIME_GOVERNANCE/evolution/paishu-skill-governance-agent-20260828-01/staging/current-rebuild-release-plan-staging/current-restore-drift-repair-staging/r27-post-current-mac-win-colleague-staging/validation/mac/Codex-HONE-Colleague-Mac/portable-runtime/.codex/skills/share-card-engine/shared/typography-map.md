# shared · 字体情绪地图 (Typography Emotion Map)

> **Pro 版新增** · 字体选择不是审美偏好,是**情绪锚定**。
> 本模块把字体从"视觉元素"升级为"情绪载体"。

---

## 字体哲学

```
字体是文字的"身体"。
同一句"稀缺的不是时间",
装在宋体里它是一句格言,
装在黑体里它是一句主张,
装在等宽字体里它是一句代码注释,
装在手写体里它是一句日记。

你选的从来不是"字形",是"这句话的说话姿态"。
```

---

## 字体分类学(按情绪向量)

### 1. 衬线 Serif 系 · 分量 / 权威 / 沉思

| 字体名 | 情绪 | 适用 |
|---|---|---|
| Source Han Serif SC(思源宋体) | 当代宋体,庄重且现代 | 通用首选(中文衬线) |
| Noto Serif SC | 同源兼容,开源 | 跨平台稳妥 |
| KingHwa_OldSong | 古意浓,文气重 | 新中式 · 金句 |
| 方正书宋 | 教科书感,严肃 | 知识类、教育 |
| Merriweather(英) | 屏幕阅读优化的衬线 | 单色刊物 |
| Didot / Bodoni(英) | 时尚感衬线,对比极强 | 暗金 · 奢侈品风 |
| Playfair Display(英) | 复古优雅,标题专用 | 暗金 · 品牌表达 |

**情绪信号**:使用衬线 = 读者会觉得"这话有分量,值得认真读"。

---

### 2. 无衬线 Sans-Serif 系 · 现代 / 清晰 / 实用

| 字体名 | 情绪 | 适用 |
|---|---|---|
| Source Han Sans SC(思源黑体) | 中性现代,无表情 | 通用首选(中文无衬线) |
| PingFang SC(苹方) | Apple 生态,细腻柔和 | 小红书 · 日常 |
| Noto Sans SC | 跨平台开源替代 | 字体降级链 |
| Inter(英) | 2020s 最流行屏幕字体 | 极简 · 科技 |
| Helvetica Neue | 瑞士设计经典 | 极简主义 |
| Archivo / Archivo Black | 粗壮有张力 | 粗野主义 |
| Nunito / Quicksand(英) | 圆润亲和 | 糖系 · 儿童 |

**情绪信号**:使用无衬线 = 读者会觉得"这是现在的话,不用反复回味"。

---

### 3. 等宽 Monospace 系 · 技术 / 精确 / 代码感

| 字体名 | 情绪 | 适用 |
|---|---|---|
| JetBrains Mono | 当代等宽字体之王 | 赛博 · AI 话题 |
| Fira Code | 带连字(ligature)的程序员字体 | 技术深度 |
| Courier Prime | 打字机复古感 | 粗野主义(辅助) |
| Source Code Pro | 开源标准等宽 | 降级链 |

**情绪信号**:使用等宽 = "这话有技术含量 / 像终端输出"。

---

### 4. 柔衬线与书法 Soft-Serif & Calligraphy 系 · 温度 / 个人 / 文化

此系包含**两个亚类**,兼容性完全不同,v2.0.1 明确区分:

#### 4A · 柔衬线亚类(可与无衬线搭配)

手写感强但保留衬线结构,可与圆润无衬线(Nunito/Quicksand)安全组合。

| 字体名 | 情绪 | 适用 |
|---|---|---|
| 方正清刻本悦宋 | 手抄感衬线(结构完整) | 糖系 · 新中式辅助 |
| Caveat(英) | 亲切手写(风格化衬线) | 糖系(英文备选) |
| Lora(英) | 温和衬线,带书写感 | 北欧布纹 |

**情绪信号**:柔衬线 = "有人在认真写字,但写得很温柔"。

#### 4B · 纯手写亚类(禁止与现代无衬线搭配)

真正的毛笔体或草书,结构开放,与现代字体对冲严重。

| 字体名 | 情绪 | 适用 |
|---|---|---|
| 楷体 / 方正楷体 | 东方书页感(需调优) | 新中式主字(慎用) |
| 毛笔楷书 / 草书字体 | 强书法感 | 极端新中式,禁止其他场景 |

**情绪信号**:纯手写 = "一个有文化底蕴的人亲手写的,不掺机器味"。

---

## 字体情绪矩阵(按内容类型)

| 内容类型 | 推荐字体类别 | 具体首选 |
|---|---|---|
| 知识 Knowledge | 衬线 | Source Han Serif SC / Merriweather |
| 观点 Opinion | 衬线 或 粗无衬线 | Source Han Serif SC / Archivo |
| 情绪 Emotion | 柔衬线 或 圆润无衬线 | Noto Serif SC / Nunito |
| 方法 Method | 无衬线 | Inter / Source Han Sans SC |
| 故事 Story | 衬线 | Source Han Serif SC |
| 金句 Quote | 衬线(细) | KingHwa_OldSong / Didot |
| 商业分析 Business | 衬线(标题)+ 无衬线(正文) | Merriweather + Inter |
| 产品表达 Product | 无衬线 | Inter / PingFang SC |
| 个人记录 Personal | 柔衬线 或 手写 | Noto Serif SC / Caveat |
| AI/趋势 | 等宽 或 现代无衬线 | JetBrains Mono / Inter |

---

## 字体混搭规则(硬约束)

### 允许的组合

```yaml
组合 A · 双衬线(同家族):
  title: Source Han Serif SC 500
  body:  Source Han Serif SC 400
  # 通过字重区分,不换字体

组合 B · 衬线标题 + 无衬线正文:
  title: Merriweather 600
  body:  Inter 400
  # 用于编辑刊物 / 商业分析

组合 C · 单字体 + 字重差异:
  title: Inter 600
  body:  Inter 400
  mute:  Inter 400
  # 极简主义标准打法

组合 D · 等宽 + 无衬线:
  title: JetBrains Mono 600
  body:  Inter 400
  # 赛博 / 技术话题
```

### 禁止的组合

```yaml
❌ 三种以上不同字体家族
❌ 两种衬线不同家族混用(如 Merriweather + KingHwa_OldSong)
❌ 纯手写(4B 亚类) + 现代无衬线 —— 情绪对冲,仅禁止 4B 与 Inter/Helvetica 等现代字体配
❌ 等宽 + 衬线 —— 时空错乱

# 允许并鼓励的组合(糖系范式)
✓ 柔衬线(4A 亚类)+ 圆润无衬线(Nunito/Quicksand)
  例:方正清刻本悦宋 + Nunito = 糖系默认组合,无情绪冲突
```

---

## 字体降级链(Fallback Chain)

所有字体都必须提供 5 级降级,确保任何宿主都能渲染:

### 中文衬线链
```css
font-family: "KingHwa_OldSong", "Source Han Serif SC", "Noto Serif SC", 
             "STSong", "SimSun", serif;
```

### 中文无衬线链
```css
font-family: "Source Han Sans SC", "PingFang SC", "Noto Sans SC",
             "Microsoft YaHei", "SimHei", sans-serif;
```

### 英文衬线链
```css
font-family: "Merriweather", "Playfair Display", "Georgia",
             "Times New Roman", serif;
```

### 英文无衬线链
```css
font-family: "Inter", "Helvetica Neue", "Arial", sans-serif;
```

### 等宽链
```css
font-family: "JetBrains Mono", "Fira Code", "Courier Prime",
             "Consolas", "Menlo", monospace;
```

---

## 字重使用原则

```text
只用两个字重(Pro 版铁律):
  - 400 (Regular) 用于正文
  - 500 或 600 用于标题

禁用:
  ❌ 300 (Light) —— 屏幕上可读性差
  ❌ 700 (Bold) —— 大部分中文字体在 700 会显黑糊
  ❌ 900 (Black) —— 除非 Brutalism 故意追求压迫感
```

**原因**:中文字体的字重设计与英文不同。英文字体的 700 依然清晰,中文字体的 700 往往笔画粘连,屏幕上像"糊了一块墨"。Pro 版推荐**中文最多用到 500**,500 已足够标题感。

---

## 字号系统(基于 8pt 网格)

Pro 版采用**模组尺度(Modular Scale)**统一字号:

```yaml
scale_ratio: 1.333   # 4:3 完美四度(Perfect Fourth)

base: 16px
  ↓ ÷1.333
small:   12px   # 署名、辅助
  ↓ ÷1.333
mute:    14px   # 关键词
↑ ×1.333 (from base)
body:    18px   # 正文(小画布)或 24px(大画布)
  ↑ ×1.333
subtitle: 24px
  ↑ ×1.333
title:   32px
  ↑ ×1.333
hero:    42px   # 大字金句专用
```

**画布缩放**:大画布(如 X 卡 1200px 宽)整体 ×1.8。

---

## 字间距(Letter-Spacing)经验值

```yaml
中文标题:      "0.02em ~ 0.05em"    # 增加气韵
中文正文:      "0"                  # 不调整
英文标题(serif):   "-0.02em"        # 衬线标题收紧
英文标题(sans):    "-0.01em"        # 无衬线略收
英文正文:      "0"
全大写 caps:  "0.05em ~ 0.1em"     # 大写必须加字距
署名(带分量):  "0.15em ~ 0.3em"    # 大字距显仪式感
```

---

## 字体自检清单

```text
□ 字体是否匹配内容情绪?(查字体情绪矩阵)
□ 字体组合数量 ≤ 2?
□ 混搭是否在允许组合内?
□ 所有字体都提供降级链?
□ 字重是否只用了 2 档(400 + 500/600)?
□ 中文字体字重 ≤ 500?
□ 全大写文字是否加了 letter-spacing?
```

---

**本模块版本**:v1.0(Pro 起步版)| **作者**:<UserName>
**版权**:Copyright © 2026 by <UserName>. All rights reserved.

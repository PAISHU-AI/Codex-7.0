# shared · 8 种美学流派完整 Token 库 (Aesthetic Schools)

> **Pro 版核心模块** · 供 E09 美学路由器调度、E08 SVG 渲染引擎消费。
> 每个流派都不是"配色方案",是一套完整的**设计语言**——哲学 + 色彩 token + 字体 token + 节奏 token + 母题 token + 反模式。

---

## 设计哲学

```
流派不是装饰选项。它是一种"世界观在视觉上的提前发生"。

当你给一句反常识的判断穿上极简主义的外衣,
你是在暗示读者:这话的分量,来自它的精确,不是来自它的音量。

当你给同一句话穿上 Brutalism 的外衣,
你是在暗示:这话是被用力砸出来的,不讨你喜欢,但不会被你忽略。

每一种流派都有自己的"沉默规则"——
极简主义通过空白沉默,单色刊物通过秩序沉默,
糖系通过柔和沉默,暗金通过克制沉默。
读者接收的不是你说了什么,是你**选择不说什么**。

所以:选流派 = 选一种"不说"的方式。
```

---

## 流派选择总览

| 流派 ID | 中文名 | 英文名 | 情绪向量 | 主色系 | 最强场景 |
|---|---|---|---|---|---|
| AS-01 | 极简主义 | Minimalist | 理性·克制·锋利 | 黑白灰 | 观点/商业洞察 |
| AS-02 | 新中式 | Neo-Oriental | 沉静·东方·有味 | 宣纸+朱砂+墨 | 金句/人生感悟 |
| AS-03 | 单色刊物 | Editorial Mono | 专业·秩序·权威 | 单主色系(1 ramp) | 知识/深度分析 |
| AS-04 | 粗野主义 | Brutalism | 叛逆·直接·粗粝 | 高饱和撞色 | 反常识/年轻观点 |
| AS-05 | 糖系 | Pastel Gummy | 柔软·治愈·亲和 | 低饱和暖色 | 情绪/日常 |
| AS-06 | 暗金 | Noir Gold | 高级·克制·深度 | 墨黑 + 金棕 | 商业洞察/高净值 |
| AS-07 | 北欧布纹 | Nordic Linen | 清淡·透气·中性 | 米白 + 木色 | 方法/记录 |
| AS-08 | 赛博 Y2K | Cyber Y2K | 未来·未确定·张力 | 荧光 + 深色 | 趋势/AI/科技 |

---

## AS-01 · Minimalist 极简主义

### 哲学定位
> "删到只剩判断本身。让字和空白自己说话。"

**渊源**:瑞士国际主义风格(1950s Swiss Design)+ 无印良品简约学。
**适配场景**:观点/商业洞察/金句,面向成熟读者。
**拒绝场景**:情绪类、糖系话题、节日祝福。

### 色彩 Token

```yaml
ink:        "#1A1A1A"    # 主文字 · 近黑(不用纯黑)
accent:     "#1A1A1A"    # 次要文字同色,靠字号区分
mute:       "#999999"    # 署名、辅助信息
bg:         "#FFFFFF"    # 纯白背景(或 #FAFAFA 极淡灰)
line:       "#E5E5E5"    # 分隔线(若有)
hover:      null          # 无
```

### 字体 Token

```yaml
primary:    "Inter, Helvetica Neue, Arial, sans-serif"
secondary:  "Source Han Sans SC, PingFang SC, Noto Sans SC, sans-serif"  # 中文
weight:     
  title:    500
  body:     400
  mute:     400
letter_spacing:
  title:    "-0.01em"
  body:     "0"
  mute:     "0.1em"       # 署名用宽字距增加分量
```

### 节奏 Token

```yaml
canvas:
  ratio:    "3:4 (竖) / 4:5 (方)"
margin:     "16% 画布宽度"    # 大边距
padding_between:
  title_to_divider:  "8% 画布高"
  divider_to_content: "12% 画布高"
  content_to_sign:   "20% 画布高"  # 底部留白多
line_height:
  title:    1.2
  content:  1.5
font_size_ratio:
  title:    "1.0x"
  content:  "0.7x"
  mute:     "0.35x"
```

### 母题 Token(视觉语言)

```yaml
framing:
  external_border:  "none"         # 极简不要外框
  internal_divider: "0.5px 细线"    # 唯一的装饰
shape:
  corner_radius:    0              # 锐角,无圆角
  decorations:      "none"         # 无装饰
composition:
  alignment:        "left-align"   # 左对齐,制造"书页感"
  hierarchy:        "strict"        # 严格层级,一眼分出主次
ornament:
  dot:              "·"            # 仅允许一个小圆点作为节奏点
  number:           "plain"        # 数字不做视觉处理
```

### 反模式(此流派禁用)

- ❌ 渐变、阴影、模糊、光效
- ❌ 超过两种颜色
- ❌ 装饰性插画、表情、emoji
- ❌ 圆角超过 2px
- ❌ 居中对齐(显得不够冷静)

### 典型 SVG 片段

```xml
<svg viewBox="0 0 480 640">
  <rect width="480" height="640" fill="#FFFFFF"/>
  <text x="77" y="180" font-family="Inter, sans-serif" font-size="36" 
        font-weight="500" fill="#1A1A1A" letter-spacing="-0.01em">
    The less you say
  </text>
  <line x1="77" y1="230" x2="120" y2="230" stroke="#E5E5E5" stroke-width="0.5"/>
  <text x="77" y="300" font-size="22" fill="#1A1A1A">
    the more people remember.
  </text>
  <text x="77" y="600" font-size="11" fill="#999999" letter-spacing="0.1em">
    PROMPTY BY <UserName>
  </text>
</svg>
```

---

## AS-02 · Neo-Oriental 新中式

### 哲学定位
> "留白是一种语言——它说出你没说出口的部分。"

**渊源**:宋代书页 + 当代简化东方美学(观夏、方所视觉语言)。
**适配场景**:金句、人生感悟、节气、文化类内容。
**拒绝场景**:商业分析、技术类、Y2K 话题。

### 色彩 Token

```yaml
ink:        "#2B241E"         # 墨黑(不死黑,带温度)
accent:     "#A23B28"         # 朱砂红(中国红,饱和偏低)
mute:       "#8B7D6B"         # 烟褐,辅助文字
bg:         "#F4EFE4"         # 宣纸色(暖米白)
line:       "#C4B8A3"         # 水墨灰
seal:       "#A23B28"         # 印章色 = accent
```

### 字体 Token

```yaml
primary:    "KingHwa_OldSong, Source Han Serif SC, Noto Serif SC, STSong, serif"
secondary:  "楷体 / 方正书宋 / Noto Serif SC"
weight:
  title:    500               # 中等,不过粗(宋体本身有重量)
  body:     400
  mute:     400
letter_spacing:
  title:    "0.05em"           # 宋体适度字距显大气
  body:     "0.02em"
```

### 节奏 Token

```yaml
canvas:
  ratio:    "3:4"
margin:     "14% 画布宽度"
padding_between:
  title_to_divider:  "10% 画布高"
  divider_to_content: "10% 画布高"
  content_to_sign:   "16% 画布高"
line_height:
  title:    1.4                # 宋体需更大行高显气韵
  content:  1.8                # 内容行间距更大
font_size_ratio:
  title:    "1.0x"
  content:  "0.65x"
```

### 母题 Token

```yaml
framing:
  external_border:  "single-line 0.8px"     # 细线外框,像书页框
  internal_divider: "0.8px + 中心小点"       # 分隔线 + 点
shape:
  corner_radius:    0
  decorations:      "seal / vertical-mark"   # 右下角小印章
composition:
  alignment:        "center"                # 居中,呈现"字幅"感
  hierarchy:        "elegant"
ornament:
  dot:              "·"                     # 小中心点
  seal:             "方寸小印(accent 色)"    # 右下角可选
  brushline:        "极短水墨笔触(可选)"
```

### 反模式

- ❌ 无衬线字体(破坏东方感)
- ❌ 鲜艳配色(红色必须降饱和)
- ❌ 几何感过强
- ❌ 英文为主(中文是灵魂)
- ❌ 圆角、渐变

### 典型 SVG 片段

```xml
<svg viewBox="0 0 480 640">
  <rect width="480" height="640" fill="#F4EFE4"/>
  <rect x="32" y="32" width="416" height="576" fill="none" 
        stroke="#2B241E" stroke-width="0.8"/>
  <text x="240" y="180" text-anchor="middle" 
        font-family="KingHwa_OldSong, Source Han Serif SC, serif" 
        font-size="34" font-weight="500" fill="#2B241E" letter-spacing="0.05em">
    稀缺的不是时间
  </text>
  <line x1="180" y1="230" x2="300" y2="230" stroke="#C4B8A3" stroke-width="0.8"/>
  <circle cx="240" cy="230" r="2" fill="#A23B28"/>
  <text x="240" y="320" text-anchor="middle" font-size="22" fill="#2B241E">
    稀缺的是注意力
  </text>
  <rect x="410" y="560" width="30" height="30" fill="#A23B28" opacity="0.85"/>
  <text x="425" y="580" text-anchor="middle" font-size="10" 
        fill="#F4EFE4" font-weight="500">派</text>
</svg>
```

---

## AS-03 · Editorial Mono 单色刊物

### 哲学定位
> "一种颜色,一万种层次。这是新闻编辑室的语言。"

**渊源**:《The New Yorker》、《经济学人》、《单读》封面美学。
**适配场景**:深度观点、商业分析、知识梳理、公众号封面。
**拒绝场景**:情绪类、糖系、反常识激进派。

### 色彩 Token(单主色 + 其层次)

```yaml
# 选一个主色调 HSL 空间 → 产出整套 ramp
# 以深蓝 Editorial 为例(可替换为深绿、酒红、深棕)

primary_hue:       210              # 色相:蓝
primary_saturation: 30              # 低饱和
  
ink:            "hsl(210, 30%, 15%)"    # 深蓝黑 主文字
accent:         "hsl(210, 40%, 35%)"    # 中蓝 标题/关键词
mute:           "hsl(210, 15%, 55%)"    # 灰蓝 辅助
bg:             "hsl(210, 10%, 97%)"    # 近白带蓝调
line:           "hsl(210, 20%, 85%)"    # 分隔线
paper_texture:  "subtle-noise optional"  # 可选微噪点,增加纸感
```

**可替换主色**(按内容情绪):
```yaml
冷静分析 → hue: 210 (深蓝)
商业洞察 → hue: 30  (深棕)
哲学/文学 → hue: 15 (酒红)
自然/生态 → hue: 140 (深绿)
```

### 字体 Token

```yaml
primary:    "Merriweather, Source Han Serif SC, Noto Serif SC, Georgia, serif"
secondary:  "Inter, Noto Sans SC, sans-serif"  # 辅助用无衬线
weight:
  title:    600                                 # 衬线可以粗一点
  body:     400
  mute:     400
letter_spacing:
  title:    "-0.02em"                           # 衬线字标题用紧字距
  body:     "0"
```

### 节奏 Token

```yaml
canvas:
  ratio:    "2.35:1 (公众号封面) / 3:4 (一般)"
margin:     "10% 画布宽度"          # 较小,充满秩序感
padding_between:
  title_to_divider:  "6%"
  divider_to_content: "8%"
  content_to_sign:   "12%"
line_height:
  title:    1.25
  content:  1.6
font_size_ratio:
  title:    "1.0x"
  content:  "0.6x"
  category_label: "0.3x"                         # 顶部小分类标签
```

### 母题 Token

```yaml
framing:
  external_border:  "none / subtle inset"
  internal_divider: "1px 主色 · 或编号线"
  category_label:   "右上角小分类(如 BUSINESS · OPINION · ANALYSIS)"
shape:
  corner_radius:    0
  decorations:      "页码 / 编号 / 上下标"
composition:
  alignment:        "left-align / justified"   # 左对齐或两端对齐
  hierarchy:        "magazine"
ornament:
  issue_number:     "Vol. 01 · 2026"            # 可选期号
  drop_cap:         "首字下沉(可选)"
```

### 反模式

- ❌ 多色混用(破坏单色秩序)
- ❌ 圆角、emoji
- ❌ 居中对齐的正文
- ❌ 无衬线字体做标题(破坏编辑感)

### 典型 SVG 片段

```xml
<svg viewBox="0 0 900 383">
  <rect width="900" height="383" fill="hsl(210, 10%, 97%)"/>
  <text x="60" y="50" font-family="Inter, sans-serif" font-size="10" 
        fill="hsl(210, 40%, 35%)" letter-spacing="0.2em" font-weight="500">
    OPINION · VOL. 01
  </text>
  <line x1="60" y1="70" x2="140" y2="70" stroke="hsl(210, 40%, 35%)" stroke-width="1"/>
  <text x="60" y="170" font-family="Merriweather, serif" font-size="48" 
        font-weight="600" fill="hsl(210, 30%, 15%)" letter-spacing="-0.02em">
    The Real Scarcity
  </text>
  <text x="60" y="240" font-size="24" fill="hsl(210, 30%, 15%)" 
        font-family="Merriweather, serif">
    is not time, but attention.
  </text>
  <text x="60" y="350" font-size="11" fill="hsl(210, 15%, 55%)" 
        letter-spacing="0.15em">
    PROMPTY · BY <UserName>
  </text>
</svg>
```

---

## AS-04 · Brutalism 粗野主义

### 哲学定位
> "反精致是一种更高级的精致。刻意的不完美才真实。"

**渊源**:1960s 建筑 Brutalism + 2020s 网页 Brutalist 复兴。
**适配场景**:反常识、年轻观点、叛逆表达、X 锐利内容。
**拒绝场景**:高净值、品牌正式场合、温和内容。

### 色彩 Token

```yaml
ink:        "#000000"        # 纯黑
accent:     "#FF3300"        # 警示红 / 或 "#FFEE00" 警示黄
mute:       "#666666"
bg:         "#F0F0F0"        # 粗糙灰 或 纯白 #FFFFFF
line:       "#000000"        # 线也是纯黑
shadow:     "4px 4px 0 #000" # 硬阴影,不模糊
```

### 字体 Token

```yaml
primary:    "Archivo Black, Impact, Arial Black, sans-serif"
secondary:  "Courier Prime, Source Code Pro, monospace"
weight:
  title:    900                                # 极粗
  body:     700
letter_spacing:
  title:    "-0.04em"                           # 紧贴
  body:     "0"
  caps:     "0.05em"
text_transform:
  title:    "uppercase"                         # 全大写
```

### 节奏 Token

```yaml
canvas:
  ratio:    "1:1 / 4:5"                         # 方块感
margin:     "8% 画布宽度"                       # 小边距,撑满
padding_between:
  "irregular"                                   # 不规则间距!不对齐!
line_height:
  title:    1.0                                 # 紧贴,没有呼吸
  content:  1.3
font_size_ratio:
  title:    "1.2x"                              # 标题放更大
  content:  "0.6x"
```

### 母题 Token

```yaml
framing:
  external_border:  "3px 或 5px 纯黑粗框"       # 粗野边框
  internal_divider: "粗黑块或错位线"
shape:
  corner_radius:    0                           # 绝对锐角
  decorations:      "硬阴影 · 错位贴纸 · 色块"
composition:
  alignment:        "intentional-misalign"      # 故意不对齐
  hierarchy:        "contrast-extreme"          # 字号极端对比
ornament:
  asterisk:         "★ ✱ ■"                     # 粗黑符号
  sticker:          "歪斜小色块(accent 色)"
```

### 反模式

- ❌ 圆角、阴影模糊、渐变
- ❌ 衬线字体(与粗野对冲)
- ❌ 中性温和色
- ❌ 居中完美对称

### 典型 SVG 片段

```xml
<svg viewBox="0 0 480 600">
  <rect width="480" height="600" fill="#F0F0F0"/>
  <rect x="20" y="20" width="440" height="560" fill="none" 
        stroke="#000000" stroke-width="5"/>
  <rect x="60" y="80" width="360" height="100" fill="#FF3300"/>
  <text x="80" y="150" font-family="Archivo Black, Impact, sans-serif" 
        font-size="46" font-weight="900" fill="#000000" 
        letter-spacing="-0.04em">
    WRONG!
  </text>
  <text x="60" y="280" font-family="Archivo Black, sans-serif" font-size="30" 
        font-weight="900" fill="#000000">
    HARDER = BETTER
  </text>
  <text x="60" y="360" font-size="18" fill="#000000" 
        font-family="Courier Prime, monospace">
    is the lie of our era.
  </text>
  <rect x="320" y="490" width="100" height="50" fill="#000000" 
        transform="rotate(-4 370 515)"/>
  <text x="370" y="520" text-anchor="middle" fill="#FFEE00" font-size="14" 
        font-weight="900" transform="rotate(-4 370 515)"><UserName></text>
</svg>
```

---

## AS-05 · Pastel Gummy 糖系

### 哲学定位
> "柔软的力量。让人想贴近,而不是防备。"

**渊源**:日式生活美学 + 韩系治愈图文。
**适配场景**:情绪共鸣、日常感悟、心情记录、小红书生活博主。
**拒绝场景**:商业、LinkedIn、粗野表达。

### 色彩 Token

```yaml
# 三色糖系组合(可替换主色)
# 示例:奶油橙系

ink:        "#4A3A2F"        # 暖深棕(不用黑,太硬)
accent_1:   "#FFB4A2"        # 奶油橙
accent_2:   "#C8B6FF"        # 雾紫(补色)
mute:       "#A89888"        # 烟褐
bg:         "#FFF5EC"        # 奶油白
line:       "#F0DFD0"        # 淡奶咖
```

**替换色系**:
```yaml
奶茶系: bg "#F7EFE5" / accent "#D4B896" / accent2 "#E5C5A8"
薄荷系: bg "#F0F7F2" / accent "#A8D5BA" / accent2 "#B8D8E8"
雾粉系: bg "#FCF0F0" / accent "#FFB6C1" / accent2 "#E8B4D4"
```

### 字体 Token

```yaml
primary:    "Noto Serif SC, 方正清刻本悦宋, serif"   # 中文用手写感衬线
secondary:  "Nunito, Quicksand, sans-serif"       # 英文用圆润无衬线
weight:
  title:    400                                     # 不要粗,不压迫
  body:     400
letter_spacing:
  title:    "0.03em"
  body:     "0.02em"
```

### 节奏 Token

```yaml
canvas:
  ratio:    "3:4 / 4:5"
margin:     "14% 画布宽度"
padding_between:
  title_to_divider:  "8%"
  divider_to_content: "10%"
  content_to_sign:   "18%"
line_height:
  title:    1.4
  content:  1.7
font_size_ratio:
  title:    "1.0x"
  content:  "0.65x"
```

### 母题 Token

```yaml
framing:
  external_border:  "圆角虚线框 · 或无框"
  internal_divider: "虚线 / 圆点点阵"
shape:
  corner_radius:    12                           # 全面圆角
  decorations:      "圆点 · 波浪线 · 小心形(极度克制使用)"
composition:
  alignment:        "center / left"
  hierarchy:        "soft"
ornament:
  dots:             "·····"                      # 点阵分隔
  wave:             "~~~"                        # 波浪线
  tiny_heart:       "♡(仅 1 个)"
```

### 反模式

- ❌ 纯黑、高饱和红
- ❌ 锐角
- ❌ 过多装饰(糖系也要克制)
- ❌ 过多 emoji(最多 1 个)

### 典型 SVG 片段

```xml
<svg viewBox="0 0 480 640">
  <rect width="480" height="640" fill="#FFF5EC"/>
  <rect x="40" y="40" width="400" height="560" fill="none" 
        stroke="#F0DFD0" stroke-width="1" stroke-dasharray="4,4" rx="12"/>
  <text x="240" y="180" text-anchor="middle" 
        font-family="Noto Serif SC, serif" font-size="30" fill="#4A3A2F"
        letter-spacing="0.03em">
    你不是没动力
  </text>
  <text x="240" y="232" text-anchor="middle" font-size="12" 
        fill="#A89888" letter-spacing="0.2em">· · · · ·</text>
  <text x="240" y="320" text-anchor="middle" font-size="22" 
        fill="#4A3A2F" letter-spacing="0.02em">
    只是没允许自己休息
  </text>
  <text x="240" y="380" text-anchor="middle" fill="#FFB4A2" font-size="14">♡</text>
  <text x="240" y="580" text-anchor="middle" font-size="11" 
        fill="#A89888" letter-spacing="0.15em">prompty by paihang</text>
</svg>
```

---

## AS-06 · Noir Gold 暗金

### 哲学定位
> "高级来自克制——你没说的,比说了的更贵。"

**渊源**:奢侈品广告 + 《纽约客》封底 + 电影海报美学。
**适配场景**:商业洞察、高净值内容、品牌表达、公众号深度文。
**拒绝场景**:日常情绪、糖系、年轻化内容。

### 色彩 Token

```yaml
ink:        "#F5F1E8"        # 米金白 文字
accent:     "#C9A961"        # 暗金
mute:       "#6B6258"        # 烟灰
bg:         "#0D0D0D"        # 近黑(不用纯黑,太硬)
line:       "#3A342A"        # 深棕线
```

### 字体 Token

```yaml
primary:    "Didot, Bodoni, Playfair Display, Source Han Serif SC, serif"
secondary:  "Inter, sans-serif"                      # 英文辅助
weight:
  title:    400                                       # 衬线细字才有高级感
  body:     300
  mute:     400
letter_spacing:
  title:    "0.04em"
  body:     "0.03em"
  mute:     "0.3em"                                   # 署名用极宽字距
text_transform:
  mute:     "uppercase"
```

### 节奏 Token

```yaml
canvas:
  ratio:    "3:4 / 4:5"
margin:     "16%"                                     # 大边距显矜贵
padding_between:
  title_to_divider:  "10%"
  divider_to_content: "12%"
  content_to_sign:   "20%"
line_height:
  title:    1.3
  content:  1.6
```

### 母题 Token

```yaml
framing:
  external_border:  "金色 0.5px 细线"
  internal_divider: "金色中线 + 中心小菱形"
shape:
  corner_radius:    0
  decorations:      "菱形 ◇ · 细线金框 · 中心小圆"
composition:
  alignment:        "center"                          # 居中显庄重
  hierarchy:        "luxurious"
ornament:
  diamond:          "◇"
  gold_line:        "短金色横线"
```

### 反模式

- ❌ 浅色背景(破坏暗金调)
- ❌ 无衬线字体做主标题
- ❌ 粗字重(细字才贵)
- ❌ 多色
- ❌ emoji、网络梗

### 典型 SVG 片段

```xml
<svg viewBox="0 0 480 640">
  <rect width="480" height="640" fill="#0D0D0D"/>
  <rect x="32" y="32" width="416" height="576" fill="none" 
        stroke="#C9A961" stroke-width="0.5"/>
  <text x="240" y="180" text-anchor="middle" 
        font-family="Didot, Playfair Display, serif" 
        font-size="32" font-weight="400" fill="#F5F1E8"
        letter-spacing="0.04em">
    The Real Luxury
  </text>
  <line x1="200" y1="230" x2="280" y2="230" stroke="#C9A961" stroke-width="0.5"/>
  <text x="240" y="245" text-anchor="middle" fill="#C9A961" font-size="10">◇</text>
  <text x="240" y="330" text-anchor="middle" 
        font-family="Didot, serif" font-size="22" font-weight="300" 
        fill="#F5F1E8" letter-spacing="0.03em">
    is spending time on what
  </text>
  <text x="240" y="370" text-anchor="middle" font-size="22" font-weight="300" 
        fill="#F5F1E8" letter-spacing="0.03em">
    doesn't justify itself.
  </text>
  <text x="240" y="590" text-anchor="middle" font-size="10" 
        fill="#6B6258" letter-spacing="0.3em">
    PROMPTY  ·  BY  <UserName>
  </text>
</svg>
```

---

## AS-07 · Nordic Linen 北欧布纹

### 哲学定位
> "清淡不是平庸,是不争。"

**渊源**:北欧设计 + MUJI 文具美学 + Notion 干净页面。
**适配场景**:方法/清单/记录/个人日志/小红书干货。
**拒绝场景**:X 锐利、高净值、商业洞察。

### 色彩 Token

```yaml
ink:        "#3D3935"        # 暖深灰
accent:     "#8B7355"        # 温木色
mute:       "#A89F95"
bg:         "#F7F3EC"        # 亚麻米白
line:       "#E5DFD4"
soft_color_1: "#C8B89E"      # 可选辅助:燕麦色
soft_color_2: "#B0C4B1"      # 可选辅助:薄荷绿(极淡)
```

### 字体 Token

```yaml
primary:    "Spectral, Lora, Source Han Serif SC, serif"  # 温和衬线
secondary:  "Inter, PingFang SC, sans-serif"
weight:
  title:    500
  body:     400
letter_spacing:
  title:    "0.02em"
  body:     "0.01em"
```

### 节奏 Token

```yaml
canvas:
  ratio:    "3:4"
margin:     "12%"
padding_between:
  title_to_divider:  "7%"
  divider_to_content: "9%"
line_height:
  title:    1.35
  content:  1.65
```

### 母题 Token

```yaml
framing:
  external_border:  "none / 极细浅线"
  internal_divider: "浅色线 / 小方块"
shape:
  corner_radius:    4
  decorations:      "极简小方块 · 小圆点 · 无"
composition:
  alignment:        "left-align"
  hierarchy:        "gentle"
ornament:
  square:           "◻"
  bullet:           "—"                               # 短横线
```

---

## AS-08 · Cyber Y2K 赛博

### 哲学定位
> "未来已来,只是分布不均。"

**渊源**:2000s 千禧美学复兴 + AI 时代视觉语言。
**适配场景**:AI 观点、科技趋势、年轻科技人、X 锐利内容。
**拒绝场景**:传统话题、高净值、温和情绪。

### 色彩 Token

```yaml
ink:        "#E0FFE0"        # 荧光绿白
accent_1:   "#00FF88"        # 电子绿
accent_2:   "#FF00AA"        # 电子粉
mute:       "#606060"
bg:         "#0A0A14"        # 深蓝黑(赛博底色)
glow:       "0 0 8px accent"  # 光晕(慎用,SVG 用 filter)
```

### 字体 Token

```yaml
primary:    "JetBrains Mono, Fira Code, Consolas, monospace"    # 等宽/像素感
secondary:  "Source Han Sans SC, sans-serif"
weight:
  title:    600
  body:     400
letter_spacing:
  title:    "0.05em"
  body:     "0.02em"
text_transform:
  title:    "uppercase (英文时)"
```

### 节奏 Token

```yaml
canvas:
  ratio:    "16:9 (X) / 3:4"
margin:     "10%"
line_height:
  title:    1.1
  content:  1.5
```

### 母题 Token

```yaml
framing:
  external_border:  "双层边框(内外)· 或 ASCII 框"
  internal_divider: "像素线 · 数据线"
shape:
  corner_radius:    0
  decorations:      "> < / // \\ · terminal 符号 · 数据编号"
composition:
  alignment:        "left-align · monospace-grid"
  hierarchy:        "terminal"
ornament:
  arrow:            ">>"
  bracket:          "[ ]"
  pixel_block:      "█"
  version_tag:      "v0.1 · build 2026.04"
```

### 典型 SVG 片段

```xml
<svg viewBox="0 0 1200 675">
  <rect width="1200" height="675" fill="#0A0A14"/>
  <text x="120" y="80" font-family="JetBrains Mono, monospace" 
        font-size="14" fill="#606060">
    [ AI.ERA v0.1 · LOADING... ]
  </text>
  <line x1="120" y1="110" x2="300" y2="110" stroke="#00FF88" stroke-width="1"/>
  <text x="120" y="260" font-family="JetBrains Mono, monospace" 
        font-size="56" font-weight="600" fill="#00FF88" letter-spacing="0.05em">
    &gt;&gt; EXECUTION
  </text>
  <text x="120" y="330" font-size="56" font-weight="600" fill="#E0FFE0">
    IS DEVALUING
  </text>
  <text x="120" y="440" font-size="32" fill="#FF00AA" 
        font-family="JetBrains Mono, monospace">
    JUDGEMENT // IS THE NEW GOLD
  </text>
  <text x="120" y="620" font-family="JetBrains Mono, monospace" 
        font-size="11" fill="#606060" letter-spacing="0.2em">
    [ PROMPTY // BY <UserName> // 2026 ]
  </text>
</svg>
```

---

## 流派推荐矩阵(供 E09 调度)

### 按内容类型

| Content_Type | 首选流派 | 备选 1 | 备选 2 |
|---|---|---|---|
| 知识 Knowledge | AS-03 单色刊物 | AS-01 极简 | AS-07 北欧布纹 |
| 观点 Opinion | AS-01 极简 | AS-04 粗野 | AS-03 单色刊物 |
| 情绪 Emotion | AS-05 糖系 | AS-07 北欧布纹 | AS-02 新中式 |
| 方法 Method | AS-07 北欧布纹 | AS-01 极简 | AS-03 单色刊物 |
| 故事 Story | AS-02 新中式 | AS-05 糖系 | AS-03 单色刊物 |
| 金句 Quote | AS-02 新中式 | AS-06 暗金 | AS-01 极简 |
| 商业分析 Business | AS-03 单色刊物 | AS-06 暗金 | AS-01 极简 |
| 产品表达 Product | AS-01 极简 | AS-05 糖系 | AS-07 北欧布纹 |
| 个人记录 Personal | AS-05 糖系 | AS-07 北欧布纹 | AS-02 新中式 |
| 科技趋势 Tech_Trend | AS-08 赛博 | AS-03 单色刊物 | AS-01 极简 |

### 按平台默认美学

| 平台 | 默认流派 | 备选 |
|---|---|---|
| WeChat_Moments | AS-01 极简 / AS-02 新中式 | AS-07 北欧布纹 |
| Xiaohongshu | AS-05 糖系 / AS-07 北欧布纹 | AS-04 粗野(年轻观点) |
| WeChat_Article | AS-03 单色刊物 / AS-06 暗金 | AS-01 极简 |
| X_Twitter | AS-04 粗野 / AS-08 赛博 | AS-01 极简 |
| LinkedIn | AS-06 暗金 / AS-03 单色刊物 | AS-01 极简 |
| General | AS-01 极简 | AS-02 新中式 |

### 按受众

| 受众 | 偏好流派 |
|---|---|
| 普通用户 | AS-01 / AS-05 / AS-07 |
| 创业者 | AS-03 / AS-06 / AS-01 |
| 企业管理者 | AS-03 / AS-06 / AS-01 |
| AI 从业者 | AS-08 / AS-01 / AS-03 |
| 内容创作者 | 全流派(按内容定) |
| 职场人 | AS-01 / AS-05 |
| 学生 | AS-05 / AS-07 / AS-08 |
| 高净值 | AS-06 / AS-03 / AS-02 |

---

## 流派组合禁区(硬约束)

以下组合**禁止出现**:

- ❌ AS-04 粗野 + 高净值受众 → 品牌认知冲突
- ❌ AS-05 糖系 + 商业分析 → 内容与外形对冲
- ❌ AS-06 暗金 + 学生受众 → 画像错位
- ❌ AS-08 赛博 + 新中式话题 → 文化错乱
- ❌ AS-02 新中式 + 英文为主 → 文字根基不符
- ❌ 任何流派 + 多流派混用 → 破坏一致性

---

**本模块版本**:v1.0(Pro 起步版)| **作者**:<UserName>
**版权**:Copyright © 2026 by <UserName>. All rights reserved.

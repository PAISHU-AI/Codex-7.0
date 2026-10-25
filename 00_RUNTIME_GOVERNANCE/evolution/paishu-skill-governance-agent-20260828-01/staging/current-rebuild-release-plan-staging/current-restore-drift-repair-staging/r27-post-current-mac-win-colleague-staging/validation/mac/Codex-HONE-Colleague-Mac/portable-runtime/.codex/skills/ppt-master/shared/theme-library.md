# PPT 主题库 · 102 款 Theme Library

> **定位**:与 `template-gallery.md` (18 范式) 互补的轻量美学单元库。
> 范式给的是完整设计语言(色+字+版+调性),主题给的是**色板 DNA + 气质标签 + 场景适配**。
> 当用户需要"换皮不换骨"——保留范式的版式骨架,只替换色彩气质——本库即作战工具箱。
>
> **数据源**:`shared/theme-library.json`(单一真理源,代码可读)
> **设计来源**:基于 Gamma 公开主题元信息 (colorKeywords + toneKeywords) 的二次设计诠释
> **版权声明**:色板与气质标签为 <UserName> 重构,非 Gamma 官方资产。Gamma 主题名属其原作者。
>
> Copyright © 2026 by <UserName>. All rights reserved.

---

## 调用协议

每个主题暴露 **5 个语义 token**(亮暗模式自适应):

| Token | 角色 | PPT 用途 |
|-------|------|---------|
| `bg` | 页面底色 | 母版背景 |
| `surface` | 抬升表面 | 卡片 / 数据块 / 引用框 |
| `brand` | 品牌主色 | 标题 / 重点数据 / CTA |
| `accent` | 次强调 | 副标 / 标签 / 装饰 |
| `fg` | 前景文字 | 正文 |

**关键**:语义在亮暗主题间稳定——`fg` 永远是与 `bg` 对比最强的那一端。亮色主题里 fg 是最深,暗色主题里 fg 是最亮。**主题切换时无需关心明暗,只用语义 token 即可正确**。

---

## 速查矩阵 · 按模式分

| 模式 | 数量 | 典型代表 | 适配 PPT 场景 |
|------|------|---------|---------------|
| **light** 明亮 | 51 | Ash / Editoria / Consultant / Sage / Pearl | E02 汇报、E03 提案、E07 学术、E04 培训 |
| **dark** 深色 | 44 | Aurum / Stratos / Onyx / Aurora / Slate | E01 路演、E10 数据、E11 演讲、E08 品牌 |
| **colorful** 高彩 | 7 | Spectrum / Coral Glow / Nova / Malibu | E14 庆典、E08 品牌、E04 培训(Z 世代) |

---

## 反向索引 · 按调性找主题

> **PPT 场景调性 → 推荐主题候选**
> 取每个调性下气质最纯粹的 5-8 款,完整列表见 JSON。

### 商务严肃(corporate / formal / professional)
**首推**:Consultant、Slate、Coal、Petrol、Founder、Default Light、Chimney Smoke、Gleam
**适配场景**:E01 路演、E02 汇报、E07 学术、E09 研究、E12 政企

### 极简克制(minimalist / clean / quiet)
**首推**:Ash、Onyx、Howlite、Pearl、Editoria、Vortex、Wireframe、Mercury
**适配场景**:E03 提案、E08 品牌、E11 演讲、E07 学术

### 奢华高级(luxury / elegant / classic)
**首推**:Aurum、Gold Leaf、Cigar、Mocha、Lux、Wine、Velvet Tides、Dune
**适配场景**:E08 品牌(高端)、E14 庆典、E10 数据(IR 路演)

### 活泼创意(playful / fun / creative)
**首推**:Gamma、Bubble Gum、Daydream、Borealis、Cornflower、Peach、Orbit
**适配场景**:E04 培训、E14 庆典、E08 品牌(消费品)

### 未来科技(futuristic / high tech / cosmic)
**首推**:Stratos、Aurora、Nebulae、Electric、Velvet Tides、Indigo、Nova
**适配场景**:E01 路演(AI/SaaS)、E08 品牌(科技)、E11 演讲(技术大会)

### 自然有机(organic / earthy / fresh)
**首推**:Sage、Sprout、Moss & Mist、Pistachio、Plant Shop、Oasis、Commons
**适配场景**:E08 品牌(可持续)、E04 培训(健康)、E09 研究(环境)

### 女性温柔(feminine / soft / dreamy)
**首推**:Atmosphere、Flamingo、Lavender、Twilight、Coral Glow、Linen、Creme
**适配场景**:E08 品牌(美妆/母婴)、E14 庆典(婚礼)、E04 培训(女性向)

### 复古质感(vintage / retro / nostalgic)
**首推**:Clementa、Cornfield、Oasis、Daktilo、Keepsake、Bubble Gum、Oatmeal
**适配场景**:E08 品牌(老字号)、E14 庆典(周年)、E13 案例

### 暗夜霓虹(neon / loud / vibrant)
**首推**:Alien、Atacama、Fluo、Incandescent、Mystique、Sanguine、Bee Happy
**适配场景**:E08 品牌(潮牌)、E14 庆典(夜场)、E11 演讲(脱口秀)

---

## 完整主题清单 · 102 款

> 格式:`name` · `gammaThemeId` · mode · 5 色板 · tones · PPT 适用场景
> Gamma 内部 ID 经 <UserName> 处理为可读 key,JSON 中以 `gammaThemeId` 字段保留原始 ID

### 暗色系 (44 款 · 路演/数据/演讲首选)

| Key | Name | 5 色板 | Tones | PPT 适用 |
|-----|------|--------|-------|---------|
| `alien` | Alien | `#0a0a0a #39ff14 #7fff00 #1a3a0a #ffffff` | playful · futuristic · loud | 极客发布会、黑客松 |
| `atacama` | Atacama | `#0a0a0a #1a1a1a #ff1493 #ff69b4 #ffffff` | playful · loud · futuristic | 潮牌发布、夜场活动 |
| `aurora` | Aurora | `#0a0a3a #3a1a6a #8a2aaa #d839c3 #3a8aff` | professional · futuristic · aesthetic | 科幻新品发布、AI 路演 |
| `aurum` | Aurum | `#0a0a0a #1a1a1a #d4a017 #f0c247 #ffd700` | luxury · elegant · formal | 高定品牌年报、奢侈品发布 |
| `default-dark` | Basic Dark | `#0a0a14 #14142a #3a3aff #7a4aff #ffffff` | professional · minimalist · luxury | 通用商务暗夜底 |
| `blueberry` | Blueberry | `#1a0a3a #4a2aaa #8a3acc #ff48a0 #ffaa44` | playful · futuristic · loud | 创意路演、Z 世代品牌 |
| `blues` | Blues | `#0a1a4a #1a3a8a #3a5acc #6a8aff #ffffff` | luxury · classic · aesthetic | 老钱风演讲、高端论坛 |
| `blue-steel` | Blue Steel | `#0a0a14 #1a2a3a #3a4a6a #6a8aaa #aabbd0` | corporate · futuristic · mature | B2B 科技、制造业汇报 |
| `bonan-hale` | Bonan Hale | `#0a0a0a #1a1a1a #888888 #ffd60a #ffffff` | minimalist · professional | 极客硬核、安全发布会 |
| `borealis` | Borealis | `#0a1a3a #1a4a8a #2a8aaa #3acca0 #7affd0` | playful · futuristic · creative | 沉浸体验、海洋/极地主题 |
| `bubble-gum` | Bubble Gum | `#1a1a1a #2a2a2a #ff9ec0 #ffc4d6 #ffe8f0` | playful · retro · young | Y2K 复古、消费品牌 |
| `canaveral` | Canaveral | `#0a0a0a #1a1a1a #ff7a3a #ffaa70 #ffe8d0` | playful · futuristic · loud | 航天科技路演 |
| `chimney-dust` | Chimney Dust | `#0a0a0a #2a2a2a #5a5a5a #aaaaaa #cccccc` | corporate · formal · minimalist | 严肃年报、制造业 |
| `chocolate` | Chocolate | `#1a0a05 #3a1f10 #a87555 #d8b09a #f5e8d8` | feminine · luxury · classic | 甜品/护肤品牌 |
| `cigar` | Cigar | `#1a0a05 #5a2a1a #a85530 #d89060 #f0d0a8` | luxury · elegant · classic | 绅士俱乐部、威士忌品牌 |
| `dawn` | Dawn | `#1a1a2a #3a3a4a #888899 #ffaa88 #ffd0aa` | minimalist · modern · clean | 温柔严肃过渡、品牌叙事 |
| `electric` | Electric | `#0a0a14 #3a1a5a #aa3a8a #ff6a6a #ffaa78` | professional · futuristic · aesthetic | 科技品牌、SaaS 发布 |
| `fluo` | Fluo | `#0a0a0a #1a1a1a #3a3a3a #c0ff1a #daff44` | playful · futuristic · loud | 潮牌、电竞、运动 |
| `founder` | Founder | `#0a0a14 #1a1a2a #3a3a5a #6a6a8a #aaaab0` | serious · minimalist · professional | VC 路演、创始人发言 |
| `gamma-dark` | Gamma Dark | `#1a0a3a #3a1a5a #aa4a7a #ff8a6a #ffc498` | playful · futuristic · creative | 创意路演 |
| `incandescent` | Incandescent | `#0a0a0a #3a0a3a #aa1a7a #ff4a8a #ffaaaa` | playful · futuristic · loud | 夜场活动、霓虹品牌 |
| `indigo` | Indigo | `#0a0a3a #1a1a5a #3a3aaa #7a5acc #aa8aff` | luxury · futuristic · aesthetic | 玄学/精神品类、高端艺术 |
| `lunaria` | Lunaria | `#0a0a14 #1a1a3a #3a3a8a #8a8acc #c0c0f0` | playful · futuristic · creative | 夜读模式、文创 |
| `lux` | Lux | `#0a1a0a #1a3a1a #3a6a3a #ff9a8a #fec898` | luxury · elegant · feminine | 新中式奢华、东方美学 |
| `marine` | Marine | `#0a1a3a #1a3a6a #3a5a8a #6a8acc #ffffff` | professional · classic · fresh | 航海/制造业、传统行业 |
| `mocha` | Mocha | `#1a0a05 #3a2a1a #8a6a4a #d8b88a #f0e0c8` | luxury · elegant · classic | 精品咖啡、生活方式 |
| `moss-and-mist` | Moss & Mist | `#0a0a0a #1a2a1a #3a5a3a #88a878 #c8d8b8` | luxury · elegant · classic | 可持续品牌、有机/茶饮 |
| `mystique` | Mystique | `#0a0a0a #3a0a3a #8a1a6a #dc3a8a #ff7aaa` | feminine · playful · loud | 小众美妆、夜场 |
| `nebulae` | Nebulae | `#0a0a1a #1a1a4a #3a3aaa #6a4adc #aa78ff` | playful · futuristic · loud | 科幻、天文、AI |
| `nightsky` | Night Sky | `#0a0a14 #1a1a3a #3a3a8a #aaaaff #e0e0ff` | elegant · luxury · futuristic | 星空浪漫、品牌叙事 |
| `onyx` | Onyx | `#0a0a0a #1a1a1a #5a5a5a #cccccc #ffffff` | luxury · minimalist · high tech | 奢华极简、苹果风替代 |
| `orbit` | Orbit | `#0a0a3a #1a3a6a #ffaa3a #88aa3a #ff6a3a` | playful · creative · fun | 儿童科普、教育 |
| `sanguine` | Sanguine | `#0a0a0a #1a0505 #5a0a0a #aa1a1a #dc3a3a` | loud · creative · gothic | 黑暗艺术、独立游戏 |
| `slate` | Slate | `#0a0a0a #3a3a3a #5a5a5a #888888 #ffffff` | corporate · formal · professional | B2B 严肃汇报 |
| `stardust` | Stardust | `#0a0a0a #1a0a05 #aa3a1a #dc5a2a #ff7a4a` | futuristic · modern | 太空叙事、能源行业 |
| `stratos` | Stratos | `#0a0a14 #0a1a3a #1a2a5a #3a3a8a #5a5aaa` | futuristic · loud · tech | 沉浸 keynote、AI 大会 |
| `velvet-tides` | Velvet Tides | `#0a0a14 #1a0a2a #3a1a5a #6a3a8a #aa78cc` | elegant · luxury · futuristic | 夜场艺术、奢华品牌 |
| `verdigris` | Verdigris | `#0a1a1a #1a3a3a #3a6a6a #5aa8a8 #88dccc` | playful · creative · organic | 博物馆、考古、文化 |
| `vortex` | Vortex | `#0a0a0a #1a1a1a #3a3a3a #aaaaaa #ffffff` | luxury · minimalist · futuristic | 未来主义海报、艺术发布 |
| `wine` | Wine | `#0a0a0a #1a0510 #3a0a1a #5a1a3a #8a3a5a` | luxury | 葡萄酒庄、私人会所 |

### 明亮系 (51 款 · 汇报/学术/培训首选)

| Key | Name | 5 色板 | Tones | PPT 适用 |
|-----|------|--------|-------|---------|
| `ash` | Ash | `#ffffff #e8e8e8 #888888 #2a2a2a #000000` | professional · minimalist · formal | 商务咨询首选 |
| `ashrose` | Ashrose | `#f5f0f1 #d4c4ca #b8a4ad #8a7780 #4a3f44` | feminine · elegant · minimalist | 小众美学品牌 |
| `atmosphere` | Atmosphere | `#fdb8a8 #f896b1 #d878b8 #9558a8 #fef0e8` | feminine · playful · aesthetic | 女性向产品落地 |
| `default-light` | Basic Light | `#ffffff #f0f4fa #3a6aff #1a3a8a #0a0a0a` | professional · corporate · tech | 经典商务百搭 |
| `breeze` | Breeze | `#f0f8ff #cce4f5 #88c4ea #3a8acc #1a4a7a` | minimalist · modern · fresh | SaaS 落地、科技产品 |
| `chimney-smoke` | Chimney Smoke | `#ffffff #f5f5f5 #cccccc #888888 #3a3a3a` | corporate · elegant · minimalist | 极简画廊感、艺术品牌 |
| `chisel` | Chisel | `#fafaf5 #e8dec8 #c0a87a #8a6a3a #3a2a1a` | professional · earthy | 建筑/设计公司 |
| `clementa` | Clementa | `#fef5e0 #e8c878 #d88a3a #a85a1a #5a2a0a` | professional · earthy · retro | 秋季营销、咖啡品牌 |
| `coal` | Coal | `#ffffff #cccccc #888888 #3a3a3a #0a0a0a` | corporate · formal · minimalist | 严肃媒体、新闻报告 |
| `commons` | Commons | `#fafafa #e8eee0 #9ab080 #3a6a3a #1a3a1a` | professional · minimalist · tech | 开源/科技、社区项目 |
| `consultant` | Consultant | `#ffffff #e8eef8 #3a6acc #1a3a8a #0a1a4a` | corporate · formal · serious | 麦肯锡气质、咨询报告 |
| `cornflower` | Cornflower | `#ffffff #cce4ff #88b4ff #4a7adc #1a3a8a` | playful · casual · fresh | 清爽通用、教育产品 |
| `creme` | Creme | `#fef8e8 #f0e0c0 #d8b89a #a88a6a #5a3a2a` | feminine · elegant · luxury | 高端美妆、香氛 |
| `daktilo` | Daktilo | `#fef5e8 #f0d8b8 #e8b88a #a86a3a #3a1f0a` | typewriter | 文学/独立出版 |
| `daydream` | Daydream | `#fafaff #e8d8ff #aa8aff #6a4adc #3a1a8a` | playful · creative · high tech | 创作工具、设计软件 |
| `dialogue` | Dialogue | `#ffffff #fef5e8 #ff9a4a #a85a1a #3a1f0a` | professional · writing · simple | 杂志专栏、内容平台 |
| `dune` | Dune | `#fef5e0 #f0d8a8 #d8b070 #a8783a #3a2a1a` | feminine · elegant · luxury · vintage | 奢华生活方式 |
| `editoria` | Editoria | `#fef8f0 #e8e0d0 #aaa099 #5a5550 #1a1a1a` | classy · elegant · minimalist | 刊物级、文化机构 |
| `finesse` | Finesse | `#fef8e8 #e8e0c8 #a8a888 #5a6a3a #2a3a1a` | feminine · elegant · floral | 植物/茶饮品牌 |
| `flamingo` | Flamingo | `#fee8d8 #ffc4b8 #ff9ab0 #ff6a8a #a83a5a` | feminine · playful · creative | 夏日营销、女性向 |
| `flax` | Flax | `#fef5e0 #e8d0a8 #c0a070 #8a6a3a #3a2a1a` | minimalist · earthy · professional | 生活方式品牌、家居 |
| `gamma` | Gamma | `#fff8f0 #ffd0c0 #ff9a8a #aa6aaa #6a3a8a` | playful · creative · aesthetic | 通用活泼、教育平台 |
| `gleam` | Gleam | `#ffffff #e8e8e8 #aaaaaa #5a5a5a #1a1a1a` | corporate · minimalist · tech | 极简科技、SaaS |
| `gold-leaf` | Gold Leaf | `#fef8e8 #f0d890 #d8b04a #a8782a #5a3a0a` | luxury · elegant · minimalist | 婚礼/高定 |
| `howlite` | Howlite | `#ffffff #f0f0f0 #aaaaaa #3a3a3a #0a0a0a` | luxury · minimalist · high tech | 极简画廊、艺术发布 |
| `icebreaker` | Icebreaker | `#f0f8ff #cce0f8 #88a8d8 #3a5a9a #1a2a5a` | professional · casual · fresh | 团队 OKR、协作工具 |
| `keepsake` | Keepsake | `#fef5e8 #e0d8c0 #aac4d8 #5a8aa8 #3a3a3a` | feminine · minimalist · vintage | 回忆相册、个人 IP |
| `kraft` | Kraft | `#fef8e8 #e0d0a8 #a89070 #5a3a1a #1a0a05` | luxury · elegant · classic | 手作/咖啡、独立品牌 |
| `lavender` | Lavender | `#ffffff #f0e8ff #c8b8ff #8a6acc #3a1a8a` | feminine · elegant · minimalist | 女性社区、心理 |
| `leimoon` | Leimoon | `#fef0e8 #ffd8b8 #ffa888 #ff8a78 #a83a4a` | playful · minimalist · fresh | 旅行品牌、夏日 |
| `linen` | Linen | `#fef8e8 #e8d8b8 #c0a888 #8a6a4a #3a2a1a` | feminine · luxury · classic · organic | 生活方式杂志 |
| `mercury` | Mercury | `#e8e8f0 #c8c8d8 #aaaac0 #8888aa #5a5a78` | futuristic · minimalist · stylish | 空灵未来、AI 工具 |
| `oasis` | Oasis | `#fef5e0 #e8d8a8 #aac88a #88a86a #3a4a2a` | retro · vintage · organic | 慢生活、有机食品 |
| `oatmeal` | Oatmeal | `#fef8e8 #e8d8b8 #c0a888 #8a6a4a #3a2a1a` | feminine · luxury · minimalist | 极简慢调、家居 |
| `peach` | Peach | `#fef0e0 #ffd0a8 #ffaa88 #ff8a6a #dc5a3a` | playful · casual · fresh · summer | 夏季/食品 |
| `pearl` | Pearl | `#ffffff #f0f0f0 #cccccc #5a5a5a #0a0a0a` | luxury · elegant · minimalist | 奢侈品页、高端 |
| `petrol` | Petrol | `#fef5e8 #cce0e8 #5a8aa8 #3a5a78 #1a2a3a` | professional · corporate · classic | 传统机构、银行/保险 |
| `piano` | Piano | `#ffffff #f0f0f0 #aaaaaa #3a3a3a #0a0a0a` | luxury · minimalist · classic | 音乐/古典艺术 |
| `pistachio` | Pistachio | `#fafff5 #d0e8c0 #a8c878 #5a8a3a #3a5a1a` | playful · elegant · fresh | 健康食品、植物饮 |
| `plant-shop` | Plant Shop | `#fef8e0 #d0e0a8 #88a868 #5a6a3a #3a3a1a` | playful · feminine · earthy · organic | 植物零售、园艺 |
| `prism` | Prism | `#ffffff #e0e8ff #aa88ff #ff88cc #88e0d8` | playful · futuristic · aesthetic | 创意工作室 |
| `sage` | Sage | `#fef8e8 #e0e8d0 #aacc9a #5a8a5a #3a4a2a` | corporate · professional · minimalist · fresh | 可持续企业、ESG |
| `seafoam` | Seafoam | `#ffffff #d0f0e8 #88d8c8 #3a9a8a #1a4a4a` | playful · casual · fresh | 海洋公益、清洁能源 |
| `serene` | Serene | `#fafaff #d0e0f0 #a0c4e0 #5a8acc #3a5a8a` | minimalist · modern · peaceful | 冥想/瑜伽、心理健康 |
| `shadow` | Shadow | `#ffffff #cccccc #888888 #3a3a3a #0a0a0a` | luxury · minimalist · masculine | 男性奢侈品、汽车 |
| `snowball` | Snowball | `#ffffff #e8f0fa #c0d8ec #88aacc #3a5a8a` | playful · elegant · fresh | 冬季节日、童趣 |
| `sprout` | Sprout | `#fafff0 #d8f0c0 #aae088 #6aa83a #3a6a1a` | organic · minimalist · eco-friendly | 有机食品、可持续 |
| `terracotta` | Terracotta | `#fef5e8 #f0d8c0 #d89a78 #a85a3a #3a1f0a` | feminine · classic · floral | 手工艺品牌 |
| `tranquil` | Tranquil | `#fafcff #d8e8f5 #a0c0e0 #5a8acc #3a5a8a` | corporate · professional · quiet | 医疗/养生 |
| `twilight` | Twilight | `#fef0e8 #e8d8e0 #c8a8c0 #8a6a8a #3a3a5a` | dreamy · calming · ethereal | 故事感品牌、文创 |
| `vanilla` | Vanilla | `#fef8d8 #f0e0a8 #aac888 #5a8a3a #1a3a0a` | professional · playful · classic | 清新出版、内容平台 |
| `wireframe` | Wireframe | `#fafafa #e8e8e8 #cccccc #888888 #3a3a3a` | playful · sketch · draft | 产品原型、设计评审 |
| `zephyr` | Zephyr | `#fafcff #d0e8fc #88c0f0 #3a8acc #1a4a8a` | playful · futuristic · fresh | 旅行/航空 |

### 高彩系 (7 款 · 慎用,高识别度场景专属)

| Key | Name | 5 色板 | Tones | PPT 适用 |
|-----|------|--------|-------|---------|
| `bee-happy` | Bee Happy | `#1a1a1a #ffd60a #ffea4a #fffbe0 #000000` | playful · friendly | 儿童或娱乐、品牌 IP |
| `coral-glow` | Coral Glow | `#ffeae0 #ffb89a #ff8a78 #e85a6a #a83a4a` | playful · creative · stylish | 女性向新消费 |
| `cornfield` | Cornfield | `#fef8d8 #e8c84a #a89a3a #5a6a2a #3a3a1a` | playful · vintage · classic | 田园风、农业品牌 |
| `elysia` | Elysia | `#ffe8f8 #d8c0ff #aaa0ff #88d8e8 #fef0d0` | playful · futuristic · aesthetic | 治愈系产品、Z 世代 |
| `iris` | Iris | `#f5f0fa #e0d0f0 #aa8acc #6a4aaa #3a1a6a` | modern · feminine | 文艺女性、文创 |
| `malibu` | Malibu | `#fef0f8 #ffc0e0 #ff8acc #dc4aaa #8a1a6a` | feminine · loud · creative | 泳装/海滩 |
| `nova` | Nova | `#e8e8ff #c0d8ff #88c0ff #aa88ff #ffffff` | futuristic · modern · creative | 前沿科技、AI 工具 |
| `rush` | Rush | `#ffffff #fee0e0 #ff5a5a #dc3a3a #8a1a1a` | professional · loud · strong | 运动/速递、紧急通知 |
| `spectrum` | Spectrum | `#e8d8ff #ffd8e8 #d0e8ff #d8f0e8 #fff0d8` | playful · futuristic · dreamy | Z 世代品牌、文创 |

---

## 与 18 范式的协同关系

| 范式 (T01-T18) | 推荐主题搭配 | 关系说明 |
|----------------|-------------|---------|
| T01 Apple 极简 | `pearl` `onyx` `howlite` `default-light` | 主题提供色板,范式提供版式骨架 |
| T02 Stripe 渐变 | `nova` `aurora` `prism` `electric` | 主题强化"渐变工程"的色彩 DNA |
| T03 Linear 暗紫 | `aurora` `velvet-tides` `indigo` `nebulae` | 主题深化"暗夜紫 Bento"的配色精度 |
| T04 Vercel 高反差 | `vortex` `onyx` `coal` | 主题给出"黑白对比"的多种诠释 |
| T05 Notion 米色 | `creme` `oatmeal` `linen` `kraft` | 主题扩展"温暖米调"的细分 |
| T06 NYT 衬线 | `editoria` `dialogue` `chisel` | 主题给"报刊衬线"配匹配色板 |
| T07 Vogue 大片 | `aurum` `velvet-tides` `mocha` | 主题强化"杂志大片"的奢华感 |
| T08 麦肯锡 | `consultant` `default-light` `slate` | 主题给"咨询蓝"多个层级 |
| T09 红杉 VC | `default-light` `founder` `slate` | 主题给"VC 极简"的克制色板 |
| T10 Bloomberg | `stratos` `default-dark` `slate` | 主题深化"金融数据暗色" |
| T11 TED 聚焦 | `onyx` `default-dark` `dawn` | 主题给"单点聚焦"的黑底 |
| T12 乔布斯戏剧 | `onyx` `vortex` `pearl` | 主题给"戏剧节奏"的纯色 |
| T13 飞书 青色 | `breeze` `seafoam` `verdigris` | 主题扩展"青色亲和"的细分 |
| T14 阿里 橙黑 | `clementa` `canaveral` `aurum` | 主题给"橙黑庄重"的现代演绎 |
| T15 小红书 奶白 | `gamma` `coral-glow` `peach` `flamingo` | 主题给"奶白马卡龙"的色彩库 |
| T16 Bento 网格 | `default-dark` `aurora` `gleam` | 主题与"模块网格"通用 |
| T17 玻璃质感 | `mercury` `nova` `daydream` | 主题给"半透明叠层"的色彩底 |
| T18 暗色霓虹 | `alien` `fluo` `incandescent` `atacama` | 主题强化"深空荧光赛博"的霓虹精度 |

---

## 调用语法 (S4 设计阶段)

### 用法 1:范式 + 主题双绑定
```
范式:T03 Linear (暗紫 Bento 版式骨架)
主题:aurora (色板:#0a0a3a→#3a8aff,气质:professional·futuristic)
联动:版式 + 主题色板 → 一站式输出
```

### 用法 2:仅主题召唤(沿用默认版式)
```
主题:editoria
推断:light 模式 + classy/elegant 调性 → 自动适配 T05 Notion 或 T06 NYT 版式
```

### 用法 3:14 引擎 → 主题推荐
```
场景:E08 品牌发布 (科技品牌)
主题候选:aurora · electric · stratos · velvet-tides · nova
最佳匹配:由调性细分(科技品牌 → 偏 futuristic) → 推 aurora
```

详见 `theme-engine-matrix.md` (14 引擎 × 主题黄金组合矩阵)。

---

**版本**:v1.0 · 102 主题首发 | **作者**:<UserName>
**Copyright © 2026 by <UserName>. All rights reserved.**

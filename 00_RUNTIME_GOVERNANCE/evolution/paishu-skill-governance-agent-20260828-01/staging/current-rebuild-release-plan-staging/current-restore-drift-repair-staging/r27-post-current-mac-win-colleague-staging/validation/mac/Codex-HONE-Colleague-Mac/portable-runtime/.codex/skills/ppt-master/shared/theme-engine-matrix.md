# 14 引擎 × 102 主题 黄金组合矩阵

> **定位**:`theme-library.md` 的决策树辅助文档。
> 当 S1 诊断锁定场景引擎(E01-E14)后,本文档给出该场景下**主推/备选/避免**的主题清单。
> 不蛮力穷举 14×102=1428 格,按"调性匹配度 + 行业细分"三档分流。
>
> **5 语义 token**(每主题暴露):`bg / surface / brand / accent / fg` — 详见 `theme-library.md`
>
> Copyright © 2026 by <UserName>. All rights reserved.

---

## 决策协议

```
S1 诊断锁定引擎 (E0X)
   ↓
查本表对应行 → 取「主推」3-5 款
   ↓
是否有行业/调性细分? (如 E08 品牌→科技/消费/奢华/可持续)
   ↓ 是                            ↓ 否
查细分子表 → 取最精准 1-2 款        从主推取首选
   ↓
S4 设计阶段:加载 theme-library.json → 调用对应主题 5 色板
```

---

## E01 路演 / 融资 BP / pitch deck

**核心需求**:克制 + 信任 + 数据感 + 一击即中

| 档位 | 主题 | 适配理由 |
|------|------|---------|
| **主推** | `default-light` `consultant` `slate` `founder` `default-dark` | 信任感 + 数据感,VC 阅 deck 速度快需要降噪 |
| **备选** | `aurora` `electric` `stratos` `gamma` `onyx` `pearl` | AI/SaaS 路演可上未来感;消费类可上 gamma |
| **避免** | `bee-happy` `malibu` `bubble-gum` `fluo` `sanguine` `cornfield` | 过于活泼/小众,稀释商业严肃度 |

**子细分:**
- **AI/SaaS 路演** → `aurora` / `stratos` / `electric` (科技未来感)
- **消费品牌路演** → `gamma` / `coral-glow` / `flamingo` (温暖共鸣)
- **B2B/制造业** → `consultant` / `marine` / `petrol` (传统专业)
- **金融/Fintech** → `default-dark` / `blues` / `aurum` (可信奢华)
- **种子轮(轻量)** → `pearl` / `default-light` / `gleam` (极简克制)

---

## E02 工作汇报 / 述职 / OKR

**核心需求**:专业感 + 数据可读 + 不抢戏

| 档位 | 主题 | 适配理由 |
|------|------|---------|
| **主推** | `default-light` `consultant` `breeze` `gleam` `chimney-smoke` | 中性专业,让数据成为主角 |
| **备选** | `commons` `sage` `petrol` `slate` `icebreaker` | 互联网/科技公司可加亲和度 |
| **避免** | `aurum` `wine` `sanguine` `velvet-tides` `mystique` | 过于奢华或情绪化,与汇报场域冲突 |

**子细分:**
- **互联网/科技公司** → `breeze` / `commons` / `icebreaker` (飞书/钉钉气质)
- **传统大厂/国企** → `consultant` / `default-light` / `petrol` (端庄稳重)
- **创业团队** → `gamma` / `gleam` / `default-light` (轻盈现代)
- **年终述职(高规格)** → `editoria` / `default-dark` / `slate` (刊物级权威)

---

## E03 提案 / 产品发布 / 方案竞标

**核心需求**:差异化 + 说服力 + 视觉冲击

| 档位 | 主题 | 适配理由 |
|------|------|---------|
| **主推** | `gamma` `default-light` `pearl` `editoria` `aurora` | 干净有审美,留出方案对比空间 |
| **备选** | `dialogue` `cornflower` `breeze` `daydream` `prism` | 创意类提案可上一档 |
| **避免** | `alien` `fluo` `bee-happy` `sanguine` | 喧宾夺主,削弱方案严肃性 |

**子细分:**
- **B2B 软件提案** → `breeze` / `consultant` / `aurora` (科技专业)
- **消费品牌提案** → `gamma` / `peach` / `coral-glow` (温暖共鸣)
- **创意提案/广告比稿** → `prism` / `daydream` / `electric` (视觉冲击)
- **政企提案** → `consultant` / `petrol` / `marine` (端庄克制)

---

## E04 培训 / 课件 / 知识分享

**核心需求**:亲和力 + 易读 + 留白充足

| 档位 | 主题 | 适配理由 |
|------|------|---------|
| **主推** | `creme` `kraft` `oatmeal` `gamma` `linen` | Notion 米色系,长时间观看不疲劳 |
| **备选** | `vanilla` `dialogue` `commons` `sage` `pistachio` | 学科类可上专业感主题 |
| **避免** | `aurum` `velvet-tides` `sanguine` `wine` | 过于强势,影响学习吸收 |

**子细分:**
- **企业内训** → `creme` / `oatmeal` / `commons` (温暖专业)
- **儿童/K12 教育** → `gamma` / `peach` / `seafoam` (活泼安全)
- **技术培训** → `breeze` / `commons` / `default-light` (清爽专业)
- **女性向培训** → `lavender` / `flamingo` / `creme` (温柔亲和)
- **健康/营养课程** → `pistachio` / `sprout` / `sage` (有机自然)

---

## E05 复盘 / 项目复盘 / 事件回顾

**核心需求**:克制 + 诚实 + 不掩盖问题

| 档位 | 主题 | 适配理由 |
|------|------|---------|
| **主推** | `default-light` `editoria` `slate` `chimney-smoke` `consultant` | 中性克制,让"问题"被坦然看见 |
| **备选** | `breeze` `commons` `gleam` `coal` `pearl` | 互联网团队可上更亲和的版本 |
| **避免** | `aurum` `velvet-tides` `flamingo` `bee-happy` `bubble-gum` | 复盘最忌"歌功颂德式视觉",过于喜庆会自我欺骗 |

**子细分:**
- **项目失败复盘** → `slate` / `coal` / `default-light` (严肃诚实)
- **季度业绩复盘** → `editoria` / `consultant` / `chimney-smoke` (权威克制)
- **互联网迭代复盘** → `breeze` / `commons` / `gleam` (轻量专业)

---

## E06 会议 / 工作坊 / 对齐会

**核心需求**:协作感 + 行动导向 + 不抢风头

| 档位 | 主题 | 适配理由 |
|------|------|---------|
| **主推** | `breeze` `commons` `cornflower` `default-light` `gleam` | 飞书/Notion 气质,适合协作场域 |
| **备选** | `seafoam` `sage` `icebreaker` `gamma` `daydream` | kick-off 类可上一点温度 |
| **避免** | `velvet-tides` `wine` `aurum` `sanguine` | 与"群策群力"调性冲突 |

**子细分:**
- **kick-off 会议** → `gamma` / `coral-glow` / `seafoam` (热度+共识)
- **决策评审** → `consultant` / `slate` / `default-light` (端庄严肃)
- **设计/创意工作坊** → `daydream` / `prism` / `cornflower` (打开想象)
- **OKR 对齐会** → `breeze` / `commons` / `icebreaker` (协作工具感)

---

## E07 学术 / 论文答辩 / 会议 Talk

**核心需求**:严谨权威 + 衬线感 + 可被引用

| 档位 | 主题 | 适配理由 |
|------|------|---------|
| **主推** | `editoria` `dialogue` `chisel` `default-light` `consultant` | 衬线书卷气,与学术规范契合 |
| **备选** | `kraft` `oatmeal` `creme` `marine` `slate` | 人文社科可上米色,理工可上深蓝 |
| **避免** | `gamma` `bee-happy` `flamingo` `bubble-gum` `coral-glow` | 学术严肃性容不下消费品色彩 |

**子细分:**
- **理工/计算机** → `default-light` / `consultant` / `breeze` (清晰理性)
- **人文社科** → `editoria` / `kraft` / `dialogue` (衬线书卷)
- **医学/生物** → `commons` / `sage` / `pistachio` (生命气息)
- **博士答辩(高规格)** → `editoria` / `consultant` / `chisel` (刊物级)

---

## E08 品牌发布 / Manifesto / VI 发布

**核心需求**:气质强烈 + 情绪共鸣 + Big Idea

| 档位 | 主题 | 适配理由 |
|------|------|---------|
| **主推** | `aurum` `pearl` `editoria` `velvet-tides` `aurora` | 强气质主题,Big Idea 需要视觉锚点 |
| **备选** | `mocha` `dune` `gold-leaf` `electric` `nova` `gamma` | 按品牌定位细分 |
| **避免** | 平庸主题 (`default-light` / `wireframe` 等) | 品牌发布是"气质即内容",不能用通用底 |

**子细分(品牌类型):**
- **奢华品牌(高定/珠宝/腕表)** → `aurum` / `gold-leaf` / `dune` / `velvet-tides`
- **科技品牌(AI/SaaS)** → `aurora` / `stratos` / `electric` / `nova`
- **可持续品牌(ESG/有机)** → `sage` / `sprout` / `moss-and-mist` / `commons`
- **消费品牌(新消费/Z 世代)** → `gamma` / `coral-glow` / `flamingo` / `spectrum`
- **女性向品牌(美妆/母婴)** → `creme` / `lavender` / `flamingo` / `atmosphere`
- **男性向品牌(汽车/烟酒)** → `cigar` / `mocha` / `shadow` / `wine`
- **新中式品牌** → `lux` / `editoria` / `mocha` / `terracotta`
- **餐饮/咖啡品牌** → `mocha` / `kraft` / `clementa` / `creme`

---

## E09 行业研究 / 白皮书 / 趋势报告

**核心需求**:权威感 + 数据可读 + 长篇耐看

| 档位 | 主题 | 适配理由 |
|------|------|---------|
| **主推** | `editoria` `consultant` `default-light` `chimney-smoke` `coal` | 长报告需要中性底,让数据图表说话 |
| **备选** | `kraft` `marine` `petrol` `slate` `dialogue` | 行业偏传统可上稳重色 |
| **避免** | `aurum` `velvet-tides` `flamingo` `coral-glow` | 与"客观研究"调性冲突 |

**子细分:**
- **科技/互联网研报** → `consultant` / `breeze` / `default-light`
- **金融/经济研报** → `default-dark` / `marine` / `petrol`
- **消费/品牌研报** → `editoria` / `kraft` / `dialogue`
- **政策/政企白皮书** → `consultant` / `petrol` / `marine`

---

## E10 数据 / 财报 / IR 路演 / Dashboard

**核心需求**:数据准确感 + 可信度 + Bloomberg 气质

| 档位 | 主题 | 适配理由 |
|------|------|---------|
| **主推** | `default-dark` `stratos` `slate` `consultant` `marine` | 暗色金融感 + 浅色咨询感双轨 |
| **备选** | `blues` `aurum` `default-light` `petrol` `chimney-dust` | 上市公司可上奢华克制 |
| **避免** | `gamma` `bubble-gum` `flamingo` `bee-happy` | 财务严肃性不允许消费品色彩 |

**子细分:**
- **暗色 Dashboard** → `default-dark` / `stratos` / `slate`
- **上市公司财报** → `aurum` / `marine` / `default-dark` (奢华+权威)
- **B 端数据汇报** → `consultant` / `default-light` / `petrol`
- **加密/Web3 IR** → `aurora` / `nebulae` / `electric` (科技未来)

---

## E11 演讲 / TED / 跨年演讲 / Keynote

**核心需求**:单点聚焦 + 大字号 + 情绪推进

| 档位 | 主题 | 适配理由 |
|------|------|---------|
| **主推** | `onyx` `default-dark` `pearl` `vortex` `dawn` | 黑/白底单点聚焦,字号超大反差 |
| **备选** | `editoria` `aurora` `stratos` `slate` `gleam` | 题材重的演讲可上沉静色 |
| **避免** | `bee-happy` `bubble-gum` `flamingo` `cornfield` | 演讲要"少即是多",过于活泼削弱思想力 |

**子细分:**
- **TED 经典风** → `onyx` / `default-dark` / `pearl` (单点聚焦)
- **科技/AI 演讲** → `aurora` / `stratos` / `nebulae`
- **跨年/年度演讲** → `default-dark` / `aurum` / `velvet-tides` (仪式感)
- **思想/哲学演讲** → `editoria` / `dawn` / `slate` (沉静厚重)
- **个人 IP 分享** → `gamma` / `kraft` / `creme` (亲和)

---

## E12 政企 / 政府报告 / 央企汇报

**核心需求**:庄重严谨 + 用语规范 + 红橙阿里气质

| 档位 | 主题 | 适配理由 |
|------|------|---------|
| **主推** | `consultant` `petrol` `marine` `default-light` `clementa` | 端庄稳重,clementa 可作"阿里政务橙"替代 |
| **备选** | `slate` `coal` `chimney-smoke` `editoria` `canaveral` | 严肃汇报场景的克制选择 |
| **避免** | `bee-happy` `bubble-gum` `gamma` `flamingo` `malibu` | 政企严肃性零容忍消费品色彩 |

**子细分:**
- **党建/政策解读** → `rush`(红色调,慎用) / `consultant` / `marine`
- **经济工作汇报** → `petrol` / `marine` / `default-light`
- **招商引资** → `consultant` / `default-light` / `editoria`
- **央企年报** → `consultant` / `marine` / `aurum`(克制版)

> 政企 PPT 红色谨慎使用——`rush` 主题虽含红,但需配合规范用语。详见 `engines/e12-government.md`。

---

## E13 案例 / 客户案例 / Sales Kit

**核心需求**:客户视角 + 可信感 + 故事性

| 档位 | 主题 | 适配理由 |
|------|------|---------|
| **主推** | `default-light` `consultant` `gamma` `breeze` `editoria` | 干净专业,让客户故事成为主角 |
| **备选** | `kraft` `dialogue` `pearl` `creme` `commons` | 不同客户气质对应不同温度 |
| **避免** | `alien` `fluo` `velvet-tides` `wine` | 销售场景需要"客户能想象自己"的中性底 |

**子细分:**
- **B2B SaaS 案例** → `breeze` / `consultant` / `default-light`
- **消费品牌案例** → `gamma` / `peach` / `coral-glow`
- **服务业案例** → `kraft` / `creme` / `dialogue`
- **奢侈品案例** → `aurum` / `dune` / `pearl`

---

## E14 庆典 / 年会 / 颁奖典礼 / 周年庆

**核心需求**:情绪推进 + 高光时刻 + 仪式感

| 档位 | 主题 | 适配理由 |
|------|------|---------|
| **主推** | `gamma` `aurum` `velvet-tides` `nova` `aurora` | 暖色或华丽暗夜,情绪载体 |
| **备选** | `coral-glow` `flamingo` `gold-leaf` `peach` `incandescent` | 不同庆典调性细分 |
| **避免** | `slate` `coal` `wireframe` `chimney-dust` | 工业灰阶杀死庆典氛围 |

**子细分:**
- **公司年会(温暖团建感)** → `gamma` / `peach` / `coral-glow`
- **颁奖典礼(高规格)** → `aurum` / `gold-leaf` / `velvet-tides`
- **周年庆(仪式感)** → `aurum` / `dune` / `editoria`
- **婚礼/毕业典礼** → `gold-leaf` / `lavender` / `flamingo`
- **追悼/纪念仪式** → `default-light` / `editoria` / `pearl` (克制庄重)
- **跨年活动(夜场)** → `aurora` / `velvet-tides` / `incandescent`
- **品牌庆典(科技公司)** → `aurora` / `nova` / `electric`

---

## 反向决策 · 主题倒推引擎

> 当用户先指定主题(如"用 Aurum 风做"),倒推适配引擎

| 主题 | 最适合引擎 | 不推荐引擎 |
|------|-----------|-----------|
| `aurum` / `gold-leaf` / `velvet-tides` | E08 品牌 / E14 庆典 / E10 IR | E06 会议 / E05 复盘 |
| `consultant` / `slate` / `default-light` | E02 汇报 / E07 学术 / E09 研究 | E14 庆典 |
| `gamma` / `coral-glow` / `flamingo` | E04 培训 / E08 消费品牌 / E14 年会 | E07 学术 / E12 政企 |
| `aurora` / `stratos` / `nebulae` | E01 AI 路演 / E08 科技品牌 / E11 演讲 | E12 政企 |
| `editoria` / `kraft` / `creme` | E07 学术 / E04 培训 / E09 研究 | E10 数据 |
| `onyx` / `pearl` / `vortex` | E11 TED / E08 极简品牌 / E03 提案 | E04 儿童培训 |
| `sage` / `sprout` / `moss-and-mist` | E08 ESG 品牌 / E04 健康培训 | E10 财报 |
| `default-dark` / `stratos` / `slate` | E10 数据 / E11 演讲 / E01 路演 | E04 培训(过冷) |

---

## 复合场景的主题选择(多引擎组合)

当用户走 **模式 H · 多引擎复合**(如"复盘+汇报"),按主引擎选主题:

| 复合需求 | 主引擎 | 推荐主题 |
|---------|--------|---------|
| 复盘 + 汇报 | E05 复盘 | `default-light` / `editoria` / `consultant` |
| 提案 + 案例 | E03 提案 | `gamma` / `default-light` / `breeze` |
| 演讲 + 品牌发布 | E08 品牌 | `aurum` / `aurora` / `velvet-tides` |
| 庆典 + 年终汇报 | E14 庆典 | `gamma` / `aurum` / `default-dark` |
| 学术 + 数据演示 | E07 学术 | `editoria` / `consultant` / `default-light` |

---

## 铁律(主题选择四不原则)

1. **不超3色**:即使主题给 5 色,实际单页用色不超 3 色(配合铁律 #3)
2. **不抢戏**:汇报/复盘/案例类场景,主题让位于内容
3. **不冲调**:政企/学术/数据严禁高彩主题,即使行业自由
4. **不混搭**:一份 PPT 全程一个主题,不要中途换皮(损伤认知一致性)

---

## Appendix · 102 主题完整场景归位表

> **生成方式**:基于每主题 mode + tones 的规则化推断,确保**全部 102 主题**都有场景倒推路径,无孤儿。
> **使用场景**:用户已锁定主题 → 查本表倒推主推/备选引擎 → 反向决策完成。
> **优先级**:本表是**全集索引**,前述 14 引擎章节是**精修推荐**,两者冲突时以前述章节为准。

### 高彩系 (9 款)

| Key | Name | Mode | 主推 | 备选 | 避免 |
|-----|------|------|------|------|------|
| `bee-happy` | Bee Happy | colorful | E04 / E14 | E06 / E08 | E07 / E09 / E10 |
| `coral-glow` | Coral Glow | colorful | E08 / E14 / E04 | E11 | E07 / E09 / E10 |
| `cornfield` | Cornfield | colorful | E08 / E14 / E04 | E13 | E07 / E09 / E10 |
| `elysia` | Elysia | colorful | E08 / E11 / E14 | E04 / E01 | E07 / E09 / E10 |
| `iris` | Iris | colorful | E08 / E03 | E14 | E07 / E09 / E10 |
| `malibu` | Malibu | colorful | E08 / E14 / E04 | E11 | E07 / E09 / E10 |
| `nova` | Nova | colorful | E08 / E11 / E01 | E14 / E03 | E07 / E09 / E10 |
| `rush` | Rush | colorful | E08 / E03 | E02 / E13 / E11 | E07 / E09 / E10 |
| `spectrum` | Spectrum | colorful | E08 / E14 | E01 / E04 / E11 | E07 / E09 / E10 |

### 暗色系 (40 款)

| Key | Name | Mode | 主推 | 备选 | 避免 |
|-----|------|------|------|------|------|
| `alien` | Alien | dark | E08 / E14 / E11 | E04 / E01 | E07 / E09 / E10 |
| `atacama` | Atacama | dark | E08 / E14 / E11 | E04 / E01 | E07 / E09 / E10 |
| `aurora` | Aurora | dark | E08 / E11 | E01 / E02 / E03 | — |
| `aurum` | Aurum | dark | E08 / E14 / E10 | E02 / E07 | E05 / E06 |
| `default-dark` | Basic Dark | dark | E08 / E10 / E11 | E02 / E14 / E07 | E05 / E06 |
| `blue-steel` | Blue Steel | dark | E02 / E08 / E09 | E10 / E01 | — |
| `blueberry` | Blueberry | dark | E08 / E14 / E11 | E04 / E01 | E07 / E09 / E10 |
| `blues` | Blues | dark | E08 / E14 / E10 | E07 / E11 | E05 / E06 |
| `bonan-hale` | Bonan Hale | dark | E03 / E02 / E08 | E11 / E07 | — |
| `borealis` | Borealis | dark | E08 / E14 / E11 | E04 / E01 | — |
| `bubble-gum` | Bubble Gum | dark | E04 / E08 / E14 | E13 / E06 | — |
| `canaveral` | Canaveral | dark | E08 / E14 / E11 | E04 / E01 | E07 / E09 / E10 |
| `chimney-dust` | Chimney Dust | dark | E02 / E07 / E12 | E03 / E09 | — |
| `chocolate` | Chocolate | dark | E08 / E14 | E04 / E10 | E05 / E06 |
| `cigar` | Cigar | dark | E08 / E14 | E10 / E07 | E05 / E06 |
| `dawn` | Dawn | dark | E03 / E11 / E08 | E06 / E07 | — |
| `electric` | Electric | dark | E08 / E11 / E01 | E14 / E03 | — |
| `fluo` | Fluo | dark | E08 / E14 / E11 | E03 / E04 / E01 | E07 / E09 / E10 |
| `founder` | Founder | dark | E02 / E03 / E11 | E08 / E07 | — |
| `gamma-dark` | Gamma Dark | dark | E08 / E14 / E11 | E04 / E01 | — |
| `incandescent` | Incandescent | dark | E08 / E14 / E11 | E04 / E01 | E07 / E09 / E10 |
| `indigo` | Indigo | dark | E08 / E14 / E11 | E10 / E01 | — |
| `lunaria` | Lunaria | dark | E08 / E14 / E11 | E04 / E01 | — |
| `lux` | Lux | dark | E08 / E14 / E04 | E10 / E07 | E05 / E06 |
| `marine` | Marine | dark | E08 / E03 / E13 | E02 / E04 | — |
| `mocha` | Mocha | dark | E08 / E14 / E10 | E07 | E05 / E06 |
| `moss-and-mist` | Moss & Mist | dark | E08 / E14 / E10 | E04 / E07 | E05 / E06 |
| `mystique` | Mystique | dark | E08 / E14 / E11 | E04 / E01 | — |
| `nebulae` | Nebulae | dark | E08 / E14 / E11 | E04 / E01 | E07 / E09 / E10 |
| `nightsky` | Night Sky | dark | E08 / E14 / E11 | E10 / E01 | — |
| `onyx` | Onyx | dark | E08 / E10 / E11 | E03 / E14 / E01 | E05 / E06 |
| `orbit` | Orbit | dark | E08 / E14 / E04 | E11 / E13 | — |
| `sanguine` | Sanguine | dark | E08 / E14 / E11 | — | E04 / E06 / E12 |
| `slate` | Slate | dark | E02 / E03 / E11 | E08 / E07 | — |
| `stardust` | Stardust | dark | E01 / E08 / E11 | E03 / E13 | — |
| `stratos` | Stratos | dark | E08 / E11 / E01 | E10 | — |
| `velvet-tides` | Velvet Tides | dark | E08 / E14 / E11 | E10 / E01 | E05 / E06 |
| `verdigris` | Verdigris | dark | E08 / E14 / E04 | E11 / E13 | — |
| `vortex` | Vortex | dark | E08 / E11 / E03 | E14 / E10 / E01 | E05 / E06 |
| `wine` | Wine | dark | E08 / E14 / E10 | — | — |

### 明亮系 (53 款)

| Key | Name | Mode | 主推 | 备选 | 避免 |
|-----|------|------|------|------|------|
| `ash` | Ash | light | E02 / E03 / E07 | E08 / E11 / E12 | — |
| `ashrose` | Ashrose | light | E08 / E03 / E14 | E04 / E07 | — |
| `atmosphere` | Atmosphere | light | E08 / E14 / E11 | E04 / E01 | — |
| `default-light` | Basic Light | light | E02 / E08 / E03 | E10 / E13 | — |
| `breeze` | Breeze | light | E03 / E08 / E04 | E11 / E06 | — |
| `chimney-smoke` | Chimney Smoke | light | E02 / E08 / E07 | E10 / E03 | — |
| `chisel` | Chisel | light | E02 / E08 / E03 | E07 / E13 | — |
| `clementa` | Clementa | light | E08 / E02 / E14 | E13 / E04 | — |
| `coal` | Coal | light | E02 / E07 / E12 | E03 / E09 | — |
| `commons` | Commons | light | E02 / E03 / E08 | E10 / E13 | — |
| `consultant` | Consultant | light | E02 / E07 / E09 | E03 / E12 | — |
| `cornflower` | Cornflower | light | E04 / E14 / E08 | E03 / E06 | — |
| `creme` | Creme | light | E08 / E14 | E04 / E10 | — |
| `daktilo` | Daktilo | light | E08 / E07 / E11 | E04 / E13 | — |
| `daydream` | Daydream | light | E04 / E08 / E14 | E11 / E01 | — |
| `dialogue` | Dialogue | light | E07 / E08 / E03 | E11 / E04 | — |
| `dune` | Dune | light | E08 / E14 | E10 / E07 | E05 / E06 |
| `editoria` | Editoria | light | E08 / E07 / E14 | E03 / E09 | — |
| `finesse` | Finesse | light | E08 / E14 / E04 | E10 / E03 | — |
| `flamingo` | Flamingo | light | E08 / E04 / E14 | E11 / E03 | — |
| `flax` | Flax | light | E08 / E04 | E03 / E13 | — |
| `gamma` | Gamma | light | E08 / E04 / E14 | E11 / E01 | — |
| `gleam` | Gleam | light | E02 / E08 / E03 | E10 / E14 | — |
| `gold-leaf` | Gold Leaf | light | E08 / E14 | E03 / E10 / E11 | E05 / E06 |
| `howlite` | Howlite | light | E08 / E03 / E10 | E01 / E14 | — |
| `icebreaker` | Icebreaker | light | E03 / E13 / E08 | E02 / E04 | — |
| `keepsake` | Keepsake | light | E08 / E14 | E03 / E07 / E11 | — |
| `kraft` | Kraft | light | E08 / E14 | E10 | E05 / E06 |
| `lavender` | Lavender | light | E08 / E03 / E14 | E04 / E07 | — |
| `leimoon` | Leimoon | light | E08 / E03 / E04 | E14 / E11 | — |
| `linen` | Linen | light | E08 / E14 | E04 / E10 | — |
| `mercury` | Mercury | light | E08 / E03 / E07 | E11 / E01 | — |
| `oasis` | Oasis | light | E08 / E14 | E13 / E04 | — |
| `oatmeal` | Oatmeal | light | E08 / E14 | E03 / E07 / E10 | — |
| `peach` | Peach | light | E04 / E08 / E14 | E06 / E03 | — |
| `pearl` | Pearl | light | E08 / E10 / E14 | E01 / E03 | E05 / E06 |
| `petrol` | Petrol | light | E12 / E02 / E09 | E07 / E13 | — |
| `piano` | Piano | light | E08 / E14 | E03 / E11 / E07 | — |
| `pistachio` | Pistachio | light | E08 / E04 / E14 | E03 / E11 | — |
| `plant-shop` | Plant Shop | light | E08 / E04 / E14 | — | E12 |
| `prism` | Prism | light | E08 / E11 / E14 | E04 / E01 | — |
| `sage` | Sage | light | E03 / E02 / E07 | E09 / E12 | — |
| `seafoam` | Seafoam | light | E04 / E08 / E03 | E06 / E13 | — |
| `serene` | Serene | light | E03 / E08 | E04 / E11 / E06 | — |
| `shadow` | Shadow | light | E08 / E03 | E14 / E07 | — |
| `snowball` | Snowball | light | E08 / E04 / E14 | E03 / E11 | — |
| `sprout` | Sprout | light | E08 / E04 | E03 / E07 / E11 | — |
| `terracotta` | Terracotta | light | E08 / E14 | E04 / E06 / E13 | — |
| `tranquil` | Tranquil | light | E12 / E02 / E07 | E09 / E13 | — |
| `twilight` | Twilight | light | E08 / E11 / E14 | E03 | — |
| `vanilla` | Vanilla | light | E08 / E03 / E14 | E07 / E02 | — |
| `wireframe` | Wireframe | light | E06 / E04 | E14 / E03 / E08 | — |
| `zephyr` | Zephyr | light | E08 / E04 / E11 | E14 / E01 | — |

> **图例**:E01🚀路演 / E02📊汇报 / E03💡提案 / E04🎓培训 / E05🔍复盘 / E06🤝会议 / E07🔬学术 / E08🎨品牌 / E09📚研究 / E10📈数据 / E11🎤演讲 / E12🏛️政企 / E13💼案例 / E14🎉庆典

---

**版本**:v1.1 · 14 引擎 × 102 主题完整覆盖矩阵 | **作者**:<UserName>
**Copyright © 2026 by <UserName>. All rights reserved.**

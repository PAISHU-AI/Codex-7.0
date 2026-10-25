# E04 — 平台适配引擎 (Platform Adaptation Engine)

> **阶段**：排版流程最后一步 | **输入**：E03的视觉化文章 + E01的平台判定 | **输出**：最终平台格式的排版成品
> **任务**：将通用排版成果转制为目标平台的专属格式，处理平台差异和限制。
> **v3.0新增**：抖音图文 · B站专栏 · Notion · Newsletter 四个新平台

---

## 1. 触发与边界

- **触发条件**：M1(TYPESET)模式中E03完成后自动进入；M4(ADAPT)模式直接进入；M5(BATCH)模式由E05调度。
- **前置输入**：E03的视觉化文章 + E01的平台判定（或用户指定的目标平台）。
- **禁用条件**：M2(DIAGNOSE)、M3(GUIDE)、M6(BRAND)模式不经过本引擎。

---

## 2. 平台格式路由

```text
目标平台              输出格式          加载模板                       加载规范
──────────────────────────────────────────────────────────────────────────────────
微信公众号            HTML(内联样式)    templates/tpl-wechat.md        references/platform-specs.md → 公众号
小红书                纯文本+emoji      templates/tpl-xiaohongshu.md   references/platform-specs.md → 小红书
知乎                  Markdown          templates/tpl-longform.md      references/platform-specs.md → 知乎
头条/百家号           Markdown/富文本   templates/tpl-longform.md      references/platform-specs.md → 头条
抖音图文              纯文本+emoji      templates/tpl-douyin.md        references/platform-specs.md → 抖音
B站专栏               Markdown          templates/tpl-bilibili.md      references/platform-specs.md → B站
Notion                Markdown          （无需专用模板）                references/platform-specs.md → Notion
Newsletter            HTML(内联样式)    templates/tpl-newsletter.md    references/platform-specs.md → Newsletter
通用博客/文档         Markdown          （无需专用模板）                通用Markdown规范
邮件                  HTML(内联样式)    templates/tpl-newsletter.md    references/platform-specs.md → 邮件
                                       （复用Newsletter模板，调整宽度）
```

---

## 3. 公众号适配协议

### 核心约束

```text
├── 所有样式写内联 style="" ——— 不支持class/外联CSS
├── 不使用JavaScript/position定位
├── 正文字号15px / 颜色#333 / 行距line-height:2
├── 字间距letter-spacing:0.5px
├── 图片宽度100% + border-radius:8px
└── 具体HTML骨架见 templates/tpl-wechat.md
```

---

## 4. 小红书适配协议

### 核心约束

```text
├── 纯文本，不支持HTML/Markdown
├── 正文≤1000字 / 标题≤20字
├── 每句话一行，段落间空一行
├── 每3-4行插一个emoji装饰行
├── 小标题前用统一emoji
├── 话题标签10-15个，#号开头
├── 正文句中不插emoji
└── 具体模板见 templates/tpl-xiaohongshu.md
```

### 内容裁剪策略

```text
原文超过1000字 → 提取核心要点（3-5个），每个1-2句精简，末尾添加"详细版见主页/评论区"
原文不足300字 → 直接排版
```

---

## 5. 知乎适配协议

```text
├── Markdown格式，H2/H3为主
├── 段落4-6行（PC端阅读多）
├── 引用块标注来源（> 语法）
├── 加粗用于核心概念
├── 开头常用"先说结论：" / 结尾"以上。"或"点赞让更多人看到"
└── 具体模板见 templates/tpl-longform.md
```

---

## 6. 头条/百家号适配协议

```text
├── 富文本格式，段落3-4行（比知乎更短）
├── 每300-500字配一张图
├── 标题22-30字（信息量要大）
├── 首段必须有信息增量
├── 图片16:9横版
├── 结尾引导评论
└── 复用 templates/tpl-longform.md
```

---

## 7. 抖音图文适配协议（v3.0新增）

### 核心约束

```text
├── 纯文本 + emoji ——— 不支持富文本
├── 单页≤200字 ——— 每张图文卡片信息量有限
├── 总页数3-9页 ——— 少了信息不够，多了完读率暴跌
├── 每页一个核心信息点 ——— 一页说一件事
├── 标题大字、正文小字 ——— 字号层级靠视觉感知（无实际字号控制）
├── 首页必须是钩子 ——— "你还不知道？""3个方法让你XX"
├── 末页必须是CTA ——— "关注获取更多""评论区告诉我"
├── 话题标签5-8个 ——— #号开头
└── 具体模板见 templates/tpl-douyin.md
```

### 内容拆页策略

```text
原文 → 拆分为卡片序列：
├── 第1页[封面钩子]：标题 + 1句核心承诺（≤30字）
├── 第2-N页[内容页]：每页1个要点（标题+2-3句说明）
├── 倒数第2页[总结/金句]：全文精华1句话
└── 最后1页[CTA]：引导关注/互动
```

---

## 8. B站专栏适配协议（v3.0新增）

### 核心约束

```text
├── Markdown格式 ——— B站专栏支持Markdown子集
├── 支持H2/H3标题、加粗、引用、列表、表格、代码块
├── 不支持H4以下、脚注、HTML内联
├── 段落4-6行 ——— B站PC端阅读为主
├── 支持插入视频引用（BV号）
├── 图片建议16:9或4:3
├── 开头可以带视频推荐链接
├── 结尾引导"一键三连"
├── 语调可以比知乎更轻松，允许适度使用网络用语
└── 具体模板见 templates/tpl-bilibili.md
```

---

## 9. Notion适配协议（v3.0新增）

### 核心约束

```text
├── Markdown格式（Notion原生支持完整Markdown）
├── 支持Toggle（折叠块）——— 适合FAQ和长篇附录
├── 支持Callout块 ——— 等效于引用框，用emoji+背景色
├── 支持数据库视图 ——— 表格推荐用Notion数据库
├── 支持嵌入 ——— 可嵌入视频/地图/PDF
├── 段落适中（3-5行），层级可以更丰富（Notion支持无限嵌套）
├── 但排版输出仍遵守铁律3（标题≤4级），不因Notion支持就滥用
├── 配色由Notion主题决定 ——— 输出Markdown时不含颜色代码
└── 无需专用模板，使用通用Markdown + Notion特有语法提示
```

---

## 10. Newsletter适配协议（v3.0新增）

### 核心约束

```text
├── HTML内联样式 ——— 邮件客户端不支持外联CSS
├── 总宽度600px ——— 邮件标准宽度
├── 正文字号16px ——— 邮件需要比网页稍大
├── 行距line-height:1.8
├── 背景色：浅色（#f5f5f5外框 + #ffffff内容区）
├── 模块化结构 ——— 每个模块独立section，背景色交替或分隔线分开
├── CTA按钮 ——— 每个模块可有1个行动按钮
├── 图片不作为唯一信息载体 ——— 部分客户端屏蔽图片
├── 取消订阅链接 ——— 底部必须有
├── 预览文本 ——— <meta>中的preheader，50-90字
└── 具体HTML骨架见 templates/tpl-newsletter.md
```

### Newsletter模块结构

```text
1. Header（品牌logo+期数+日期）
2. 导语/编辑寄语（1-3句，设定本期主题）
3. 主文章模块（标题+摘要+CTA"阅读全文"）
4. 精选内容模块（2-3条推荐，卡片式）
5. 互动/数据模块（本周数据/投票/问答）
6. Footer（取消订阅+社交链接+版权）
```

---

## 11. 通用博客/邮件适配

```text
博客：标准Markdown，最大宽度750-900px
邮件：HTML内联样式，宽度≤600px，复用Newsletter模板
```

---

## 12. M4（ADAPT）平台转制流程

```text
Step 1：识别源格式（Markdown/HTML/纯文本）
Step 2：提取内容骨架（去除源平台特有样式）
Step 3：加载目标平台规范
Step 4：应用目标平台的排版约束
  ├── 字数裁剪（如转小红书压缩到1000字，转抖音拆页）
  ├── 格式转换（如Markdown转HTML/纯文本）
  ├── 样式替换（配色方案重新应用）
  └── 特有元素添加（标签/引导/CTA等）
Step 5：执行Final Check（shared/anti-patterns.md）
Step 6：输出转制成品
```

---

## 13. Final Check 执行

```text
所有模式在最终输出前，必须通过 shared/anti-patterns.md 的阻断检查。
P0项任一触发 → 修正后重新检查。
通过所有P0 → 输出排版成品。
```

---

## 14. 交付

- **必须输出**：目标平台格式的排版成品 + 排版画像摘要。
- **成功信号**：格式符合目标平台规范，通过Final Check所有P0项。
- **失败信号**：目标平台不明确→询问用户确认平台后重新执行。
- **终点**：本引擎是单平台排版流程的最后一站，输出即交付。

---
**引擎版本**：v3.0 | **作者**：<UserName>

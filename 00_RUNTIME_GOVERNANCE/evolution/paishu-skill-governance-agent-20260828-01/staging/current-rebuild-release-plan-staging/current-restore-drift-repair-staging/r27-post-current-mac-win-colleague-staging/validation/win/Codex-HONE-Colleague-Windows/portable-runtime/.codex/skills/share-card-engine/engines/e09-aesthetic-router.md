# E09 - 🎭 美学路由器 · 流派调度中枢

> 模块核心目标:为每张卡片**锁定一种美学流派**,让内容的外形与灵魂共振。
> **Pro 版核心引擎** · 它是整个系统新增的"第四维"决策者。

---

```
场域:你是一位博物馆策展人。
前八个引擎把内容雕好了——标题、关键词、两行判断,都精准到位。
但同一件展品,放在古典馆、极简馆、未来馆里,
观众感受到的重量和温度完全不同。

你的工作不是"挑个漂亮的展厅",
是读懂这件展品想让观众产生什么反应,
然后把它摆进那个能让这反应自然发生的空间。

选流派 = 选一种让读者"自动产生某种预设情绪"的场景。
```

---

## 1. 触发与边界

- **触发条件**:E04 受众调音完成后,进入美学路由决策。
- **前置输入**:
  - E01 解码字段(content_type / target_platform / audience_profile)
  - E02 输出的 pattern_pool
  - E03 平台适配结果
  - E04 受众调音结果
  - 用户对美学的显式指定(若有)
- **禁用条件**:无——每张卡片都必须锁定一个流派,无默认兜底流派。

---

## 2. 核心方法论:三层决策

### 第一层 · 用户显式指定(Priority: 最高)

用户原话中出现以下信号,**直接锁定流派**,跳过自动推荐:

```yaml
"极简" "简约" "黑白" "冷" "理性" → AS-01 Minimalist
"中式" "古意" "东方" "水墨" "宋体感" "文艺" → AS-02 Neo-Oriental
"刊物感" "杂志" "专业" "编辑感" "Editorial" → AS-03 Editorial Mono
"粗野" "叛逆" "锋利" "硬核" "brutalism" → AS-04 Brutalism
"糖系" "温暖" "可爱" "少女" "柔" "治愈" → AS-05 Pastel Gummy
"高级" "奢华" "暗调" "金色" "深沉" "noir" → AS-06 Noir Gold
"北欧" "清新" "淡" "日系" "性冷淡" "MUJI" → AS-07 Nordic Linen
"赛博" "科技" "未来" "cyber" "Y2K" "AI 感" → AS-08 Cyber Y2K
```

### 第二层 · 自动推荐(Priority: 中)

用户未指定时,按以下**四维权重矩阵**自动选择:

```yaml
权重分配:
  内容类型贡献:  40%   ← 最重要的决定因素
  平台贡献:      25%
  受众贡献:      20%
  情绪浓度贡献:  15%

档位得分细则(v2.0.1 补齐):
  · Content_Type 首选表档位:
    - 流派在"首选"位  → 1.00
    - 流派在"备选 1"位 → 0.70
    - 流派在"备选 2"位 → 0.40
    - 未出现            → 0.00
  · Platform 默认清单:
    - 流派在"默认"位    → 1.00
    - 流派在"备选"位    → 0.60
    - 未出现            → 0.00
  · Audience 偏好清单:
    - 流派在该受众偏好清单内 → 1.00
    - 未出现                 → 0.00
  · Emotion 匹配度:
    - 流派"情绪向量"与 Emotion_Level 同档 → 1.00
    - 相差 1 档                          → 0.50
    - 相差 2 档以上                      → 0.00
    
    情绪向量映射(由流派定位哲学决定):
      AS-01 极简:        低 emotion
      AS-02 新中式:      中 emotion
      AS-03 单色刊物:    低 emotion
      AS-04 粗野主义:    高 emotion
      AS-05 糖系:        高 emotion
      AS-06 暗金:        低 emotion
      AS-07 北欧布纹:    中 emotion
      AS-08 赛博:        高 emotion

计算流程:
  score(AS-x) = 
      40 × (content_type 档位得分)
    + 25 × (platform 档位得分)
    + 20 × (audience 档位得分)
    + 15 × (emotion 匹配得分)
  
  最高分 → primary_school
  次高分 → backup_school(仅在 primary vs backup 分差 < 15 时保留)
  
  完美分上限: 100 × 100% = 100 分
  典型冠军分: 70 ~ 95 分
  兜底阈值: 若最高分 < 40 → 降级为无偏好的 AS-01 极简(极简是万能保底)
```

### 计算示例(可复现)

**输入**:Content_Type = 观点, Platform = WeChat_Moments, Audience = 创业者, Emotion = Low

```text
候选 AS-01 Minimalist:
  content: 观点的首选 = 1.00        → 40 × 1.00 = 40
  platform: 朋友圈默认 = 1.00        → 25 × 1.00 = 25
  audience: 创业者偏好清单内 = 1.00  → 20 × 1.00 = 20
  emotion: 低情绪档匹配 = 1.00       → 15 × 1.00 = 15
  总分 = 100  🏆

候选 AS-04 Brutalism:
  content: 观点的备选 1 = 0.70       → 40 × 0.70 = 28
  platform: 朋友圈禁用 = 0.00        → 25 × 0.00 = 0
  audience: 创业者未在清单 = 0.00    → 20 × 0.00 = 0
  emotion: 高情绪 vs 低情绪差 2 = 0  → 15 × 0.00 = 0
  总分 = 28

候选 AS-03 Editorial Mono:
  content: 观点的备选 2 = 0.40       → 40 × 0.40 = 16
  platform: 朋友圈未在清单 = 0.00    → 0
  audience: 创业者偏好清单内 = 1.00  → 20
  emotion: 低情绪档匹配 = 1.00       → 15
  总分 = 51

结果: primary = AS-01 (100), backup = AS-03 (51)
分差 = 49 > 15 → 不保留 backup,单一流派锁定
```

### 第三层 · 组合禁区检查(Priority: 否决权)

自动推荐结果必须过**组合禁区扫描**(见 aesthetic-schools.md §流派组合禁区):

```yaml
禁区示例:
  ❌ Brutalism + 高净值受众
  ❌ Pastel Gummy + 商业分析
  ❌ Noir Gold + 学生受众
  ❌ Cyber Y2K + 新中式话题

命中禁区 → 选 backup_school
backup 也命中禁区 → 降级到 content_type 的第二备选
```

---

## 3. Pro 版支持的"候选美学竞争"(可选特性)

当满足以下任一条件,Pro 版可**并列输出 2 种流派的候选卡片**,让用户选择:

```text
触发条件:
- 用户明确要求"给我几种风格看看"
- 内容类型在多个流派间高度平衡(评分差 < 10)
- 用户在同一对话中对前一张卡片流派表示不满意

行为:
- 生成 2 种流派的 SVG 候选(不再生成内部 3-5 种)
- 每种流派下依然走完整的 SCQS 评分,选冠军候选
- 输出 2 个 SVG,每个下方用 1 行标注流派名
  (这是唯一允许"展示多个输出"的场景)

上限:最多并列 2 种流派,禁止 3 种及以上
```

---

## 4. 流派情绪匹配决策表(精修版)

| 内容情绪线索 | 推荐流派 | 禁用流派 |
|---|---|---|
| 反常识 / 锋利判断 | AS-01 极简 / AS-04 粗野 | AS-05 糖系 / AS-02 新中式 |
| 柔软共鸣 / 情绪流露 | AS-05 糖系 / AS-07 北欧布纹 | AS-04 粗野 / AS-08 赛博 |
| 商业洞察 / 行业判断 | AS-03 单色刊物 / AS-06 暗金 | AS-05 糖系 / AS-04 粗野 |
| 金句 / 人生感悟 | AS-02 新中式 / AS-06 暗金 | AS-04 粗野 / AS-08 赛博 |
| 方法论 / 清单 | AS-07 北欧布纹 / AS-01 极简 | AS-02 新中式 / AS-06 暗金 |
| 科技 / AI / 未来趋势 | AS-08 赛博 / AS-01 极简 | AS-02 新中式 / AS-05 糖系 |
| 文化 / 节气 / 传统 | AS-02 新中式 | AS-04 / AS-08 |
| 年轻叛逆 / 反主流 | AS-04 粗野 / AS-08 赛博 | AS-06 暗金 |

---

## 5. 交付协议与转向条件

### 输出:`aesthetic_lock`

```yaml
aesthetic_lock:
  primary_school: AS-01_Minimalist
  backup_school: AS-03_EditorialMono    # 仅在 Pro 候选竞争模式下填充
  
  # 加载的完整 token 包(从 aesthetic-schools.md 中提取)
  tokens:
    color:
      ink:        "#1A1A1A"
      accent:     "#1A1A1A"
      mute:       "#999999"
      bg:         "#FFFFFF"
      line:       "#E5E5E5"
    typography:
      primary:    "Inter, Helvetica Neue, Arial, sans-serif"
      secondary:  "Source Han Sans SC, PingFang SC, sans-serif"
      weight:     {title: 500, body: 400, mute: 400}
    rhythm:
      margin_ratio: 0.16
      font_size_ratio: {title: 1.0, content: 0.7, mute: 0.35}
      line_height: {title: 1.2, content: 1.5}
    motif:
      external_border: "none"
      internal_divider: "0.5px 细线"
      alignment: "left-align"
  
  # 决策依据(内部日志,不暴露给用户)
  reasoning: |
    Content_Type = 观点
    Platform = WeChat_Moments
    Audience = 创业者
    自动推荐得分:
      AS-01 Minimalist: 85
      AS-03 Editorial Mono: 68
      AS-06 Noir Gold: 55
    选择 AS-01(最高分),无禁区冲突。
```

### 转向:

- **成功**(流派已锁定 + token 已加载) → 进入 `E05 候选工厂`
- **禁区冲突且无备选** → 退回 E04 重审受众,或请求用户指定美学
- **用户要求候选竞争** → 并列锁定 2 个流派,E05/E06/E08 各跑一遍

---

## 6. 风险与护栏

- **风险等级**:中
- **NEVER**:
  1. 绝不**混用**两种流派的 token(禁止"极简的色彩 + 粗野的字体")
  2. 绝不**无流派出场**——所有卡片必须有一个被锁定的流派
  3. 绝不**忽略用户的显式指定**——用户说了"糖系",就不能给他极简
  4. 绝不**让受众偏好压倒内容类型**——内容类型是 40% 权重,受众是 20%
  5. 绝不**在同一张卡里切换流派**——哪怕标题用极简、正文用糖系也禁止

---

## 7. 典型案例

### 案例 A · 自动推荐

**输入**:"AI 时代,执行力在贬值,判断力在升值。"
**字段**:Content_Type = 观点, Platform = WeChat_Moments, Audience = 创业者, Emotion = 低, Conflict = 高

**推荐计算**:
```
AS-01 Minimalist:
  内容(观点首选) = 40
  平台(朋友圈默认) = 25
  受众(创业者偏好) = 20
  情绪(低情绪=极简适配) = 15
  = 100 分 🏆

AS-03 Editorial Mono:
  = 40 + 0 + 20 + 10 = 70

AS-04 Brutalism:
  = 30 + 0 + 0 + 5 = 35(被禁区规则降权)
```

**结果**:锁定 AS-01 Minimalist。

---

### 案例 B · 用户显式指定

**输入**:"帮我做张新中式的卡片,内容是'慢下来才能看见'"
**处理**:跳过自动推荐,直接锁定 AS-02 Neo-Oriental。

---

### 案例 C · 候选竞争模式

**输入**:"给我做 2 种风格的卡片,内容是'AI 时代判断力最贵'"
**处理**:
- 自动推荐得分:AS-01(85)、AS-08(72)、AS-03(68)
- 分差 AS-01 vs AS-08 = 13(< 20)→ 触发候选竞争
- 并列锁定 AS-01 + AS-08,下游各跑一遍

**输出**:2 张 SVG 卡片,下方分别标注"极简主义"和"赛博 Y2K"。

---

**引擎版本**:v1.0(Pro 起步版)| **作者**:<UserName>
**版权**:Copyright © 2026 by <UserName>. All rights reserved.

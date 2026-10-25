# 跨 Skill 联动协议

> **定位**:IP 操盘的中枢调度协议——上下游 Skill 各司其职,流向不可逆
> **加载策略**:涉及多 Skill 协同时按需读

---

## 一、协同哲学

```
本 Skill(ip-operations-master)的定位:
  · 出战略 + 出方法论 + 出商业模型
  · 不亲自做视觉 / 内容 / 法务 / 演讲
  · 调度其他专精 Skill 完成执行物料

铁律:
  · 流向不可逆:战略 → 视觉 → 内容 → 落地
  · 上游定契约,下游守契约
  · 不替代专精 Skill,不越位生产
```

---

## 二、上游 Skill(给本 Skill 输入)

### 1. business-strategy-commander

```
触发场景:
  · IP 商业战略推演(M1 STRATEGY 重大战略)
  · 商业模式创新设计
  · 竞争格局深度分析
  · 18 战略武器调用(生命周期 / 模式 / 减法 / 博弈 / 升级 等)

调用方式:
  ip-operations-master 启动重大战略时,先调
  business-strategy-commander 出战略框架
  再用 ip-operations-master 的 IP 专属方法论填充

接口:
  business-strategy-commander 输出 → ip-operations-master 输入:
    · 商业战略框架
    · 竞争格局分析
    · 战略武器适配建议
```

### 2. enterprise-legal-advisor

```
触发场景:
  · 合同审查(M4 COMMERCE / M6 ADVISORY)
  · 商标 / 著作权 / 专利 注册策略
  · 维权诉讼策略
  · 合规体系搭建
  · 跨境法律事项

调用方式:
  涉及任何合同 / 法务专业问题 → 必调
  本 Skill 给"业务+方法论",enterprise-legal-advisor 给"专业法务"
  
接口:
  enterprise-legal-advisor 输出 → ip-operations-master 输入:
    · 合同审查意见
    · 法务风险评估
    · 合规整改方案
```

---

## 三、下游 Skill(本 Skill 调用执行)

### 视觉 / 设计类

#### 1. top-logo-design-institute

```
触发场景:M2 BIRTH 阶段,IP Logo / 视觉符号设计

接口:
  ip-operations-master 输出 → top-logo-design-institute 输入:
    · 内核命题
    · 灵魂坐标
    · 标志性矛盾
    · 视觉禁忌清单
    · 类型选型(决定 Logo 风格)
```

#### 2. top-vi-design-institute

```
触发场景:M2 BIRTH 阶段,IP 完整 VI 系统(角色形象 IP / 品牌 IP 必接)

接口:
  ip-operations-master 输出 → top-vi-design-institute 输入:
    · 完整人设 + 世界观
    · 视觉系统四把锁要求
    · 应用六大类需求(办公 / 宣传 / 数字 / 包装 / 环境 / 周边)
    · 跨媒介使用规范
```

#### 3. gpt-image-character-consistency-studio / gpt-image-ecommerce-visual-studio

```
触发场景:
  · IP 视觉素材(角色三视图 / 设定图 / 情绪图)
  · 衍生品图(产品图 / 包装图)
  · 联名物料

接口:
  ip-operations-master 输出 → 对应垂直 Skill 输入:
    · 角色形象规范(四把锁)
    · 视觉风格描述
    · 用途场景
```

#### 4. gpt-image-poster-studio / gpt-image-knowledge-visualizer

```
触发场景:
  · IP 海报 / KV
  · 角色卡 / 关系图
  · 世界观插图

接口:
  ip-operations-master 输出 → 对应垂直 Skill 输入:
    · 内核命题转化为视觉提示词
    · 参考风格
    · 场景描述
```

#### 5. software-icon-prompt-master

```
触发场景:
  · IP 数字产品图标(App / Web / 桌面)
  · IP 表情包 / 微信表情

接口:同上,输入视觉规范 + 用途
```

### 内容 / 文案类

#### 6. cinematic-commercial-engine

```
触发场景:
  · IP 影视化剧本设计
  · TVC / 广告片
  · 短视频脚本(角色化 / 故事化)

接口:
  · 完整人设 + 世界观
  · 标志性矛盾
  · 故事线
  · 情绪世界观(若适用)
```

#### 7. seedance-master

```
触发场景:
  · IP 视频物料(短视频 / 角色短片 / MV)
  · AI 视频生成(运镜 / 卡点)

接口:
  · 视觉规范
  · 角色一致性要求
  · 内容场景描述
```

#### 8. suno-music-master

```
触发场景:
  · IP 主题曲
  · 角色 BGM
  · 虚拟偶像歌曲(联动音乐 IP)

接口:
  · 内核命题
  · 情绪世界观
  · 受众音乐偏好
```

#### 9. copywriting-master

```
触发场景:
  · IP 文案(角色 Slogan / 人设台词 / 营销文案)
  · IP 化产品文案

接口:
  · 灵魂坐标(决定文案口吻)
  · 标志性矛盾
  · 情感力锚点
```

#### 10. content-strategy-master

```
触发场景:
  · IP 内容矩阵规划(M3 GROWTH 主战场)
  · 跨平台内容分发
  · 一鱼多吃 SOP
  · 演讲稿(IP 路演 / 招商)
  · 命名(子 IP / 衍生品 命名)

接口:
  · 当前阶段 + 内容矩阵需求
  · 受众画像 + 平台优先级
  · 内容产能基线
```

#### 11. moments-copywriter

```
触发场景:
  · IP 私域运营(朋友圈人设)
  · 网红 IP / 真人 IP 的私域内容

接口:
  · 人设档案
  · 灵魂坐标
  · 私域内容节奏
```

### 商业 / 落地类

#### 12. ecommerce-content-factory

```
触发场景:
  · IP 衍生品电商落地
  · 详情页 / 主图 / 直播话术
  · 产品摄影 + 包装设计提示词

接口:
  · 衍生品矩阵规划
  · 视觉规范四把锁
  · 受众消费力画像
```

#### 13. ppt-master

```
触发场景:
  · IP 提案 PPT(给客户)
  · IP 路演 / 招商 PPT
  · IP 投决 PPT

接口:
  · 战略锚定报告
  · 财务模型(若 Pro 级)
  · 受众(投资人 / 品牌方 / 媒体)
```

#### 14. paishu-social-card-skill

```
触发场景:
  · IP 金句卡 / 名言卡
  · 传播物料 / 社交分享图

接口:
  · IP 内核命题
  · 视觉规范
  · 传播场景
  · 已核实的主张和信源；先由所选内容 Owner 锁定事实，再按单卡/轮播/封面模式交接
```

#### 15. event-planning-expert

```
触发场景:
  · IP 发布会
  · IP 快闪 / 主题展
  · IP 周年庆 / 粉丝见面会

接口:
  · IP 阶段 + 终局
  · 受众画像
  · 预算 + 资源
  · 活动目标(拉新 / 变现 / 品牌)
```

### 体系 / 文化类

#### 16. corporate-culture-designer

```
触发场景:
  · 企业 IP 化(让企业人格化)
  · 品牌 IP 与企业文化结合

接口:
  · 企业文化(MVV)
  · 品牌人格化方向
  · 内外部受众
```

---

## 四、典型协同场景

### 场景 1:0→1 IP 孵化全案(M2 BIRTH Pro 级)

```
ip-operations-master(主)
   ↓ E02 战略锚定 → 内核命题 / 灵魂坐标 / 类型选型
   ↓ E03 孵化锻造 → 14 维角色档案 + 世界观 + 四把锁
   
   ↓ 调度执行物料:
       top-logo-design-institute → IP Logo
       top-vi-design-institute → 完整 VI 系统
       gpt-image-character-consistency-studio → 角色三视图 + 衍生稿
       cinematic-commercial-engine → 首发短片剧本
       suno-music-master → 主题曲(若需)
       copywriting-master → IP Slogan + 文案
       
   ↓ E04 增长运营前置规划:
       content-strategy-master → 内容矩阵 + 跨平台分发
       moments-copywriter → 私域规划
       
   ↓ 法务前置:
       enterprise-legal-advisor → 商标 / 著作权 注册
       
   ↓ 首发活动:
       event-planning-expert → 首发会
       ppt-master → 招商 / 提案 PPT
```

### 场景 2:IP 商业化变现(M4 COMMERCE Pro 级)

```
ip-operations-master(主)
   ↓ E05 商业变现六大武器
   
   ↓ 衍生品落地:
       ecommerce-content-factory → 详情页 + 主图 + 直播
       gpt-image-ecommerce-visual-studio → 产品视觉
       
   ↓ 联名设计:
       top-vi-design-institute → 联名 VI
       gpt-image-poster-studio → 联名海报
       cinematic-commercial-engine → 联名 TVC
       
   ↓ 法务护栏:
       enterprise-legal-advisor → 合同审查
```

### 场景 3:IP 诊断与急救(M7 DIAGNOSE Standard)

```
ip-operations-master(主导)
   ↓ E08 诊断质量门 → IPQ 六维评分 + 反模式扫描
   ↓ 短板诊断 → 推荐下一步模式
   
   若需法务支持:
     → enterprise-legal-advisor 联动审查相关合同 / 维权
   
   若需视觉重塑:
     → top-vi-design-institute / top-logo-design-institute
```

---

## 五、协同铁律

```
铁律 1 · 流向不可逆
  战略 → 视觉 → 内容 → 落地
  绝不可以"先做视觉再补战略"

铁律 2 · 上游定契约
  本 Skill 输出的"四把锁 / 内核命题 / 灵魂坐标"
  下游 Skill 必须严格遵守,不可自行修改

铁律 3 · 不越位
  本 Skill 不亲自做视觉 / 内容 / 法务
  下游 Skill 不替代本 Skill 的战略和方法论

铁律 4 · 闭环反馈
  下游 Skill 完成后,反馈给本 Skill 做 Final Check
  确保整体一致性
```

---
**所属**:`ip-operations-master/references/cross-skill-orchestration.md`
**版本**:2.0 | **作者**:PAISHU DESIGN

<!-- PAISHU_META updated_at=2026-09-26T02:54:58+08:00 last_verified_at=2026-09-26T02:54:58+08:00 authority_scope=portable source_hash=sha256:e4cf8caf1c96014eab206b80046ac9fffdc12767d3cdaae5e70fef9c693758d7 freshness_status=current supersedes=none -->

# event-planning-expert v3.0

> 首席活动架构师 · 从情报侦察到复盘评估的全链路活动策划作战系统。
> 六引擎 × 15 共享模块 × 2 参考库 × 5 全案 × 6 模式硬路由 × 100+ 反模式(主库) / 170+ 反模式(全项目)。

---

## 快速开始

### 一句话理解

活动行业最完整的 AI 操盘系统——**先过合规,再定调性,再建情报,再锚策略,再做创意,再排交付,再布风控,最后复盘回写。**

### 直接触发

```
用户:"帮我策划一场 200 人新品发布会"
    ↓
event-planning-expert 自动触发 · 识别 M1 PLAN 模式
    ↓
读取 SKILL.md · 按 6 模式硬路由 · 调度 6 引擎 + 15 shared 模块
    ↓
产出:Pro 级完整方案(e01 情报 + e02 策略 + e03 创意 + e04 交付 + e05 风控 + e06 复盘)
```

---

## 核心能力

### 6 模式硬路由

| 模式 | 触发条件 | 典型场景 |
|------|---------|---------|
| **M1 · PLAN** | 完整活动方案需求 | "帮我策划 / 设计 / 做方案" |
| **M2 · QUICK** | 时间紧迫 / 仅需骨架 | "明天要交框架 / 简版方案 / 快速参考" |
| **M3 · MODULE** | 单一模块产出 | "只要流程表 / 只要预算 / 只要风控" |
| **M4 · DIAGNOSE** | 方案诊断 | "帮我看看这方案 / 评分" |
| **M5 · ITERATE** | 迭代优化 | "这版弱在哪 / 改一下 X 和 Y" |
| **M6 · CRISIS** | 临场救火 | "活动明天就开始 · 出事了" |

### 6 大引擎(engines/)

```
e01 情报侦察 · 望远镜 · Tier 1-4 信源 · 5W2H · 文化势能
e02 策略锚定 · 指南针 · SMART 三层 · Big Idea · 4 项电梯测试
e03 创意体验 · 造梦机 · 五感 · 7 段曲线 · 高光 60s 四轨同步
e04 结构化交付 · 施工队 · T-Day 11 · D-Day 分钟 · 6 反人性规律
e05 风控危机 · 防波堤 · 15 场景 · Plan A/B/C · M6 主引擎
e06 复盘评估 · CT 室 · EQS 六维 · 5 KPI · ROI 三层 · M4 主引擎
```

### 15 共享模块(shared/)

#### 方法论与外挂
- `style-adaptation-matrix.md` · 6 类客户调性矩阵
- `deliverable-format-library.md` · 10 交付形态模板
- `intelligence-search-protocol.md` · 8 联网硬触发 · Tier 1-4
- `compliance-legal-guardrail.md` · 8 合规红线 · 保险清单
- `multilingual-toolkit.md` · 50 双语 · 5 文化禁忌
- `data-measurement-framework.md` · EQS 细化 · 5 KPI · ROI 三层

#### 行业基础设施
- `anti-patterns.md` · **107 条反模式主库**(另有 70 条散落在 7 个专项 shared 文件,全项目共 177 条)
- `sop-library.md` · 10 活动 SOP
- `sponsorship-negotiation.md` · 赞助谈判剧本
- `guest-management.md` · 嘉宾管理手册
- `on-site-command.md` · 现场指挥手册
- `crisis-pr-playbook.md` · 8 类舆情剧本
- `venue-selection-matrix.md` · 场地选型矩阵
- `budget-benchmarks.md` · 6 城市 × 10 活动 × 5 规模基线
- `supplier-redflags.md` · 20 类供应商骗局

### 2 参考库(references/)
- `document-templates.md` · 邀请函 / 主持词 / 致辞 / 通稿 / 法律文书 / briefing 标准模板
- `tools-and-platforms.md` · 签到 / 直播 / 设计 / 协同 / AI 工具全清单

### 5 全案(examples/)
- `example-01-product-launch.md` · 200 人发布会 · ¥50 万
- `example-02-industry-summit.md` · 500 人峰会 · ¥180 万
- `example-03-annual-gala.md` · 300 人年会 · ¥80 万
- `example-04-client-appreciation.md` · 100 人答谢 · ¥35 万
- `example-05-closed-private-board.md` · 50 人私董 · ¥60 万

---

## 架构图

```
                         用户请求
                            ↓
                       SKILL.md 主控(296 行)
                       ① 模式识别
                       ② 5W2H 信息充分度门
                       ③ 调性识别
                       ④ 路由分发
                       ⑤ Final Check
                            ↓
        ┌───────────────────┼───────────────────┐
        ↓                   ↓                   ↓
    6 大引擎              15 共享模块          2 参考库
    (engines/)           (shared/)          (references/)
        ↓                   ↓                   ↓
        └───────────────────┴───────────────────┘
                            ↓
                       交付物路由
                (pptx / docx / xlsx / pdf / 自渲染)
                            ↓
                         最终交付
                    + EQS 评分 + ROI 预测
```

---

## 使用示例

### 示例 1 · 完整方案(M1)

```
用户:
"帮我策划一场新品发布会,智能耳机品牌 AURA,
预算 60 万,200 人,5 月上海,希望能 PK AirPods 4"

→ 触发 M1 PLAN · 全链路执行 · 产出 Pro 级方案
  (含完整情报 + Big Idea + 7 段曲线 + 分钟级流程 + 15 场景风控 + EQS 预评)
```

### 示例 2 · 单模块(M3)

```
用户:
"我要 D-Day 分钟级流程,200 人答谢会 3 小时"

→ 触发 M3 MODULE · 只输出 e04 § 4.3 流程表
  (含 7 段情绪曲线 + 6 反人性规律预埋)
```

### 示例 3 · 临场救火(M6)

```
用户:
"活动 30 分钟后开始 · 主嘉宾堵车迟到 40 分钟"

→ 触发 M6 CRISIS · 5 分钟内输出危机响应包
  (含 Plan A/B/C 选择 + 对外口径草稿 + 救场话术)
```

---

## 与其他 Skill 的联动

### 自动路由到公共 Skill

| 用户需求 | 自动路由 |
|---------|---------|
| "做成 PPT" | 公共 `pptx` Skill |
| "Word 版" | 公共 `docx` Skill |
| "Excel 报价" | 公共 `xlsx` Skill |
| "PDF 手册" | `pdf-generation-artist` Skill |

### 组合链路

| 组合需求 | 联动 Skill |
|---------|-----------|
| 活动 + 传播 | event-planning-expert → copywriting-master |
| 活动 + 视频 | event-planning-expert → seedance-master |
| 活动 + 音乐 | event-planning-expert → suno-music-master |
| 活动 + 标书 | event-planning-expert → tender-writing-expert |
| 活动 + 视觉 | event-planning-expert → gpt-image-2-poster-studio → gpt-image-2-visual-engine |

---

## 质量保证

| 项 | 分值 |
|---|-----|
| SQS 综合评分 | 🏆 **40/40** |
| 9 维度审计 | ✅ 9/9 全过 |
| V1-V8 打包校验 | ✅ 8/8 全过 |
| 反模式库覆盖 | 177 条(主库 107 + 散落 70) |
| 场景覆盖 | 10 活动 × 6 客户 × 6 模式 × 6 城市 |

详见 `QUALITY-AUDIT.md`。

---

## 目录结构

```
event-planning-expert/
├── SKILL.md                           主控(296 行)
├── README.md                          本文件
├── CHANGELOG.md                       v2.0 → v3.0 变更
├── QUALITY-AUDIT.md                   审计报告
├── engines/                           6 大引擎
├── shared/                            15 共享模块
├── references/                        2 参考库
├── examples/                          5 全案
└── evals/                             (开发用 · 打包排除)
```

---

## 版本历史

- **v3.0.1** (2026-04-18) · 对账修复补丁 · 29 处修复(数字/模式漏写/悬空引用/反模式统计/外部路径剥离)· 功能零变更
- **v3.0.0** (2026-04-17) · 从 A0 单体升级为 A3 引擎路由 · SQS 21 → 40
- **v2.0.0** (2026-01) · 首次发布 · A0 架构

详见 `CHANGELOG.md`。

---

## 反馈与迭代

本 Skill 持续迭代。若发现反模式、踩坑或新场景:
- 通过 <UserName> Skill 总指挥官更新
- 新条目按 `anti-patterns.md § 十五 · 新增条目协议` 提交

---

## 版权与署名

**作者**:<UserName>
**项目**:event-planning-expert
**版本**:v3.0.1
**发布日期**:2026-04-17
**版权**:Copyright © 2026 by <UserName>. All rights reserved.

---

**<UserName>牛逼！Plus!**

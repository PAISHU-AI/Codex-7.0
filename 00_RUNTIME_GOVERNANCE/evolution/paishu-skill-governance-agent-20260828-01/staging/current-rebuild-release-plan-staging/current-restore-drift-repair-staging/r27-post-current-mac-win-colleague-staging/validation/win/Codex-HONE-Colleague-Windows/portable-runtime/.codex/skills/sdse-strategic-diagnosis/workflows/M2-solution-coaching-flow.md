# M2 处方与陪跑流程 · Solution & Coaching Flow

> **角色**：SOLVE / COACH 模式端到端流程图。展示从诊断底座到转型方案 / 陪跑计划书的链路与质量门。

---

## 端到端流程

```mermaid
flowchart TD
  A[用户要转型方案/陪跑计划] --> B{诊断底座在手?}
  B -->|是| D[取台账+评分卡+三轴坐标]
  B -->|否| C[跑精简诊断<br/>重心五探针+六因子+七问称重]
  C --> D
  D --> E{模式}
  E -->|SOLVE| S1[现状速写+三轴]
  E -->|COACH| K1[陪跑定位:锁核心命门]
  S1 --> S2[病根排序 找0]
  S2 --> S3[转型方向 to-be]
  S3 --> S4[分层处方 仅红灯层]
  S4 --> S5[转型路线图 阶段+通关条件]
  S5 --> S6[称重校验:三轴往左移?<br/>AP-S11]
  K1 --> K2[北极星+阶段里程碑<br/>可验收 AP-S10]
  K2 --> K3[节奏+分工+进化机制]
  K3 --> K4[退出标准:养自运转<br/>不养依赖]
  S6 --> G[E05 语域去AI味]
  K4 --> G
  G --> H{final-check P0全过?}
  H -->|否| RB[回炉]
  H -->|是| OUT[交付方案/陪跑计划书]
```

## 关键关卡

| 关卡 | 不过则 |
|------|--------|
| 诊断底座 | 没有则先跑精简诊断，绝不无诊断开方（AP-S09）|
| 势能前置 | 现状势能红灯，转型方向先解决换不换浪头（AP-S01）|
| 方向先于动作 | SOLVE 先定 to-be 再开药 |
| 里程碑可验收 | COACH 每阶段硬验收标准，不写无终点节奏（AP-S10）|
| 称重收口 | SOLVE 校验三轴往服务·创造·可持续移动（AP-S11）|
| final-check | P0 任一不过即回炉 |

---

**Version**: v1.2 · 2026-06 ｜ **Author**: <UserName> ｜ **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：workflow 层 · workflows/M2-solution-coaching-flow　|　回主控校准 → SKILL.md
> 契约回执：流程已览 → 进首跳

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 按流程开方/排陪跑 | → `engines/e06-prescription-coaching.md` |
| 缺诊断底座，先诊 | → `engines/e01-intake-sufficiency.md` |
| 看终检关卡 | → `checklists/final-check.md` |
| 回主控 | → `SKILL.md` |

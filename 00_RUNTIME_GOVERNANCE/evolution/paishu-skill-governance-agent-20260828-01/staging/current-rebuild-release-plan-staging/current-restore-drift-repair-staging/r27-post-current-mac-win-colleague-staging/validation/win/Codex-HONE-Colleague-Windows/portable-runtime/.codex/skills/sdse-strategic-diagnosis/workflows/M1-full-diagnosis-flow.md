# M1 全案诊断流程 · Full Diagnosis Flow

> **角色**：FULL 模式端到端流程图。展示从对象到报告的完整链路与质量门。

---

## 端到端流程

```mermaid
flowchart TD
  A[用户给出对象] --> B[E01 受体解码]
  B --> C{充分度门 5W}
  C -->|≥4项| D[E02 十四层诊断]
  C -->|2-3项| D2[标注假设 → D]
  C -->|≤1项| Q[追问 ≤2 问] --> B
  D --> D1[势能段先诊<br/>AP-S01]
  D1 --> D3[战略→系统→组织→进化<br/>五探针逐层]
  D3 --> D4[层间接口校验<br/>断点点名 AP-S07]
  D4 --> E[E03 生命力评分]
  E --> E1{找0：任一因子≤3?}
  E1 -->|是| RED[红灯置顶]
  E1 -->|否| LEV[锁定杠杆点]
  RED --> F[E04 报告编排]
  LEV --> F
  F --> G[E05 语域去AI味]
  G --> H{final-check<br/>P0全过?}
  H -->|否| F
  H -->|是| OUT[交付诊断报告]
```

## 关键关卡

| 关卡 | 不过则 |
|------|--------|
| 充分度门 | 追问或标注假设，不盲诊 |
| 势能先诊 | 势能红灯前置天花板存疑 |
| 找0评分 | 几何平均、红灯不藏 |
| final-check | P0 任一不过即回炉 |

---

**Version**: v1.2 · 2026-06 ｜ **Author**: <UserName> ｜ **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：workflow 层 · workflows/M1-full-diagnosis-flow　|　回主控校准 → SKILL.md
> 契约回执：流程已览 → 进首跳

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 按流程开诊 | → `engines/e01-intake-sufficiency.md` |
| 看评分关卡 | → `engines/e03-vitality-scoring.md` |
| 看终检关卡 | → `checklists/final-check.md` |
| 回主控 | → `SKILL.md` |

---
name: paihang-chart-visualization-workbench
description: 将已验证数据转为选择正确图表语法、可读标注、可编辑图表规格和 QA 清单。适用于报告、仪表板、知识图解和数据故事；不上传敏感数据到第三方图表服务。
license: Proprietary
metadata:
  version: "1.0.0"
  author: paihang
  active_route: "<UserName> Source Route"
  source_attribution: "authorized-source-integration"
---

# <UserName> Chart Visualization Workbench

## 数据门禁

先列出数据来源、口径、时间范围、单位、缺失值和可公开性。无法核验的数据只能作为示意，不得画成精确事实。优先输出可编辑的数据表、图表规格与源文件要求。

## 图表选择

- 比较：条形/点图；趋势：折线；构成：堆叠条或谨慎使用饼图；关系：散点；流程：桑基/流程图；层级：树图；不确定性：区间/误差条。
- 让标题直接回答问题，标注关键值、单位、基线和数据日期；避免 3D、截断坐标、彩虹配色和只靠颜色编码。

## 执行边界

可将图表需求交给现有数据/Office/静态图 Owner。需要 AntV、浏览器或外部 API 时，必须先有明确工具授权和数据处理边界；本 Skill 本身不发起网络调用。

<!-- <UserName>_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=portable source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->

# AI 导出分批提炼执行计划 - 2026-07-27

## Read When

继续处理 `AIEXP-20260727`，需要决定先读哪些原文、提炼到哪个正式知识分类时读取。

## Owner

项目助手 + Knowledge Base Architect + 主持人。

## Update Trigger

用户确认提炼方向、候选 ID、批次范围、权限边界或目标知识分类变化时更新。

## Validation

每个批次执行前必须只读打开对应候选的最小原文范围；提炼输出必须脱敏，且不得把 thinking/tool result 作为事实。

## 当前状态

- 阶段：Phase 2，脱敏索引优先级分拣完成。
- 原文读取：未执行。
- 正式知识资产生成：未执行。
- 向量同步：未执行。

## 推荐批次

| 批次 | 范围 | 数量上限 | 目标 | 前置门禁 |
|---|---|---:|---|---|
| Batch A | P1 runtime_skill_governance | 10 | `10_GOVERNANCE/` 候选规则审计包 | 必须对照当前 Portable / 项目审计，旧结论默认 `待审核` |
| Batch B | P1 coding_build_debug | 10 | `02_SOP/` 或 debug report 候选 | 只提炼根因/修复/验证，不保留命令日志原文 |
| Batch C | P1 content_office_assets | 10 | Office/PDF/PPT 内容生产 SOP 或案例 | 脱敏并去除一次性素材 |
| Batch D | P1/P2 business_ecommerce_growth | 10 | `05_CASES/` 或 `06_RESEARCH/` | 区分事实、分析和未经验证判断 |
| Batch E | manual_review 高消息量项 | 20 | 决定保留/丢弃 | 只看标题摘要，不读全文，除非人工点选 |

## 建议的下一步命令式动作

1. 先处理 Batch A 的前 10 个候选，只读最小原文范围。
2. 每条输出一张 `candidate-card`，字段包括价值、风险、可提炼类型、是否需要当前项目验证。
3. 用户确认后，再把候选变成正式知识资产。

## Batch A 推荐 ID


- `AIEXP-20260727-CONV-0217` | score=71 | Skill 工厂
- `AIEXP-20260727-CONV-0235` | score=71 | Skill Two
- `AIEXP-20260727-CONV-0236` | score=65 | 即梦Seedance 2.0系统提示词
- `AIEXP-20260727-CONV-0245` | score=65 | Skill大师
- `AIEXP-20260727-CONV-0198` | score=63 | 国漫3D风格分镜提词器生成
- `AIEXP-20260727-CONV-0211` | score=63 | 融合两个智能体提示词
- `AIEXP-20260727-CONV-0244` | score=61 | Antigravity角色生成框架
- `AIEXP-20260727-CONV-0259` | score=61 | 方案审查与反馈
- `AIEXP-20260727-CONV-0156` | score=59 | 广东省文化馆
- `AIEXP-20260727-CONV-0157` | score=59 | 招生运营与地市助教协作指南

## Batch B 推荐 ID


- `AIEXP-20260727-CONV-0134` | score=61 | Translation request for Chinese phrase
- `AIEXP-20260727-CONV-0126` | score=56 | Troubleshooting an issue
- `AIEXP-20260727-CONV-0154` | score=55 | File identification

## Batch C 推荐 ID



## Batch D 推荐 ID



## 原文读取边界

- 只允许按候选 ID 从 `source/original-export.zip` 读取对应 conversation record。
- 读取结果只能生成脱敏 candidate card，不复制长段原文。
- 含附件、工具结果、thinking 的条目要标风险，未经验证不得进入 active。

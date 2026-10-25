# AI 导出 Top 提炼候选 - 2026-07-27

## Read When

从 `AIEXP-20260727` 中选择第一批要读原文、脱敏提炼的候选对话时读取。

## Owner

项目助手 + Knowledge Base Architect。

## Update Trigger

优先级算法、人工复核状态、候选批次或正式提炼范围变化时更新。

## Validation

本文件只来自脱敏索引和评分结果，不含原始对话正文、账号字段、thinking 或 tool result 原文。

## 优先级汇总

| Priority | 数量 | 处理建议 |
|---|---:|---|
| P4_hold_or_discard | 97 | 默认搁置或丢弃 |
| P2_review_candidate | 79 | 先人工看标题摘要再决定 |
| P3_low_signal | 48 | 低信号，延后 |
| P1_extract_candidate | 38 | 优先读最小原文并提炼 |

## 分类 × 优先级

| 类别 | P1 | P2 | P3 | P4 | 总数 |
|---|---:|---:|---:|---:|---:|
| runtime_skill_governance | 35 | 77 | 28 | 0 | 140 |
| manual_review | 0 | 0 | 8 | 97 | 105 |
| coding_build_debug | 3 | 2 | 10 | 0 | 15 |
| content_office_assets | 0 | 0 | 2 | 0 | 2 |

## 第一批 P1 候选

| Rank | ID | 类别 | 分数 | 标题预览 | 消息数 | 风险标记 | 建议去向 |
|---:|---|---|---:|---|---:|---|---|
| 1 | AIEXP-20260727-CONV-0217 | runtime_skill_governance | 71 | Skill 工厂 | 184 | attachment_review, tool_output_review, thinking_not_fact, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 2 | AIEXP-20260727-CONV-0235 | runtime_skill_governance | 71 | Skill Two | 36 | attachment_review, tool_output_review, thinking_not_fact, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 3 | AIEXP-20260727-CONV-0236 | runtime_skill_governance | 65 | 即梦Seedance 2.0系统提示词 | 28 | attachment_review, tool_output_review, thinking_not_fact, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 4 | AIEXP-20260727-CONV-0245 | runtime_skill_governance | 65 | Skill大师 | 47 | attachment_review, tool_output_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 5 | AIEXP-20260727-CONV-0198 | runtime_skill_governance | 63 | 国漫3D风格分镜提词器生成 | 22 | attachment_review, tool_output_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 6 | AIEXP-20260727-CONV-0211 | runtime_skill_governance | 63 | 融合两个智能体提示词 | 32 | attachment_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 7 | AIEXP-20260727-CONV-0134 | coding_build_debug | 61 | Translation request for Chinese phrase | 58 | attachment_review, tool_output_review | 02_SOP_or_debug_report_after_raw_minimal_review |
| 8 | AIEXP-20260727-CONV-0244 | runtime_skill_governance | 61 | Antigravity角色生成框架 | 18 | attachment_review, tool_output_review, thinking_not_fact, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 9 | AIEXP-20260727-CONV-0259 | runtime_skill_governance | 61 | 方案审查与反馈 | 19 | attachment_review, tool_output_review, thinking_not_fact, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 10 | AIEXP-20260727-CONV-0156 | runtime_skill_governance | 59 | 广东省文化馆 | 30 | attachment_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 11 | AIEXP-20260727-CONV-0157 | runtime_skill_governance | 59 | 招生运营与地市助教协作指南 | 16 | attachment_review, tool_output_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 12 | AIEXP-20260727-CONV-0149 | runtime_skill_governance | 58 | AI影视分镜专业知识体系 | 24 | tool_output_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 13 | AIEXP-20260727-CONV-0126 | coding_build_debug | 56 | Troubleshooting an issue | 32 | attachment_review, tool_output_review | 02_SOP_or_debug_report_after_raw_minimal_review |
| 14 | AIEXP-20260727-CONV-0230 | runtime_skill_governance | 56 | 通用版AIGC培训课程文件 | 18 | attachment_review, tool_output_review, thinking_not_fact, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 15 | AIEXP-20260727-CONV-0242 | runtime_skill_governance | 56 | AI领域的"龙虾"梗解释 | 17 | tool_output_review, thinking_not_fact, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 16 | AIEXP-20260727-CONV-0246 | runtime_skill_governance | 56 | 文档内容评价 | 21 | attachment_review, tool_output_review, thinking_not_fact, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 17 | AIEXP-20260727-CONV-0249 | runtime_skill_governance | 56 | 智能体系统提示词生成 | 12 | tool_output_review, thinking_not_fact, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 18 | AIEXP-20260727-CONV-0257 | runtime_skill_governance | 56 | 系统状态检查 | 16 | attachment_review, tool_output_review, thinking_not_fact, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 19 | AIEXP-20260727-CONV-0154 | coding_build_debug | 55 | File identification | 38 | attachment_review | 02_SOP_or_debug_report_after_raw_minimal_review |
| 20 | AIEXP-20260727-CONV-0247 | runtime_skill_governance | 55 | 写一篇关于Skill的文章 | 6 | attachment_review, tool_output_review, thinking_not_fact, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 21 | AIEXP-20260727-CONV-0174 | runtime_skill_governance | 54 | 助教群运营话术模版 | 12 | attachment_review, tool_output_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 22 | AIEXP-20260727-CONV-0155 | runtime_skill_governance | 53 | Banana 2 Prompt图像分镜剧本生成器 | 14 | attachment_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 23 | AIEXP-20260727-CONV-0180 | runtime_skill_governance | 53 | AI视频特效转场提示词融合架构 | 6 | attachment_review, tool_output_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 24 | AIEXP-20260727-CONV-0187 | runtime_skill_governance | 53 | 奈良美智画作分析与创作提示词 | 14 | attachment_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 25 | AIEXP-20260727-CONV-0193 | runtime_skill_governance | 53 | 精简智能体提示词 | 10 | attachment_review, tool_output_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 26 | AIEXP-20260727-CONV-0231 | runtime_skill_governance | 53 | 喵药师奶茶产品详情页生成 | 10 | attachment_review, tool_output_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 27 | AIEXP-20260727-CONV-0184 | runtime_skill_governance | 52 | 模版化生成绘画智能体修改 | 22 | verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 28 | AIEXP-20260727-CONV-0201 | runtime_skill_governance | 52 | 20个营销创意团队智能体提示词 | 20 | verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 29 | AIEXP-20260727-CONV-0148 | runtime_skill_governance | 51 | AIGC线上直播课程方案合成与运营手册 | 8 | attachment_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 30 | AIEXP-20260727-CONV-0210 | runtime_skill_governance | 51 | 智能体生成标准JSON长图提示词 | 8 | attachment_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 31 | AIEXP-20260727-CONV-0248 | runtime_skill_governance | 50 | 深度阅读与文章完成 | 6 | attachment_review, tool_output_review, thinking_not_fact, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 32 | AIEXP-20260727-CONV-0262 | runtime_skill_governance | 50 | 写作技能Skill | 6 | attachment_review, tool_output_review, thinking_not_fact, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 33 | AIEXP-20260727-CONV-0144 | runtime_skill_governance | 49 | 将文件整合成知识体系 | 4 | attachment_review, tool_output_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 34 | AIEXP-20260727-CONV-0123 | runtime_skill_governance | 48 | Personalized AI agent system prompt design | 19 | verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 35 | AIEXP-20260727-CONV-0132 | runtime_skill_governance | 48 | Prompt review and confirmation | 8 | attachment_review, tool_output_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 36 | AIEXP-20260727-CONV-0147 | runtime_skill_governance | 48 | 优化百万文案生成提示词框架 | 8 | attachment_review, tool_output_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 37 | AIEXP-20260727-CONV-0213 | runtime_skill_governance | 48 | 多Agent工作流设计与步骤规划 | 6 | attachment_review, tool_output_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |
| 38 | AIEXP-20260727-CONV-0221 | runtime_skill_governance | 48 | 修改PAISHU牛逼ultra的Prompt | 10 | attachment_review, tool_output_review, verify_against_current_portable | 10_GOVERNANCE/review_only_until_current_portable_verified |

## P2 复核候选

| Rank | ID | 类别 | 分数 | 标题预览 | 消息数 | 建议 |
|---:|---|---|---:|---|---:|---|
| 1 | AIEXP-20260727-CONV-0071 | runtime_skill_governance | 47 | Music Video Production Prompt | 13 | review_candidate |
| 2 | AIEXP-20260727-CONV-0113 | runtime_skill_governance | 47 | Weekly course schedule | 8 | review_candidate |
| 3 | AIEXP-20260727-CONV-0166 | runtime_skill_governance | 47 | Upgrading to version 3.0 | 6 | review_candidate |
| 4 | AIEXP-20260727-CONV-0176 | runtime_skill_governance | 47 | 导出AI视频提示词系统中英文版本 | 6 | review_candidate |
| 5 | AIEXP-20260727-CONV-0183 | runtime_skill_governance | 47 | 小红书台账风格提示词生成器 | 6 | review_candidate |
| 6 | AIEXP-20260727-CONV-0194 | runtime_skill_governance | 47 | 合并多个智能体提示词 | 8 | review_candidate |
| 7 | AIEXP-20260727-CONV-0077 | runtime_skill_governance | 46 | AI Role Prompt Generation | 13 | review_candidate |
| 8 | AIEXP-20260727-CONV-0250 | runtime_skill_governance | 46 | 升级2024年智能体提示词 | 2 | review_candidate |
| 9 | AIEXP-20260727-CONV-0258 | runtime_skill_governance | 46 | 将《超级符号就是超级创意》转化为生产力Skill | 3 | review_candidate |
| 10 | AIEXP-20260727-CONV-0151 | coding_build_debug | 45 | 海明威简介 | 18 | review_candidate |
| 11 | AIEXP-20260727-CONV-0239 | runtime_skill_governance | 45 | 与主持人的对话 | 8 | review_candidate |
| 12 | AIEXP-20260727-CONV-0240 | runtime_skill_governance | 45 | 总观效应与宇航员的宇宙顿悟 | 6 | review_candidate |
| 13 | AIEXP-20260727-CONV-0241 | runtime_skill_governance | 45 | 字节 Seedance 2.0 介绍 | 6 | review_candidate |
| 14 | AIEXP-20260727-CONV-0254 | runtime_skill_governance | 45 | AI开发合伙人合同 | 8 | review_candidate |
| 15 | AIEXP-20260727-CONV-0097 | runtime_skill_governance | 44 | Sora AI video prompt techniques | 11 | review_candidate |
| 16 | AIEXP-20260727-CONV-0163 | runtime_skill_governance | 44 | AIGC绘画Prompt完整指南 | 4 | review_candidate |
| 17 | AIEXP-20260727-CONV-0171 | runtime_skill_governance | 44 | 智能体Prompt优化升级 | 2 | review_candidate |
| 18 | AIEXP-20260727-CONV-0121 | runtime_skill_governance | 43 | AI creative copywriting roles | 2 | review_candidate |
| 19 | AIEXP-20260727-CONV-0161 | runtime_skill_governance | 43 | AI记忆层的语义潜空间与高维认知映射 | 8 | review_candidate |
| 20 | AIEXP-20260727-CONV-0219 | runtime_skill_governance | 43 | AI平权文章推文写作 | 10 | review_candidate |
| 21 | AIEXP-20260727-CONV-0220 | runtime_skill_governance | 43 | 从美术到编程再到电商CTO的职业蜕变 | 6 | review_candidate |
| 22 | AIEXP-20260727-CONV-0238 | runtime_skill_governance | 43 | 将PDF内容转化为专业手册 | 2 | review_candidate |
| 23 | AIEXP-20260727-CONV-0101 | runtime_skill_governance | 42 | Video ad generation prompt | 10 | review_candidate |
| 24 | AIEXP-20260727-CONV-0103 | runtime_skill_governance | 42 | AI video storyboard generator | 11 | review_candidate |
| 25 | AIEXP-20260727-CONV-0107 | runtime_skill_governance | 42 | Sora video first frame details | 10 | review_candidate |
| 26 | AIEXP-20260727-CONV-0130 | runtime_skill_governance | 42 | Cinematic shot direction format | 6 | review_candidate |
| 27 | AIEXP-20260727-CONV-0136 | runtime_skill_governance | 42 | Content review request | 8 | review_candidate |
| 28 | AIEXP-20260727-CONV-0164 | runtime_skill_governance | 42 | 投标文件撰写专家Prompt整合优化 | 6 | review_candidate |
| 29 | AIEXP-20260727-CONV-0170 | runtime_skill_governance | 42 | 大模型低语者3.0版本合并 | 6 | review_candidate |
| 30 | AIEXP-20260727-CONV-0178 | runtime_skill_governance | 42 | 岭南元素AI视频内容创意 | 8 | review_candidate |
| 31 | AIEXP-20260727-CONV-0186 | runtime_skill_governance | 42 | Greeting | 6 | review_candidate |
| 32 | AIEXP-20260727-CONV-0190 | runtime_skill_governance | 42 | Visual dimension wall-breaking artist system | 6 | review_candidate |
| 33 | AIEXP-20260727-CONV-0195 | runtime_skill_governance | 42 | 封面生成智能体系统提示词设计 | 6 | review_candidate |
| 34 | AIEXP-20260727-CONV-0196 | runtime_skill_governance | 42 | 超级个体品牌简介创作 | 8 | review_candidate |
| 35 | AIEXP-20260727-CONV-0202 | runtime_skill_governance | 42 | 知识IP智能体 | 10 | review_candidate |
| 36 | AIEXP-20260727-CONV-0159 | runtime_skill_governance | 41 | 助教运营团队培训PPT生成 | 2 | review_candidate |
| 37 | AIEXP-20260727-CONV-0199 | runtime_skill_governance | 41 | 提示词能力和结构评估 | 2 | review_candidate |
| 38 | AIEXP-20260727-CONV-0203 | runtime_skill_governance | 41 | Agent Skill 生成提示词设计 | 4 | review_candidate |
| 39 | AIEXP-20260727-CONV-0223 | runtime_skill_governance | 41 | 教程转换为公众号推文 | 4 | review_candidate |
| 40 | AIEXP-20260727-CONV-0251 | runtime_skill_governance | 41 | AI入侵大脑的未来想象 | 4 | review_candidate |
